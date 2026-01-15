import re
from datetime import datetime, date
from langchain_community.document_loaders import PyPDFLoader
import logging

# DTO Imports
from src.dto.fatura import Fatura
from src.dto.instalacao import Instalacao
from src.dto.referencia import Referencia
from src.dto.bandeira_tarifaria import BandeiraTarifaria
from src.dto.imposto import Imposto
from src.dto.item_fatura import ItemFatura
from src.dto.tipo_item_fatura import TipoItemFatura
from src.dto.unidade import Unidade
from src.dto.medidor import Medidor
from src.dto.concessionaria import Concessionaria
from src.dto.tipo_grupo import TipoGrupo
from src.dto.tipo_bandeira_tarifaria import TipoBandeiraTarifaria
from src.dto.indicadores_continuidade import ConjuntoIndicadores, IndicadorContinuidade

class OCRService:
    """
    Serviço responsável por extrair dados de faturas PDF e convertê-los em DTOs.
    Utiliza LangChain para leitura e Regex para parsing.
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def processar_pdf(self, caminho_arquivo: str) -> Fatura:
        """
        Lê um PDF e retorna uma instância de Fatura (DTO) populada.
        Tenta usar Agente ReAct (LangChain) primeiro, com fallback para Regex.
        """
        try:
            dados = {}
            usou_agente = False
            
            # 1. Tentativa com Agente
            try:
                from src.agents.fatura_agent import FaturaExtractionAgent
                agent = FaturaExtractionAgent()
                print(f"DEBUG: Agent LLM initialized? {agent.llm is not None}")
                if agent.llm:
                    agent_data = agent.run(caminho_arquivo)
                    if agent_data:
                        dados = agent_data
                        usou_agente = True
                        self.logger.info(f"Sucesso na extração via Agente para {caminho_arquivo}")
            except Exception as e:
                self.logger.warning(f"Falha no Agente ReAct: {e}. Usando fallback Regex e enviando para Retry Queue.")
                # Adiciona à fila de retry para tentativa posterior
                try:
                    from src.services.retry_service import retry_service
                    # Inicia o worker se não estiver rodando (lazy start)
                    if not retry_service.running:
                        retry_service.start_worker()
                    retry_service.add_to_retry(caminho_arquivo)
                except Exception as retry_err:
                    self.logger.error(f"Erro ao adicionar à fila de retry: {retry_err}")

            # 1.5. Flatten Agent Data if necessary
            if usou_agente and dados:
                # Mapeia estrutura aninhada do Agente para estrutura plana esperada pelo OCRService
                if "valores" in dados:
                    valores = dados["valores"]
                    dados["valor_total"] = valores.get("total", 0.0)
                    dados["consumo"] = valores.get("consumo", 0.0)
                    dados["demanda"] = valores.get("demanda", 0.0)
                
                if "datas" in dados:
                    datas = dados["datas"]
                    dados["mes"] = datas.get("mes_referencia")
                    dados["ano"] = datas.get("ano_referencia")
                    dados["data_atual"] = datas.get("vencimento") # Usa vencimento como data referência se faltar leitura
                
                if "unidade_consumidora" in dados:
                    uc = dados["unidade_consumidora"]
                    dados["endereco_completo"] = uc.get("endereco")
                    dados["logradouro"] = uc.get("endereco")

                if "impostos" in dados:
                    impostos = dados["impostos"]
                    dados["icms"] = impostos.get("icms", 0.0)
                    dados["pis"] = impostos.get("pis", 0.0)
                    dados["cofins"] = impostos.get("cofins", 0.0)

            # 2. Fallback ou Complemento com Regex
            if not usou_agente or not dados:
                texto_extraido = self._extrair_texto(caminho_arquivo)
                dados_regex = self._parsear_texto(texto_extraido)
                dados = dados_regex # Se falhou agente, usa regex
            
            # 3. Merge se necessário (se usou agente mas quer garantir campos ou validar)
            if usou_agente:
                try:
                    texto_extraido = self._extrair_texto(caminho_arquivo)
                    dados_regex = self._parsear_texto(texto_extraido)
                    for k, v in dados_regex.items():
                        # Preenche buracos do agente com regex (ex: medidor, datas específicas)
                        if k not in dados or not dados[k]:
                            dados[k] = v
                except:
                    pass

            # 4. Construção dos DTOs aninhados
            
            # Mock de Instalação/Unidade para compor o DTO
            endereco_str = dados.get("logradouro", dados.get("endereco_completo", "Endereço não extraído"))
            cep_str = dados.get("cep", "")
            bairro_str = dados.get("bairro", "")
            cidade_str = dados.get("cidade", "São Gonçalo")
            estado_str = dados.get("estado", "RJ")
            
            from src.dto.endereco import Endereco
            endereco_dto = Endereco(
                id=0, 
                tipo_logradouro="", 
                logradouro=endereco_str, 
                numero="", 
                complemento="", 
                bairro=bairro_str, 
                cidade=cidade_str, 
                estado=estado_str, 
                cep=cep_str, 
                latitude=0.0, 
                longitude=0.0
            )
            
            unidade_mock = Unidade(id=0, nome="Unidade Mock", endereco=endereco_dto, contato=None)
            
            medidor_id = dados.get("medidor", "MOCK")
            instalacao_mock = Instalacao(
                id=0, 
                unidade=unidade_mock, 
                medidor=Medidor(id=0, identificador=medidor_id, constante_kwh=1.0, constante_kw=1.0, constante_kvarh=1.0),
                concessionaria=Concessionaria(id=0, nome="Enel RJ", sigla="ENEL"),
                tipo_grupo=TipoGrupo.B
            )
            
            referencia = Referencia(ano=dados.get("ano"), mes=dados.get("mes"))
            
            bandeira_mock = BandeiraTarifaria(id=0, referencia=referencia, tipo=TipoBandeiraTarifaria.VERDE, custo_adicional_por_100_kwh=0.0)
            
            imposto_dto = Imposto(
                pis=dados.get("pis", 0.0), 
                cofins=dados.get("cofins", 0.0), 
                icms=dados.get("icms", 0.0)
            )
            
            itens = []
            
            # 4.1 Se tiver itens do Agente, usa eles
            if usou_agente and "itens_fatura" in dados and isinstance(dados["itens_fatura"], list):
                for item_dict in dados["itens_fatura"]:
                    desc = item_dict.get("descricao", "").upper()
                    qtd = float(item_dict.get("quantidade", 0.0))
                    val = float(item_dict.get("valor", 0.0))
                    
                    tipo = TipoItemFatura.OUTROS
                    if "PONTA" in desc and "FORA" not in desc:
                        tipo = TipoItemFatura.CONSUMO_P
                    elif "FORA PONTA" in desc:
                        tipo = TipoItemFatura.CONSUMO_FP
                    elif "DEMANDA" in desc:
                        tipo = TipoItemFatura.DEMANDA_ATIVA
                    elif "CONSUMO" in desc or "ENERGIA" in desc:
                        tipo = TipoItemFatura.CONSUMO_BT
                    
                    # Calcula tarifa implícita
                    tarifa = val / qtd if qtd > 0 else 0.0
                    
                    itens.append(ItemFatura(
                        tipo=tipo,
                        descricao=item_dict.get("descricao", "Item"),
                        quantidade=qtd,
                        tarifa=tarifa,
                        valor_total_faturado=val
                    ))
            
            # 4.2 Se não tiver itens (ou for Regex), constrói manualmente
            if not itens:
                if dados.get("consumo_ponta", 0) > 0:
                    itens.append(ItemFatura(
                        tipo=TipoItemFatura.CONSUMO_P,
                        descricao="Consumo Ponta (Extraído)",
                        quantidade=dados.get("consumo_ponta"),
                        tarifa=dados.get("tarifa_unitaria", 0.0), 
                        valor_total_faturado=0.0
                    ))
                
                if dados.get("consumo_fora_ponta", 0) > 0:
                    itens.append(ItemFatura(
                        tipo=TipoItemFatura.CONSUMO_FP,
                        descricao="Consumo Fora Ponta (Extraído)",
                        quantidade=dados.get("consumo_fora_ponta"),
                        tarifa=dados.get("tarifa_unitaria", 0.0),
                        valor_total_faturado=0.0
                    ))

                if dados.get("consumo", 0) > 0 and not dados.get("consumo_ponta") and not dados.get("consumo_fora_ponta"):
                    itens.append(ItemFatura(
                        tipo=TipoItemFatura.CONSUMO_BT,
                        descricao="Consumo Ativo",
                        quantidade=dados.get("consumo"),
                        tarifa=dados.get("tarifa_unitaria", 0.0), 
                        valor_total_faturado=0.0
                    ))
                
                if dados.get("valor_total", 0) > 0:
                    itens.append(ItemFatura(
                        tipo=TipoItemFatura.CIP,
                        descricao="Valor Total Extraído (Legacy)",
                        quantidade=1.0,
                        tarifa=dados.get("valor_total"),
                        valor_total_faturado=dados.get("valor_total")
                    ))
                
                if dados.get("demanda", 0) > 0:
                     itens.append(ItemFatura(
                        tipo=TipoItemFatura.DEMANDA_ATIVA,
                        descricao="Demanda Medida",
                        quantidade=dados.get("demanda"),
                        tarifa=0.0,
                        valor_total_faturado=0.0
                    ))
            
            if not itens:
                itens.append(ItemFatura(
                    tipo=TipoItemFatura.CONSUMO_BT,
                    descricao="Consumo Não Identificado (Fallback)",
                    quantidade=0.0,
                    tarifa=0.0,
                    valor_total_faturado=0.0
                ))
            
            # 4.5 Auditoria com Agente (Se houver dados estruturados)
            relatorio_auditoria = None
            if usou_agente and dados:
                try:
                    from src.agents.audit_agent import AuditAgent
                    auditor = AuditAgent()
                    if auditor.llm:
                        self.logger.info("Iniciando auditoria com Agente...")
                        # Sanitiza dados para JSON (converte datas para string)
                        dados_sanitizados = dados.copy()
                        for k, v in dados_sanitizados.items():
                            if isinstance(v, (datetime, date)):
                                dados_sanitizados[k] = v.isoformat()
                        
                        relatorio_auditoria = auditor.run(dados_sanitizados)
                except Exception as e:
                    self.logger.error(f"Erro na auditoria com agente: {e}")

            # 4.6 Indicadores de Continuidade
            indicadores_dto = None
            if "indicadores" in dados:
                inds = dados["indicadores"]
                
                def build_ind(nome):
                    if nome in inds:
                        return IndicadorContinuidade(
                            nome=nome,
                            limite_mensal=inds[nome]["limite"],
                            apurado_mensal=inds[nome]["apurado"]
                        )
                    return None

                indicadores_dto = ConjuntoIndicadores(
                    dic=build_ind("DIC"),
                    fic=build_ind("FIC"),
                    dmic=build_ind("DMIC"),
                    dicri=build_ind("DICRI")
                )

            fatura_dto = Fatura(
                instalacao=instalacao_mock,
                referencia=referencia,
                numero_nf="N/A",
                vencimento=dados.get("data_atual"),
                bandeira=bandeira_mock,
                imposto=imposto_dto,
                relatorio_auditoria=relatorio_auditoria,
                indicadores=indicadores_dto,
                itens=itens
            )
            
            return fatura_dto

        except Exception as e:
            self.logger.error(f"Erro ao processar PDF {caminho_arquivo}: {str(e)}")
            raise

    def _extrair_texto(self, caminho_arquivo: str) -> str:
        """Usa PyPDFLoader do LangChain para extrair texto bruto"""
        loader = PyPDFLoader(caminho_arquivo)
        pages = loader.load()
        texto_completo = "\n".join([p.page_content for p in pages])
        return texto_completo

    def _parsear_texto(self, texto: str) -> dict:
        """
        Aplica Regex para encontrar padrões comuns em faturas de energia.
        """
        dados = {
            "consumo": 0.0,
            "demanda": 0.0,
            "valor_total": 0.0,
            "mes": 1,
            "ano": 2024,
            "data_anterior": datetime.now().date(),
            "data_atual": datetime.now().date()
        }
        
        # Datas
        datas = re.findall(r"(\d{2}/\d{2}/\d{4})", texto)
        if len(datas) >= 2:
            try:
                # Tenta pegar as duas últimas datas encontradas, que geralmente são as de leitura
                dados["data_anterior"] = datetime.strptime(datas[-2], "%d/%m/%Y").date()
                dados["data_atual"] = datetime.strptime(datas[-1], "%d/%m/%Y").date()
                dados["mes"] = dados["data_atual"].month
                dados["ano"] = dados["data_atual"].year
            except:
                pass # Mantém defaults
        
        # Valor Total (Procura por R$ X.XXX,XX)
        valores = re.findall(r"R\$\s?(\d{1,3}(?:\.\d{3})*,\d{2})", texto)
        if valores:
            try:
                valores_float = [float(v.replace(".", "").replace(",", ".")) for v in valores]
                dados["valor_total"] = max(valores_float)
            except:
                pass

        # Consumo (kWh) - Regex melhorado para pegar "Consumo Ativo" ou apenas números seguidos de kWh
        # Ex: "Consumo Ativo 1.500 kWh" ou "1500 kWh"
        consumo = re.search(r"(?:Consumo|Ativo).*?(\d{1,3}(?:\.\d{3})*)\s?kWh", texto, re.IGNORECASE | re.DOTALL)
        if not consumo:
             # Tentativa genérica
             consumo = re.search(r"(\d{1,3}(?:\.\d{3})*)\s?kWh", texto, re.IGNORECASE)
             
        if consumo:
            try:
                dados["consumo"] = float(consumo.group(1).replace(".", "").replace(",", "."))
            except:
                pass
        
        # Consumo Ponta / Fora Ponta (Grupo A)
        consumo_ponta = re.search(r"(?:Ponta|P\.)\s+(\d{1,3}(?:\.\d{3})*)\s?kWh", texto, re.IGNORECASE)
        if consumo_ponta:
            try:
                dados["consumo_ponta"] = float(consumo_ponta.group(1).replace(".", "").replace(",", "."))
            except:
                pass

        consumo_fp = re.search(r"(?:Fora Ponta|F\.P\.|FP)\s+(\d{1,3}(?:\.\d{3})*)\s?kWh", texto, re.IGNORECASE)
        if consumo_fp:
            try:
                dados["consumo_fora_ponta"] = float(consumo_fp.group(1).replace(".", "").replace(",", "."))
            except:
                pass

        # Demanda (kW) - Melhora para capturar "Demanda Medida" ou "Demanda Faturada"
        demanda = re.search(r"(?:Demanda|Potência).*?(?:Medida|Faturada|Lida).*?(\d{1,3}(?:\.\d{3})*)\s?kW", texto, re.IGNORECASE)
        if not demanda:
            demanda = re.search(r"Demanda.*?(\d{1,3}(?:\.\d{3})*)\s?kW", texto, re.IGNORECASE)
            
        if demanda:
            try:
                dados["demanda"] = float(demanda.group(1).replace(".", "").replace(",", "."))
            except:
                pass
        
        # Medidor
        # Estratégias: "Medidor", "No. Medidor", seguido de alfanumérico
        medidor_match = re.search(r"(?:Medidor|No\.?\s*Medidor)[:\s]*([A-Z0-9]+)", texto, re.IGNORECASE)
        if medidor_match:
             dados["medidor"] = medidor_match.group(1)
            
        # Endereço
        # Estratégia: Procurar linha que contém o CEP
        cep_match = re.search(r"\d{5}-\d{3}", texto)
        if cep_match:
            dados["cep"] = cep_match.group(0)
            linhas = texto.split('\n')
            for i, linha in enumerate(linhas):
                if cep_match.group(0) in linha:
                    # A linha do CEP geralmente contém: Bairro - Cidade - UF - CEP
                    # A linha anterior geralmente contém: Logradouro, Número
                    
                    endereco_completo = linha.strip()
                    
                    # Tentar extrair Cidade e UF da linha do CEP
                    # Ex: CENTRO - SAO GONCALO - RJ - 24440-420
                    partes = linha.split('-')
                    if len(partes) >= 3:
                        # Assumindo formato: ... - Cidade - UF - CEP
                        dados["estado"] = partes[-2].strip()
                        dados["cidade"] = partes[-3].strip()
                        if len(partes) >= 4:
                            dados["bairro"] = partes[-4].strip()

                    # Se tiver linha anterior, pega como logradouro
                    if i > 0:
                        linha_anterior = linhas[i-1].strip()
                        # Evita pegar linhas que não parecem endereço (ex: datas, valores)
                        if not re.search(r"R\$|\d{2}/\d{2}", linha_anterior):
                            endereco_completo = linha_anterior + ", " + endereco_completo
                            dados["logradouro"] = linha_anterior
                            
                    dados["endereco_completo"] = endereco_completo
                    break
            
        # Impostos (Alíquotas)
        # Procura por padrões como "ICMS ... 18,00" ou "ICMS 18%"
        # ICMS
        icms = re.search(r"ICMS.*?(\d{1,2}(?:,\d{1,2})?)%", texto, re.IGNORECASE)
        if icms:
            try:
                dados["icms"] = float(icms.group(1).replace(",", "."))
            except:
                pass
        
        # PIS
        pis = re.search(r"PIS.*?(\d{1,2}(?:,\d{1,2})?)%", texto, re.IGNORECASE)
        if pis:
            try:
                dados["pis"] = float(pis.group(1).replace(",", "."))
            except:
                pass
                
        # COFINS
        cofins = re.search(r"COFINS.*?(\d{1,2}(?:,\d{1,2})?)%", texto, re.IGNORECASE)
        if cofins:
            try:
                dados["cofins"] = float(cofins.group(1).replace(",", "."))
            except:
                pass
            
        # Tarifa Unitária (Tentativa)
        # Ex: "Tarifa com tributos 0,95" ou "Preço Unit 0,85"
        tarifa_match = re.search(r"(?:Tarifa|Preço Unit).*?(\d{1,2}(?:,\d{2,5})?)", texto, re.IGNORECASE)
        if tarifa_match:
            try:
                dados["tarifa_unitaria"] = float(tarifa_match.group(1).replace(",", "."))
            except:
                pass
                
        # Indicadores de Continuidade (DIC, FIC, DMIC, DICRI)
        # Padrão esperado: Indicador ... Limite ... Apurado
        # Ex: DIC ... 10,00 ... 5,00
        
        indicadores = {}
        
        for ind in ["DIC", "FIC", "DMIC", "DICRI"]:
            # Tenta encontrar linha com o indicador e dois números (Limite e Apurado)
            # Regex flexível para pegar: DIC ... 10,00 ... 5,00
            pattern = rf"{ind}.*?(\d{{1,3}}(?:,\d{{2}})?).*?(\d{{1,3}}(?:,\d{{2}})?) "
            match = re.search(pattern, texto, re.IGNORECASE | re.DOTALL)
            if match:
                try:
                    limite = float(match.group(1).replace(",", "."))
                    apurado = float(match.group(2).replace(",", "."))
                    indicadores[ind] = {"limite": limite, "apurado": apurado}
                except:
                    pass
        
        if indicadores:
            dados["indicadores"] = indicadores

        return dados
