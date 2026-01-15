import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class SolarService:
    """
    Serviço para simulação de viabilidade de Geração Distribuída (Energia Solar Fotovoltaica).
    Baseado em constantes regionais para São Gonçalo/RJ.
    """

    # Constantes para São Gonçalo, RJ
    IRRADIACAO_MEDIA_DIARIA = 4.85  # kWh/m²/dia (Média anual aproximada para a região)
    PERFORMANCE_RATIO = 0.75        # Eficiência típica do sistema (perdas por temperatura, cabos, inversor)
    DIAS_MES = 30.4                 # Média de dias no mês
    
    # Custos de Mercado (Estimativa 2024/2025 para setor público/comercial)
    CUSTO_INSTALACAO_POR_KWP = 3800.00 # R$/kWp (Equipamentos + Instalação + Projeto)
    
    def simular_viabilidade(self, consumo_medio_mensal_kwh: float, tarifa_media_kwh: float) -> Dict:
        """
        Calcula o dimensionamento e retorno financeiro de um sistema FV.
        
        Args:
            consumo_medio_mensal_kwh: Consumo médio da unidade (kWh/mês).
            tarifa_media_kwh: Valor da tarifa de energia (R$/kWh) com impostos.
            
        Returns:
            Dict com dados do sistema sugerido e análise financeira.
        """
        if consumo_medio_mensal_kwh <= 0:
            return {"erro": "Consumo médio inválido."}

        # 1. Dimensionamento do Sistema (kWp)
        # Fórmula: Potência (kWp) = Consumo (kWh) / (Irradiação * Dias * PR)
        potencia_necessaria_kwp = consumo_medio_mensal_kwh / (self.IRRADIACAO_MEDIA_DIARIA * self.DIAS_MES * self.PERFORMANCE_RATIO)
        
        # Arredonda para cima (módulos comerciais)
        potencia_instalada_kwp = round(potencia_necessaria_kwp * 1.05, 2) # +5% de margem
        
        # 2. Geração Estimada
        geracao_mensal_estimada_kwh = potencia_instalada_kwp * self.IRRADIACAO_MEDIA_DIARIA * self.DIAS_MES * self.PERFORMANCE_RATIO
        
        # 3. Análise Financeira
        custo_total_instalacao = potencia_instalada_kwp * self.CUSTO_INSTALACAO_POR_KWP
        
        economia_mensal = geracao_mensal_estimada_kwh * tarifa_media_kwh
        economia_anual = economia_mensal * 12
        
        # Payback Simples (Anos)
        payback_anos = custo_total_instalacao / economia_anual if economia_anual > 0 else 0
        
        # Impacto Ambiental (Fator de emissão do SIN ~0.086 kgCO2/kWh - variavel, usando média conservadora)
        co2_evitado_ton_ano = (geracao_mensal_estimada_kwh * 12 * 0.086) / 1000
        
        return {
            "potencia_sistema_kwp": potencia_instalada_kwp,
            "geracao_mensal_media_kwh": round(geracao_mensal_estimada_kwh, 2),
            "area_necessaria_m2": round(potencia_instalada_kwp * 6.5, 1), # Aprox 6.5 m²/kWp
            "custo_estimado_instalacao": round(custo_total_instalacao, 2),
            "economia_anual_estimada": round(economia_anual, 2),
            "payback_anos": round(payback_anos, 1),
            "co2_evitado_ton_ano": round(co2_evitado_ton_ano, 2),
            "premissas": {
                "irradiacao_solar": self.IRRADIACAO_MEDIA_DIARIA,
                "tarifa_considerada": tarifa_media_kwh
            }
        }


    def simular_autoconsumo_remoto(self, unidades: list, tarifa_media_kwh: float) -> Dict:
        """
        Simula um cenário de Autoconsumo Remoto (REN 482/687/1000).
        Uma unidade geradora (ex: Escola) abate o consumo de outras (ex: Sede, UBS).
        
        Args:
            unidades: Lista de dicts [{'nome': str, 'consumo_medio': float}]
            tarifa_media_kwh: Tarifa média (R$/kWh)
        """
        consumo_total = sum(u['consumo_medio'] for u in unidades)
        
        # Simula o sistema para o consumo total
        resultado_base = self.simular_viabilidade(consumo_total, tarifa_media_kwh)
        
        if "erro" in resultado_base:
            return resultado_base
            
        # Calcula rateio de créditos
        rateio = []
        for u in unidades:
            percentual = (u['consumo_medio'] / consumo_total) * 100 if consumo_total > 0 else 0
            credito_kwh = (percentual / 100) * resultado_base['geracao_mensal_media_kwh']
            economia = credito_kwh * tarifa_media_kwh
            
            rateio.append({
                "unidade": u['nome'],
                "consumo_original": u['consumo_medio'],
                "percentual_rateio": round(percentual, 2),
                "credito_recebido_kwh": round(credito_kwh, 2),
                "economia_mensal": round(economia, 2)
            })
            
        resultado_base["tipo_modalidade"] = "Autoconsumo Remoto"
        resultado_base["rateio_creditos"] = rateio
        
        return resultado_base
