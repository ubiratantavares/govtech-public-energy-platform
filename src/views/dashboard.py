import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy.orm import Session
import sys
import os
from datetime import date

# Adiciona a raiz do projeto ao PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.database.connection import SessionLocal
from src.models.entities import FaturaEnergia, UnidadeConsumidora, InstalacaoEntity, EnderecoEntity, ItemFatura, TipoItemFaturaEnum

def get_data(session: Session):
    """Busca dados do banco de dados"""
    unidades = session.query(UnidadeConsumidora).all()
    # Eager loading seria ideal aqui, mas vamos confiar no lazy loading por enquanto ou fazer joins se ficar lento
    faturas = session.query(FaturaEnergia).all()
    return units_to_df(unidades), faturas_to_df(faturas)

def units_to_df(unidades):
    data = []
    for u in unidades:
        # Pega a primeira instalação e endereço (simplificação para o dashboard)
        # Em produção, lidar com múltiplas instalações
        instalacao = u.instalacoes[0] if u.instalacoes else None
        endereco = u.endereco
        
        distribuidora = instalacao.concessionaria_nome if instalacao else "N/A"
        lat = endereco.latitude if endereco else 0.0
        lon = endereco.longitude if endereco else 0.0
        
        data.append({
            "id": u.id,
            "nome": u.nome,
            "distribuidora": distribuidora,
            "latitude": lat,
            "longitude": lon
        })
    return pd.DataFrame(data)

def faturas_to_df(faturas):
    data = []
    for f in faturas:
        # Calcula consumo total somando itens de consumo
        consumo_kwh = sum(item.quantidade for item in f.itens if "CONSUMO" in item.tipo.name)
        
        # Acessa unidade através da instalação
        unidade_id = f.instalacao.unidade_id if f.instalacao else None
        
        # Itens formatados para exibição
        itens_list = []
        for item in f.itens:
            itens_list.append({
                "Descricao": item.descricao,
                "Qtd": item.quantidade,
                "Tarifa": item.tarifa_unitaria,
                "Valor": item.valor_item
            })
            
        data.append({
            "id": f.id,
            "unidade_id": unidade_id,
            "mes": f.mes_referencia,
            "ano": f.ano_referencia,
            "consumo_kwh": consumo_kwh,
            "valor_total": f.valor_total_fatura,
            "status_auditoria": f.status_auditoria,
            "relatorio_auditoria": f.relatorio_auditoria,
            "data_vencimento": f.data_vencimento,
            "icms": f.imposto_icms,
            "pis": f.imposto_pis,
            "cofins": f.imposto_cofins,
            "itens": itens_list
        })
    return pd.DataFrame(data)

def render_dashboard():
    st.set_page_config(page_title="Energia Pública Inteligente", layout="wide")
    
    st.title("⚡ Dashboard de Gestão Energética - São Gonçalo")
    st.markdown("---")
    
    # Conexão com Banco
    db = SessionLocal()
    
    try:
        df_unidades, df_faturas = get_data(db)
        
        if df_unidades.empty or df_faturas.empty:
            st.warning("Nenhum dado encontrado. Execute o script de seed para popular o banco.")
            return

        # Sidebar para Filtros
        st.sidebar.header("Filtros")
        lista_unidades = ["Todas"] + df_unidades["nome"].tolist()
        unidade_selecionada = st.sidebar.selectbox("Selecione a Unidade", lista_unidades)
        
        # Filtragem
        if unidade_selecionada != "Todas":
            id_unidade = df_unidades[df_unidades["nome"] == unidade_selecionada]["id"].values[0]
            df_faturas_filtradas = df_faturas[df_faturas["unidade_id"] == id_unidade]
        else:
            df_faturas_filtradas = df_faturas
            
        # --- KPIs Principais ---
        st.subheader("Visão Geral")
        total_gasto = df_faturas_filtradas["valor_total"].sum()
        total_consumo = df_faturas_filtradas["consumo_kwh"].sum()
        faturas_com_alerta = df_faturas_filtradas[df_faturas_filtradas["status_auditoria"] != "OK"].shape[0]
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Gasto (Histórico)", f"R$ {total_gasto:,.2f}")
        col2.metric("Consumo Total (kWh)", f"{total_consumo:,.0f}")
        col3.metric("Faturas com Alerta", f"{faturas_com_alerta}", "Atenção" if faturas_com_alerta > 0 else "Normal")
        
        # KPI de Impostos
        total_impostos = df_faturas_filtradas["icms"].sum() + df_faturas_filtradas["pis"].sum() + df_faturas_filtradas["cofins"].sum()
        percentual_impostos = (total_impostos / total_gasto * 100) if total_gasto > 0 else 0
        col4.metric("Total Impostos Estimados", f"R$ {total_impostos:,.2f}", f"{percentual_impostos:.1f}% da fatura")
        
        st.markdown("---")

        # --- Gráficos e Análises ---
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("Evolução do Consumo (kWh)")
            if not df_faturas_filtradas.empty:
                df_chart = df_faturas_filtradas.sort_values(by=["ano", "mes"])
                df_chart["Periodo"] = df_chart["mes"].astype(str) + "/" + df_chart["ano"].astype(str)
                fig = px.line(df_chart, x="Periodo", y="consumo_kwh", markers=True)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Sem dados para exibir o gráfico.")

        with col_chart2:
            st.subheader("Composição de Impostos")
            if not df_faturas_filtradas.empty:
                # Agrega impostos
                impostos_data = {
                    "Tipo": ["ICMS", "PIS", "COFINS", "Energia/Outros"],
                    "Valor": [
                        df_faturas_filtradas["icms"].sum(),
                        df_faturas_filtradas["pis"].sum(),
                        df_faturas_filtradas["cofins"].sum(),
                        total_gasto - total_impostos
                    ]
                }
                fig_pie = px.pie(impostos_data, values="Valor", names="Tipo", hole=0.4)
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("Sem dados de impostos.")

        # --- Inteligência Preditiva (Novo) ---
        if not df_faturas_filtradas.empty:
            st.markdown("---")
            st.subheader("🔮 Inteligência Preditiva (Projeção de Consumo)")
            
            # Prepara dados para o serviço
            historico = []
            for _, row in df_faturas_filtradas.iterrows():
                # Cria data dia 1 do mês
                dt = date(row["ano"], row["mes"], 1)
                historico.append({"data": dt, "consumo": row["consumo_kwh"]})
            
            from src.services.prediction_service import PredictionService
            predictor = PredictionService()
            resultado_pred = predictor.prever_consumo(historico, meses_a_prever=6)
            
            if "erro" not in resultado_pred:
                col_pred1, col_pred2 = st.columns([1, 2])
                
                with col_pred1:
                    st.markdown(f"**Tendência:** {resultado_pred['tendencia']}")
                    st.metric("Variação Média Mensal", f"{resultado_pred['coef_angular']:.2f} kWh/mês")
                    st.caption(f"Margem de Erro (RMSE): +/- {resultado_pred['rmse']:.2f} kWh")
                
                with col_pred2:
                    # Gráfico com histórico + previsão
                    df_hist = pd.DataFrame(historico)
                    df_hist["Tipo"] = "Histórico"
                    
                    df_pred = pd.DataFrame(resultado_pred["previsoes"])
                    df_pred = df_pred.rename(columns={"consumo_previsto": "consumo"})
                    df_pred["Tipo"] = "Previsão"
                    
                    # Concatena
                    df_total = pd.concat([df_hist[["data", "consumo", "Tipo"]], df_pred[["data", "consumo", "Tipo"]]])
                    
                    fig_pred = px.line(df_total, x="data", y="consumo", color="Tipo", markers=True, 
                                     title="Projeção de Consumo (Próximos 6 Meses)")
                    
                    # Adiciona área de confiança (simplificado visualmente)
                    st.plotly_chart(fig_pred, use_container_width=True)
            else:
                st.warning(f"Não foi possível gerar previsão: {resultado_pred['erro']}")

        # --- Variáveis para o Relatório ---
        opt_resultado = {}
        solar_resultado = {}
        
        # --- Otimização de Contrato (Apenas se Unidade Selecionada) ---
        if unidade_selecionada != "Todas" and not df_faturas_filtradas.empty:
            st.markdown("---")
            st.subheader("💡 Otimização de Contrato (Grupo A)")
            
            # Busca faturas ORM originais para passar ao serviço
            # (Poderíamos otimizar isso, mas para protótipo ok)
            faturas_orm = db.query(FaturaEnergia).join(FaturaEnergia.instalacao).filter(
                FaturaEnergia.instalacao.has(unidade_id=id_unidade)
            ).all()
            
            if faturas_orm:
                from src.services.optimization_service import OptimizationService
                optimizer = OptimizationService()
                resultado = optimizer.otimizar_contrato(faturas_orm)
                opt_resultado = resultado # Guarda para relatório
                
                if "erro" not in resultado:
                    col_opt1, col_opt2, col_opt3 = st.columns(3)
                    
                    # Sugestão
                    sugestao = resultado["sugestao_modalidade"]
                    cor_sugestao = "green" if sugestao == "VERDE" else "blue"
                    col_opt1.markdown(f"#### Sugestão: :{cor_sugestao}[{sugestao}]")
                    col_opt1.write(f"Demanda Ideal: **{resultado['sugestao_demanda_contratada']:.2f} kW**")
                    
                    # Economia
                    col_opt2.metric("Economia Estimada (Ano)", f"R$ {resultado['economia_estimada_anual']:,.2f}")
                    
                    # Comparativo
                    col_opt3.write("**Comparativo Anual:**")
                    col_opt3.write(f"Verde: R$ {resultado['custo_estimado_anual_verde']:,.2f}")
                    col_opt3.write(f"Azul: R$ {resultado['custo_estimado_anual_azul']:,.2f}")
                    
                    if resultado['demanda_maxima_medida'] == 0:
                        st.warning("⚠️ Atenção: Não foi detectada demanda medida nas faturas. A simulação pode estar imprecisa (assumiu Grupo B ou dados faltantes).")
                else:
                    st.error(resultado["erro"])

        # --- Simulação Solar (Individual ou Remota) ---
        if not df_faturas_filtradas.empty:
            st.markdown("---")
            st.subheader("☀️ Simulação de Energia Solar (Geração Distribuída)")
            
            from src.services.solar_service import SolarService
            solar_service = SolarService()
            
            # Tarifa média real (Total Gasto / Total Consumo)
            total_gasto_periodo = df_faturas_filtradas["valor_total"].sum()
            total_consumo_periodo = df_faturas_filtradas["consumo_kwh"].sum()
            tarifa_media = total_gasto_periodo / total_consumo_periodo if total_consumo_periodo > 0 else 0.85
            
            simulacao = {}
            
            if unidade_selecionada != "Todas":
                # Simulação Individual
                consumo_medio = df_faturas_filtradas["consumo_kwh"].mean()
                simulacao = solar_service.simular_viabilidade(consumo_medio, tarifa_media)
                st.caption(f"Simulação Individual para: {unidade_selecionada}")
            else:
                # Simulação Autoconsumo Remoto (Todas as unidades)
                # Agrupa consumo médio por unidade
                df_agrupado = df_faturas_filtradas.groupby("unidade_id")["consumo_kwh"].mean().reset_index()
                
                # Join com nomes
                df_agrupado = df_agrupado.merge(df_unidades, left_on="unidade_id", right_on="id")
                
                lista_unidades_sim = []
                for _, row in df_agrupado.iterrows():
                    lista_unidades_sim.append({
                        "nome": row["nome"],
                        "consumo_medio": row["consumo_kwh"]
                    })
                
                simulacao = solar_service.simular_autoconsumo_remoto(lista_unidades_sim, tarifa_media)
                st.caption("Simulação de Autoconsumo Remoto (Consórcio entre as unidades)")
            
            solar_resultado = simulacao # Guarda para relatório
            
            if "erro" not in simulacao:
                col_sol1, col_sol2, col_sol3, col_sol4 = st.columns(4)
                
                col_sol1.metric("Potência Sugerida", f"{simulacao['potencia_sistema_kwp']} kWp")
                col_sol1.caption(f"Área aprox: {simulacao['area_necessaria_m2']} m²")
                
                col_sol2.metric("Geração Mensal Est.", f"{simulacao['geracao_mensal_media_kwh']} kWh")
                
                col_sol3.metric("Investimento Est.", f"R$ {simulacao['custo_estimado_instalacao']:,.2f}")
                
                payback = simulacao['payback_anos']
                col_sol4.metric("Payback Simples", f"{payback} Anos", f"Economia: R$ {simulacao['economia_anual_estimada']:,.2f}/ano")
                
                st.info(f"🌱 Impacto Ambiental: Este sistema evitaria a emissão de **{simulacao['co2_evitado_ton_ano']} toneladas de CO₂** por ano.")
                
                if "rateio_creditos" in simulacao:
                    with st.expander("Ver Rateio de Créditos (Autoconsumo Remoto)"):
                        st.dataframe(pd.DataFrame(simulacao["rateio_creditos"]))
            else:
                st.warning("Não foi possível realizar a simulação solar (dados de consumo insuficientes).")

        # --- Detalhamento de Faturas (Auditoria) ---
        st.markdown("---")
        st.subheader("📋 Detalhamento e Auditoria de Faturas")
        
        if not df_faturas_filtradas.empty:
            # Join com nome da unidade
            df_display = df_faturas_filtradas.merge(df_unidades, left_on="unidade_id", right_on="id")
            
            for index, row in df_display.iterrows():
                status_icon = "✅" if row["status_auditoria"] == "OK" else "⚠️"
                expander_title = f"{status_icon} {row['nome']} - {row['mes']}/{row['ano']} - R$ {row['valor_total']:.2f}"
                
                with st.expander(expander_title):
                    col_det1, col_det2 = st.columns([2, 1])
                    
                    with col_det1:
                        st.markdown("**Relatório de Auditoria:**")
                        if row["relatorio_auditoria"]:
                            st.info(row["relatorio_auditoria"])
                        else:
                            st.warning("Relatório de auditoria não disponível (Processado via Regex/Legacy).")
                            
                        st.markdown("**Itens da Fatura:**")
                        if row["itens"]:
                            df_itens = pd.DataFrame(row["itens"])
                            st.dataframe(df_itens, hide_index=True)
                        else:
                            st.text("Nenhum item detalhado.")

                    with col_det2:
                        st.markdown("**Resumo Financeiro:**")
                        st.write(f"**Valor Total:** R$ {row['valor_total']:.2f}")
                        st.write(f"**ICMS:** R$ {row['icms']:.2f}")
                        st.write(f"**PIS:** R$ {row['pis']:.2f}")
                        st.write(f"**COFINS:** R$ {row['cofins']:.2f}")
                        st.write(f"**Vencimento:** {row['data_vencimento']}")

        else:
            st.info("Sem faturas para exibir.")
            
        # --- Botão de Geração de Relatório (Sidebar) ---
        if unidade_selecionada != "Todas":
            st.sidebar.markdown("---")
            st.sidebar.subheader("📄 Exportar Relatório")
            if st.sidebar.button("Gerar Plano de Ação (PDF)"):
                try:
                    from src.services.report_service import ReportService
                    
                    # Coleta dados para o relatório
                    unidade_info = {
                        "nome": unidade_selecionada,
                        "endereco": "Endereço Cadastrado no Sistema" # Poderia buscar do DB
                    }
                    
                    # Coleta alertas
                    alertas = []
                    for _, row in df_faturas_filtradas.iterrows():
                        if row["status_auditoria"] != "OK":
                             msg = f"{row['mes']}/{row['ano']}: {row['relatorio_auditoria']}"
                             alertas.append(msg)
                    
                    # Prepara Otimização (Simplificado para o PDF)
                    opt_data = {}
                    if opt_resultado and "erro" not in opt_resultado:
                        opt_data = {
                            "modalidade_atual": "AZUL" if opt_resultado.get("custo_estimado_anual_azul") < opt_resultado.get("custo_estimado_anual_verde") else "VERDE (Estimado)", # Simplificação
                            "modalidade_ideal": opt_resultado.get("sugestao_modalidade"),
                            "economia_anual": opt_resultado.get("economia_estimada_anual")
                        }
                    
                    # Gera PDF
                    report_service = ReportService()
                    filename = f"plano_acao_{unidade_selecionada.replace(' ', '_').lower()}.pdf"
                    output_path = os.path.join("docs", "relatorios", filename)
                    os.makedirs(os.path.dirname(output_path), exist_ok=True)
                    
                    report_service.gerar_plano_acao(unidade_info, alertas, opt_data, solar_resultado, output_path)
                    
                    # Botão de Download
                    with open(output_path, "rb") as f:
                        st.sidebar.download_button(
                            label="⬇️ Baixar PDF",
                            data=f,
                            file_name=filename,
                            mime="application/pdf"
                        )
                    st.sidebar.success("Relatório gerado com sucesso!")
                    
                except Exception as e:
                    st.sidebar.error(f"Erro ao gerar relatório: {e}")

    finally:
        db.close()

if __name__ == "__main__":
    render_dashboard()
