import requests
import logging
from datetime import date
from sqlalchemy.orm import Session
from src.models.entities import Base
from sqlalchemy import Column, Integer, String, Float, Date

# Modelo para Cache de Tarifas
class TarifaAneel(Base):
    __tablename__ = "tarifas_aneel"
    
    id = Column(Integer, primary_key=True, index=True)
    distribuidora = Column(String, index=True) # Ex: ENEL RJ
    data_inicio_vigencia = Column(Date, nullable=False)
    data_fim_vigencia = Column(Date, nullable=False)
    
    # Valores Tarifários
    tusd_kwh = Column(Float, nullable=False) # Consumo TUSD
    te_kwh = Column(Float, nullable=False)   # Consumo TE
    tusd_kw = Column(Float, nullable=True)   # Demanda TUSD (Apenas Grupo A)
    
    modalidade = Column(String, nullable=True) # Ex: Azul, Verde, Convencional
    subgrupo = Column(String, nullable=True) # Ex: A4, B3

class BandeiraAneel(Base):
    __tablename__ = "bandeiras_aneel"
    
    id = Column(Integer, primary_key=True, index=True)
    mes = Column(Integer, nullable=False)
    ano = Column(Integer, nullable=False)
    tipo_bandeira = Column(String, nullable=False) # VERDE, AMARELA, VERMELHA_1, VERMELHA_2
    valor_adicional = Column(Float, nullable=False) # Valor por 100 kWh

class AneelService:
    """
    Serviço para consulta de tarifas e bandeiras na API de Dados Abertos da ANEEL (CKAN).
    Implementa estratégia de Cache-Aside com banco de dados PostgreSQL.
    """
    
    CKAN_API_URL = "https://dadosabertos.aneel.gov.br/api/3/action/datastore_search"
    RESOURCE_ID_TARIFAS = "fcf2906c-7c32-4b9b-a637-054e7a5234f4" 
    RESOURCE_ID_BANDEIRAS = "5e86c221-09fa-4580-9a7e-96113b340192" # Exemplo de ID para bandeiras
    
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(__name__)

    def get_bandeira(self, mes: int, ano: int) -> dict:
        """
        Busca a bandeira tarifária vigente para o mês/ano.
        """
        # 1. Busca no Cache
        bandeira_cache = self.db.query(BandeiraAneel).filter(
            BandeiraAneel.mes == mes,
            BandeiraAneel.ano == ano
        ).first()
        
        if bandeira_cache:
            return {
                "tipo": bandeira_cache.tipo_bandeira,
                "valor_adicional": bandeira_cache.valor_adicional,
                "fonte": "CACHE"
            }
            
        # 2. Busca na API (Mockada por enquanto)
        try:
            dados_api = self._fetch_bandeira_from_aneel(mes, ano)
            if dados_api:
                # 3. Salva no Cache
                nova_bandeira = BandeiraAneel(
                    mes=mes,
                    ano=ano,
                    tipo_bandeira=dados_api["tipo"],
                    valor_adicional=dados_api["valor_adicional"]
                )
                self.db.add(nova_bandeira)
                self.db.commit()
                
                return {
                    "tipo": dados_api["tipo"],
                    "valor_adicional": dados_api["valor_adicional"],
                    "fonte": "API_ANEEL"
                }
        except Exception as e:
            self.logger.error(f"Erro ao buscar bandeira: {e}")
            
        # Fallback: Bandeira Verde
        return {"tipo": "VERDE", "valor_adicional": 0.0, "fonte": "FALLBACK"}

    def get_tarifa(self, distribuidora: str, data_referencia: date, grupo: str) -> dict:
        """
        Busca a tarifa vigente.
        Suporta Grupo A (Demanda + Consumo) e Grupo B (Consumo).
        """
        
        # Normalização para Enel RJ (São Gonçalo)
        if "Enel" in distribuidora or "ENEL" in distribuidora:
            distribuidora_aneel = "AMPLA" 
        else:
            distribuidora_aneel = distribuidora
            
        # 1. Busca no Cache Local
        tarifa_cache = self.db.query(TarifaAneel).filter(
            TarifaAneel.distribuidora == distribuidora_aneel,
            TarifaAneel.subgrupo == grupo,
            TarifaAneel.data_inicio_vigencia <= data_referencia,
            TarifaAneel.data_fim_vigencia >= data_referencia
        ).first()
        
        if tarifa_cache:
            self.logger.info(f"Tarifa encontrada no cache para {distribuidora_aneel}")
            return {
                "tusd_kwh": tarifa_cache.tusd_kwh,
                "te_kwh": tarifa_cache.te_kwh,
                "tusd_kw": tarifa_cache.tusd_kw,
                "fonte": "CACHE"
            }
            
        # 2. Consulta API Externa
        self.logger.info(f"Consultando API ANEEL para {distribuidora_aneel}...")
        try:
            dados_api = self._fetch_from_aneel(distribuidora_aneel, data_referencia, grupo)
            
            if dados_api:
                # 3. Salva no Cache
                nova_tarifa = TarifaAneel(
                    distribuidora=distribuidora_aneel,
                    data_inicio_vigencia=dados_api["inicio_vigencia"],
                    data_fim_vigencia=dados_api["fim_vigencia"],
                    tusd_kwh=dados_api["tusd_kwh"],
                    te_kwh=dados_api["te_kwh"],
                    tusd_kw=dados_api.get("tusd_kw"),
                    subgrupo=grupo,
                    modalidade="Verde" # Exemplo
                )
                self.db.add(nova_tarifa)
                self.db.commit()
                
                return {
                    "tusd_kwh": dados_api["tusd_kwh"],
                    "te_kwh": dados_api["te_kwh"],
                    "tusd_kw": dados_api.get("tusd_kw"),
                    "fonte": "API_ANEEL"
                }
                
        except Exception as e:
            self.logger.error(f"Erro na integração ANEEL: {e}")
            
        return None

    def get_tarifa_modalidade(self, distribuidora: str, modalidade: str, subgrupo: str) -> dict:
        """
        Retorna a estrutura tarifária completa para uma modalidade específica (AZUL ou VERDE).
        Usado para simulações.
        """
        # Normalização
        if "Enel" in distribuidora or "ENEL" in distribuidora:
            distribuidora_aneel = "AMPLA"
        else:
            distribuidora_aneel = distribuidora

        # Mock de valores realistas para Enel RJ (A4)
        if distribuidora_aneel == "AMPLA" and subgrupo.startswith("A"):
            if modalidade == "VERDE":
                return {
                    "demanda_kw": 23.50,         # Demanda Única
                    "consumo_ponta_kwh": 1.85,   # TUSD+TE Ponta (Caro)
                    "consumo_fora_ponta_kwh": 0.62 # TUSD+TE Fora Ponta
                }
            elif modalidade == "AZUL":
                return {
                    "demanda_ponta_kw": 42.10,
                    "demanda_fora_ponta_kw": 16.50,
                    "consumo_ponta_kwh": 0.95,
                    "consumo_fora_ponta_kwh": 0.62
                }
        
        # Default/Fallback
        return {
            "demanda_kw": 20.00,
            "consumo_ponta_kwh": 1.50,
            "consumo_fora_ponta_kwh": 0.50
        }

    def _fetch_from_aneel(self, distribuidora: str, data_ref: date, subgrupo: str) -> dict:
        """
        Busca na API do CKAN.
        Retorna valores simulados realistas para Enel RJ em São Gonçalo.
        """
        
        # Simulação de valores reais para Enel RJ (AMPLA)
        if distribuidora == "AMPLA":
            inicio_vigencia = date(data_ref.year, 3, 15)
            fim_vigencia = date(data_ref.year + 1, 3, 14)
            
            if subgrupo.startswith("A"): # Grupo A (Ex: A4)
                # Tarifas Binômias (Demanda + Consumo)
                # Valores aproximados Resolução Homologatória 2024
                return {
                    "tusd_kw": 23.50,  # R$/kW (Demanda)
                    "tusd_kwh": 0.18,  # R$/kWh (Ponta/Fora Ponta média ou FP)
                    "te_kwh": 0.33,    # R$/kWh
                    "inicio_vigencia": inicio_vigencia,
                    "fim_vigencia": fim_vigencia
                }
            else: # Grupo B (Ex: B3)
                # Tarifas Monômias (Apenas Consumo)
                return {
                    "tusd_kw": None,
                    "tusd_kwh": 0.52, # R$/kWh
                    "te_kwh": 0.38,   # R$/kWh
                    "inicio_vigencia": inicio_vigencia,
                    "fim_vigencia": fim_vigencia
                }
            
        # Fallback genérico
        return {
            "tusd_kw": None,
            "tusd_kwh": 0.50, 
            "te_kwh": 0.35,
            "inicio_vigencia": date(data_ref.year, 1, 1),
            "fim_vigencia": date(data_ref.year, 12, 31)
        }

    def _fetch_bandeira_from_aneel(self, mes: int, ano: int) -> dict:
        """
        Simula a busca de bandeira tarifária.
        """
        # Em um cenário real, faria requests.get no CKAN com filtro por mes/ano
        
        # Simulação de Bandeiras (Histórico recente aproximado)
        # 2024: Maioria Verde, algumas Amarelas no final do ano
        if ano == 2024:
            if mes >= 9: # Set-Dez: Seca
                return {"tipo": "VERMELHA_1", "valor_adicional": 4.46} # R$ 4,46 a cada 100 kWh
            return {"tipo": "VERDE", "valor_adicional": 0.0}
            
        # 2025: Previsão (Mock)
        if ano == 2025:
            return {"tipo": "VERDE", "valor_adicional": 0.0}
            
        # Default Antigo
        return {"tipo": "VERDE", "valor_adicional": 0.0}
