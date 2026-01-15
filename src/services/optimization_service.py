from typing import List, Dict
from src.models.entities import FaturaEnergia, ItemFatura, TipoItemFaturaEnum
from src.services.aneel_service import AneelService
from src.database.connection import SessionLocal

class OptimizationService:
    """
    Serviço para otimização de contratos de energia (Grupo A).
    Realiza simulações de enquadramento tarifário (Verde vs Azul) e demanda contratada.
    """

    def __init__(self):
        self.db = SessionLocal()
        self.aneel_service = AneelService(self.db)

    def otimizar_contrato(self, faturas: List[FaturaEnergia]) -> Dict:
        """
        Analisa o histórico de faturas e sugere o melhor enquadramento e demanda.
        """
        if not faturas:
            return {"erro": "Sem histórico de faturas para análise."}

        # 1. Extração de Perfil de Consumo e Demanda
        historico = self._extrair_perfil(faturas)
        
        # 2. Cálculo da Demanda Ótima (Baseado no Max medido)
        # Assumindo que a demanda medida disponível é a máxima do ciclo (geralmente Fora Ponta)
        max_demanda_medida = max(h["demanda_medida"] for h in historico)
        
        # Margem de segurança de 5% para evitar ultrapassagem
        demanda_otima_contratada = max_demanda_medida # * 1.05 (Conservador: Contratar o pico)
        
        # Para Azul, precisamos de Ponta e Fora Ponta. 
        # Se não temos medição separada, assumimos um perfil típico comercial (Ponta = 10% da FP)
        demanda_otima_ponta = demanda_otima_contratada * 0.1 
        demanda_otima_fora_ponta = demanda_otima_contratada

        # 3. Simulação de Custos
        # Busca tarifas simuladas (Enel RJ - A4)
        distribuidora = "Enel RJ" # Poderia vir da fatura
        tarifa_verde = self.aneel_service.get_tarifa_modalidade(distribuidora, "VERDE", "A4")
        tarifa_azul = self.aneel_service.get_tarifa_modalidade(distribuidora, "AZUL", "A4")

        custo_anual_verde = 0.0
        custo_anual_azul = 0.0

        for mes in historico:
            # Simulação VERDE
            # Custo Demanda (Única) + Consumo Ponta (Caro) + Consumo Fora Ponta
            custo_demanda_verde = demanda_otima_contratada * tarifa_verde["demanda_kw"]
            custo_consumo_verde = (mes["consumo_ponta"] * tarifa_verde["consumo_ponta_kwh"]) + \
                                  (mes["consumo_fora_ponta"] * tarifa_verde["consumo_fora_ponta_kwh"])
            custo_anual_verde += custo_demanda_verde + custo_consumo_verde

            # Simulação AZUL
            # Custo Demanda (Ponta + FP) + Consumo Ponta (Barato) + Consumo Fora Ponta
            custo_demanda_azul = (demanda_otima_ponta * tarifa_azul["demanda_ponta_kw"]) + \
                                 (demanda_otima_fora_ponta * tarifa_azul["demanda_fora_ponta_kw"])
            custo_consumo_azul = (mes["consumo_ponta"] * tarifa_azul["consumo_ponta_kwh"]) + \
                                 (mes["consumo_fora_ponta"] * tarifa_azul["consumo_fora_ponta_kwh"])
            custo_anual_azul += custo_demanda_azul + custo_consumo_azul

        # 4. Conclusão
        economico = "VERDE" if custo_anual_verde < custo_anual_azul else "AZUL"
        economia = abs(custo_anual_verde - custo_anual_azul)
        
        return {
            "analise_periodo_meses": len(faturas),
            "demanda_maxima_medida": max_demanda_medida,
            "sugestao_demanda_contratada": demanda_otima_contratada,
            "sugestao_modalidade": economico,
            "custo_estimado_anual_verde": custo_anual_verde,
            "custo_estimado_anual_azul": custo_anual_azul,
            "economia_estimada_anual": economia,
            "detalhes_tarifas": {
                "verde": tarifa_verde,
                "azul": tarifa_azul
            }
        }

    def _extrair_perfil(self, faturas: List[FaturaEnergia]) -> List[Dict]:
        perfil = []
        for f in faturas:
            consumo_ponta = 0.0
            consumo_fora_ponta = 0.0
            demanda_medida = 0.0
            
            for item in f.itens:
                desc = item.descricao.upper()
                if "PONTA" in desc and "FORA" not in desc:
                    if item.tipo == TipoItemFaturaEnum.CONSUMO_BT or "CONSUMO" in desc:
                        consumo_ponta += item.quantidade
                elif "FORA PONTA" in desc:
                    if item.tipo == TipoItemFaturaEnum.CONSUMO_BT or "CONSUMO" in desc:
                        consumo_fora_ponta += item.quantidade
                elif "DEMANDA" in desc:
                    # Assume a maior demanda encontrada como a demanda medida do mês
                    if item.quantidade > demanda_medida:
                        demanda_medida = item.quantidade
            
            # Fallback se não achou ponta/fora ponta explícito
            # Assume perfil típico: 15% Ponta, 85% Fora Ponta
            total_consumo = sum(i.quantidade for i in f.itens if i.tipo == TipoItemFaturaEnum.CONSUMO_BT or "CONSUMO" in i.descricao.upper())
            if consumo_ponta == 0 and consumo_fora_ponta == 0 and total_consumo > 0:
                consumo_ponta = total_consumo * 0.15
                consumo_fora_ponta = total_consumo * 0.85

            perfil.append({
                "mes": f.mes_referencia,
                "ano": f.ano_referencia,
                "consumo_ponta": consumo_ponta,
                "consumo_fora_ponta": consumo_fora_ponta,
                "demanda_medida": demanda_medida
            })
        return perfil

    def __del__(self):
        self.db.close()
