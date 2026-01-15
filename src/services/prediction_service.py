import pandas as pd
import numpy as np
from typing import List, Dict, Optional
from datetime import date, timedelta

class PredictionService:
    """
    Serviço de Inteligência Preditiva para projeção de consumo de energia.
    Baseado no artigo da SEPM (Sistemas de Energia Pública Municipal).
    """

    def prever_consumo(self, historico_consumo: List[Dict[str, any]], meses_a_prever: int = 3) -> Dict:
        """
        Realiza a previsão de consumo para os próximos meses.
        
        Args:
            historico_consumo: Lista de dicts com {'data': date, 'consumo': float}
            meses_a_prever: Quantidade de meses futuros para prever
            
        Returns:
            Dict com 'previsoes': List[{'data': date, 'consumo_previsto': float, 'limite_inferior': float, 'limite_superior': float}]
        """
        if not historico_consumo or len(historico_consumo) < 3:
            return {"erro": "Histórico insuficiente para previsão (mínimo 3 meses)."}

        df = pd.DataFrame(historico_consumo)
        df['data'] = pd.to_datetime(df['data'])
        df = df.sort_values('data')
        
        # Cria variável numérica para o tempo (meses a partir do início)
        df['mes_idx'] = (df['data'].dt.year - df['data'].iloc[0].dt.year) * 12 + \
                        (df['data'].dt.month - df['data'].iloc[0].dt.month)
        
        X = df['mes_idx'].values
        y = df['consumo'].values
        
        # Modelo 1: Regressão Linear Simples (Tendência)
        # y = ax + b
        # Usando numpy.polyfit para grau 1
        coefs = np.polyfit(X, y, 1)
        tendencia_fn = np.poly1d(coefs)
        
        # Modelo 2: Sazonalidade (Simplificada - Média dos meses homólogos se tiver histórico suficiente)
        # Como provavelmente temos pouco histórico (< 1 ano), vamos focar na tendência + média móvel
        
        # Cálculo do erro padrão (RMSE) para intervalo de confiança
        y_pred_hist = tendencia_fn(X)
        rmse = np.sqrt(np.mean((y - y_pred_hist)**2))
        
        previsoes = []
        ultimo_idx = X[-1]
        ultima_data = df['data'].iloc[-1]
        
        for i in range(1, meses_a_prever + 1):
            novo_idx = ultimo_idx + i
            # Próxima data
            prox_data = ultima_data + pd.DateOffset(months=i)
            
            consumo_previsto = tendencia_fn(novo_idx)
            
            # Evita previsão negativa
            if consumo_previsto < 0:
                consumo_previsto = 0.0
                
            previsoes.append({
                "data": prox_data.date(),
                "consumo_previsto": round(consumo_previsto, 2),
                "limite_inferior": round(max(0, consumo_previsto - 1.96 * rmse), 2), # 95% confiança aprox
                "limite_superior": round(consumo_previsto + 1.96 * rmse, 2)
            })
            
        return {
            "metodo": "Regressão Linear Simples",
            "tendencia": "Crescente" if coefs[0] > 0 else "Decrescente",
            "coef_angular": coefs[0],
            "rmse": rmse,
            "previsoes": previsoes
        }
