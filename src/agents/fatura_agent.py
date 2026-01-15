import os
import json
import logging
import re
from typing import Optional, Dict, Any, List
from langchain_community.chat_models import ChatOpenAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from src.utils.acontext_mock import AcontextClient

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

class FaturaExtractionAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.acontext = AcontextClient()
        
        # Prioridade: Gemini > OpenAI
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")
        
        # Se uma chave foi passada explicitamente, tenta adivinhar qual é (simplificação)
        if api_key:
            if api_key.startswith("sk-"):
                self.openai_key = api_key
            else:
                self.gemini_key = api_key

        self.llm = None
        
        if self.gemini_key and HAS_GEMINI:
            logger.info("Usando Google Gemini para o Agente.")
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-flash-latest",
                google_api_key=self.gemini_key,
                temperature=0,
                convert_system_message_to_human=True # Gemini as vezes prefere isso
            )
        elif self.openai_key:
            logger.info("Usando OpenAI GPT para o Agente.")
            self.llm = ChatOpenAI(
                temperature=0, 
                openai_api_key=self.openai_key, 
                model_name="gpt-3.5-turbo"
            )
        else:
            logger.warning("Nenhuma chave de API (Gemini ou OpenAI) encontrada. O agente falhará.")

        self.tools = [
            Tool(
                name="ReadPDF",
                func=self.read_pdf,
                description="Útil para ler o conteúdo de texto de um arquivo PDF. A entrada deve ser o caminho do arquivo."
            ),
            Tool(
                name="ValidateData",
                func=self.validate_data,
                description="Útil para validar se os dados extraídos fazem sentido (ex: valores numéricos, datas). Entrada deve ser um JSON string."
            )
        ]

    def read_pdf(self, file_path: str) -> str:
        """Lê o PDF e retorna o texto."""
        self.acontext.log_action("FaturaAgent", "ReadPDF", file_path)
        try:
            loader = PyPDFLoader(file_path)
            pages = loader.load()
            text = "\n".join([p.page_content for p in pages])
            self.acontext.log_observation("FaturaAgent", f"PDF lido com {len(text)} caracteres.")
            return text[:4000] # Limitando para não estourar contexto
        except Exception as e:
            error_msg = f"Erro ao ler PDF: {str(e)}"
            self.acontext.log_observation("FaturaAgent", error_msg)
            return error_msg

    def validate_data(self, json_str: str) -> str:
        """Valida dados básicos."""
        self.acontext.log_action("FaturaAgent", "ValidateData", json_str)
        try:
            data = json.loads(json_str)
            if "valor_total" in data and not isinstance(data["valor_total"], (int, float)):
                 return "Erro: valor_total deve ser numérico."
            return "Dados parecem válidos."
        except json.JSONDecodeError:
            return "Erro: JSON inválido."

    def _build_system_prompt(self) -> str:
        tool_desc = "\n".join([f"{t.name}: {t.description}" for t in self.tools])
        tool_names = ", ".join([t.name for t in self.tools])
        
        return f"""Você é um extrator de dados de faturas de energia.
Extraia: Unidade (nome, endereço), Datas (ref, venc), Valores (total, consumo, demanda), Impostos (ICMS, PIS, COFINS), Bandeira, Itens.

Ferramentas:
{tool_desc}

Formato ReAct OBRIGATÓRIO:
Question: Entrada
Thought: Raciocínio
Action: [{tool_names}]
Action Input: Entrada da ação
Observation: Resultado
...
Final Answer: JSON válido APENAS.

Exemplo JSON:
{{
  "unidade_consumidora": {{ "nome": "...", "endereco": "..." }},
  "datas": {{ "mes_referencia": 1, "ano_referencia": 2024, "vencimento": "YYYY-MM-DD" }},
  "valores": {{ "total": 0.0, "consumo": 0.0, "demanda": 0.0 }},
  "impostos": {{ "icms": 0.0, "pis": 0.0, "cofins": 0.0 }},
  "bandeira_tarifaria": "VERDE",
  "itens_fatura": [ {{ "descricao": "...", "quantidade": 0.0, "valor": 0.0 }} ]
}}
"""

    def run(self, file_path: str) -> Dict[str, Any]:
        """Executa o loop ReAct manualmente."""
        self.acontext.log_thought("FaturaAgent", f"Iniciando extração para {file_path}")
        
        if not self.llm:
            logger.error("LLM não inicializado. Verifique as chaves de API.")
            return {}

        query = f"Extraia os dados do arquivo: {file_path}"
        messages = [
            SystemMessage(content=self._build_system_prompt()),
            HumanMessage(content=f"Question: {query}")
        ]
        
        max_steps = 5
        current_step = 0
        
        while current_step < max_steps:
            current_step += 1
            
            # Invoca LLM
            try:
                response = self.llm.invoke(messages)
                content = response.content
                if isinstance(content, list):
                    content = " ".join([str(c) for c in content])
                messages.append(AIMessage(content=content))
                
                # Log do pensamento
                self.acontext.log_thought("FaturaAgent", content)
                print(f"--- Step {current_step} Output ---\n{content}\n-----------------------")
                
                # Verifica se terminou
                if "Final Answer:" in content:
                    final_answer = content.split("Final Answer:")[-1].strip()
                    try:
                        # Limpeza de markdown json
                        clean_json = final_answer.replace("```json", "").replace("```", "").strip()
                        return json.loads(clean_json)
                    except:
                        logger.error(f"Falha ao parsear JSON final: {final_answer}")
                        return {}
                
                # Parse Action
                action_match = re.search(r"Action:\s*(.*)", content)
                action_input_match = re.search(r"Action Input:\s*(.*)", content)
                
                if action_match and action_input_match:
                    action = action_match.group(1).strip()
                    action_input = action_input_match.group(1).strip()
                    
                    # Encontra ferramenta
                    tool = next((t for t in self.tools if t.name == action), None)
                    
                    if tool:
                        observation = tool.func(action_input)
                    else:
                        observation = f"Erro: Ferramenta {action} não encontrada."
                    
                    messages.append(HumanMessage(content=f"Observation: {observation}"))
                else:
                    # Se não achou ação nem final answer, força o agente a continuar ou parar
                    messages.append(HumanMessage(content="Observation: Não entendi. Por favor use o formato Action: ... Action Input: ... ou Final Answer: ..."))
            except Exception as e:
                logger.error(f"Erro na invocação do LLM: {e}")
                print(f"Erro LLM: {e}")
                self.acontext.log_observation("FaturaAgent", f"Erro LLM: {e}")
                break
        
        return {}
