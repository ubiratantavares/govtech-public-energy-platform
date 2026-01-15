import os
import json
import logging
import re
from typing import Optional, Dict, Any, List
from langchain_community.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from src.utils.acontext_mock import AcontextClient
from src.services.audit_service import AuditoriaService
from src.dto.fatura import Fatura
from src.dto.instalacao import Instalacao
from src.dto.unidade import Unidade
from src.dto.endereco import Endereco
from src.dto.medidor import Medidor
from src.dto.concessionaria import Concessionaria
from src.dto.referencia import Referencia
from src.dto.bandeira_tarifaria import BandeiraTarifaria
from src.dto.imposto import Imposto
from src.dto.item_fatura import ItemFatura
from src.dto.tipo_grupo import TipoGrupo
from src.dto.tipo_bandeira_tarifaria import TipoBandeiraTarifaria
from src.dto.tipo_item_fatura import TipoItemFatura

# Tenta importar Gemini, mas não falha se não estiver instalado (fallback)
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False

# Configuração de Logger
logger = logging.getLogger(__name__)

class Tool:
    def __init__(self, name, func, description):
        self.name = name
        self.func = func
        self.description = description

class AuditAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.acontext = AcontextClient()
        self.audit_service = AuditoriaService()
        
        # Prioridade: Gemini > OpenAI
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")
        
        if api_key:
            if api_key.startswith("sk-"):
                self.openai_key = api_key
            else:
                self.gemini_key = api_key

        self.llm = None
        
        if self.gemini_key and HAS_GEMINI:
            logger.info("Usando Google Gemini para o Agente de Auditoria.")
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-flash-latest",
                google_api_key=self.gemini_key,
                temperature=0,
                convert_system_message_to_human=True
            )
        elif self.openai_key:
            logger.info("Usando OpenAI GPT para o Agente de Auditoria.")
            self.llm = ChatOpenAI(
                temperature=0, 
                openai_api_key=self.openai_key, 
                model_name="gpt-3.5-turbo"
            )
        else:
            logger.warning("Nenhuma chave de API (Gemini ou OpenAI) encontrada. O agente falhará.")

        self.tools = [
            Tool(
                name="CheckAneelRules",
                func=self.check_aneel_rules,
                description="Verifica as regras da ANEEL para uma fatura. Entrada deve ser um JSON completo da fatura."
            )
        ]

    def _json_to_dto(self, fatura_json: Dict[str, Any]) -> Fatura:
        """Converte o JSON extraído pelo FaturaAgent em um DTO Fatura."""
        
        # Mocks e Defaults para campos que podem não estar no JSON
        endereco_data = fatura_json.get("unidade_consumidora", {}).get("endereco", "Endereço Desconhecido")
        # Se endereço for string, tenta usar. Se for dict, extrai.
        logradouro = endereco_data if isinstance(endereco_data, str) else "Endereço Desconhecido"
        
        endereco = Endereco(
            id=0, tipo_logradouro="", logradouro=logradouro, numero="", 
            complemento="", bairro="", cidade="São Gonçalo", estado="RJ", 
            cep="", latitude=0.0, longitude=0.0
        )
        
        unidade = Unidade(id=0, nome=fatura_json.get("unidade_consumidora", {}).get("nome", "Unidade"), endereco=endereco, contato=None)
        
        instalacao = Instalacao(
            id=0, unidade=unidade, 
            medidor=Medidor(id=0, identificador="MOCK", constante_kwh=1.0, constante_kw=1.0, constante_kvarh=1.0),
            concessionaria=Concessionaria(id=0, nome="Enel RJ", sigla="ENEL"),
            tipo_grupo=TipoGrupo.B # Default, idealmente extraído
        )
        
        # Datas
        mes_ref = fatura_json.get("datas", {}).get("mes_referencia", 1)
        ano_ref = fatura_json.get("datas", {}).get("ano_referencia", 2024)
        referencia = Referencia(ano=ano_ref, mes=mes_ref)
        
        # Impostos
        impostos_data = fatura_json.get("impostos", {})
        imposto = Imposto(
            pis=impostos_data.get("pis", 0.0),
            cofins=impostos_data.get("cofins", 0.0),
            icms=impostos_data.get("icms", 0.0)
        )
        
        # Itens
        itens = []
        for item in fatura_json.get("itens_fatura", []):
            tipo = TipoItemFatura.OUTROS
            desc = item.get("descricao", "").upper()
            if "CONSUMO" in desc:
                tipo = TipoItemFatura.CONSUMO_BT
            elif "DEMANDA" in desc:
                tipo = TipoItemFatura.DEMANDA_ATIVA
            elif "ILUMINA" in desc or "CIP" in desc:
                tipo = TipoItemFatura.CIP
                
            itens.append(ItemFatura(
                tipo=tipo,
                descricao=item.get("descricao", ""),
                quantidade=item.get("quantidade", 0.0) or 0.0,
                tarifa=0.0, # O agente de extração as vezes não pega a tarifa unitária explicitamente no item
                valor_total_faturado=item.get("valor", 0.0) or 0.0
            ))
            
        return Fatura(
            instalacao=instalacao,
            referencia=referencia,
            numero_nf="N/A",
            vencimento=None,
            bandeira=BandeiraTarifaria(id=0, referencia=referencia, tipo=TipoBandeiraTarifaria.VERDE, custo_adicional_por_100_kwh=0.0),
            imposto=imposto,
            itens=itens
        )

    def check_aneel_rules(self, fatura_json_str: str) -> str:
        """Executa as regras de auditoria."""
        self.acontext.log_action("AuditAgent", "CheckAneelRules", "JSON recebido")
        try:
            fatura_json = json.loads(fatura_json_str)
            fatura_dto = self._json_to_dto(fatura_json)
            
            resultados = self.audit_service.auditar_fatura(fatura_dto)
            
            summary = "Resultados da Auditoria ANEEL:\n"
            for res in resultados:
                summary += f"- [{res['status']}] {res['msg']}\n"
                
            return summary
        except Exception as e:
            return f"Erro ao auditar: {str(e)}"

    def _build_system_prompt(self) -> str:
        tool_desc = "\n".join([f"{t.name}: {t.description}" for t in self.tools])
        tool_names = ", ".join([t.name for t in self.tools])
        
        return f"""Você é um agente auditor especializado em regulação de energia elétrica (ANEEL).
Sua missão é analisar os dados extraídos de uma fatura e verificar se há anomalias, erros de cobrança ou oportunidades de economia.

Você tem acesso às seguintes ferramentas:
{tool_desc}

Use o seguinte formato:
Question: a pergunta de entrada que você deve responder (contém o JSON da fatura)
Thought: você deve sempre pensar sobre o que fazer
Action: a ação a ser tomada, deve ser uma de [{tool_names}]
Action Input: a entrada para a ação (o JSON da fatura)
Observation: o resultado da ação
... (esse pensamento/ação/observação pode se repetir N vezes)
Thought: agora eu sei a resposta final
Final Answer: um relatório detalhado com os achados da auditoria.
"""

    def run(self, fatura_data: Dict[str, Any]) -> str:
        """Executa o loop ReAct manualmente."""
        self.acontext.log_thought("AuditAgent", "Iniciando auditoria...")
        
        if not self.llm:
            return "Erro: LLM não inicializado."

        fatura_str = json.dumps(fatura_data, ensure_ascii=False)
        query = f"Audite esta fatura: {fatura_str}"
        
        messages = [
            SystemMessage(content=self._build_system_prompt()),
            HumanMessage(content=f"Question: {query}")
        ]
        
        max_steps = 5
        current_step = 0
        
        while current_step < max_steps:
            current_step += 1
            
            try:
                response = self.llm.invoke(messages)
                content = response.content
                if isinstance(content, list):
                    content = " ".join([str(c) for c in content])
                messages.append(AIMessage(content=content))
                
                self.acontext.log_thought("AuditAgent", content)
                
                if "Final Answer:" in content:
                    return content.split("Final Answer:")[-1].strip()
                
                action_match = re.search(r"Action:\s*(.*)", content)
                action_input_match = re.search(r"Action Input:\s*(.*)", content, re.DOTALL)
                
                if action_match and action_input_match:
                    action = action_match.group(1).strip()
                    # O input pode ser multilinha (JSON), então pegamos até o próximo Observation ou fim
                    action_input = action_input_match.group(1).strip()
                    
                    # Limpeza simples se o modelo alucinar delimitadores
                    if "Observation:" in action_input:
                        action_input = action_input.split("Observation:")[0].strip()
                    
                    tool = next((t for t in self.tools if t.name == action), None)
                    
                    if tool:
                        # Se a ferramenta espera JSON string, passamos o original se o modelo tentou passar algo quebrado
                        # Mas aqui vamos confiar que o modelo passou o JSON correto ou referenciou
                        # Hack: Se o input parecer vazio ou referência, usamos o fatura_str original
                        if len(action_input) < 10: 
                            observation = tool.func(fatura_str)
                        else:
                            observation = tool.func(action_input)
                    else:
                        observation = f"Erro: Ferramenta {action} não encontrada."
                    
                    messages.append(HumanMessage(content=f"Observation: {observation}"))
                else:
                     messages.append(HumanMessage(content="Observation: Use o formato Action: ... Action Input: ..."))
            except Exception as e:
                logger.error(f"Erro no AuditAgent: {e}")
                return f"Erro na auditoria: {e}"
        
        return "Não foi possível concluir a auditoria."
