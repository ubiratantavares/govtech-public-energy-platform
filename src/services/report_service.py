from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime
import os

class ReportService:
    """
    Serviço para geração de relatórios PDF oficiais (Plano de Ação).
    Consolida alertas de auditoria e sugestões de otimização.
    """

    def gerar_plano_acao(self, unidade_info: dict, audit_results: list, optimization_results: dict, solar_sim: dict, output_path: str):
        """
        Gera um PDF com o Plano de Ação para Gestão Energética.
        """
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        # Estilos Personalizados
        title_style = styles['Title']
        heading_style = styles['Heading2']
        normal_style = styles['BodyText']
        alert_style = ParagraphStyle('Alert', parent=styles['BodyText'], textColor=colors.red)
        success_style = ParagraphStyle('Success', parent=styles['BodyText'], textColor=colors.green)

        # 1. Cabeçalho
        story.append(Paragraph("Plano de Ação: Energia Pública Inteligente", title_style))
        story.append(Spacer(1, 0.2 * inch))
        
        data_atual = datetime.now().strftime("%d/%m/%Y")
        story.append(Paragraph(f"<b>Data de Emissão:</b> {data_atual}", normal_style))
        story.append(Paragraph(f"<b>Unidade Consumidora:</b> {unidade_info.get('nome', 'N/A')}", normal_style))
        story.append(Paragraph(f"<b>Endereço:</b> {unidade_info.get('endereco', 'N/A')}", normal_style))
        story.append(Spacer(1, 0.3 * inch))

        # 2. Resumo Executivo
        story.append(Paragraph("1. Resumo Executivo", heading_style))
        resumo = "Este documento apresenta um diagnóstico da gestão energética da unidade, identificando anomalias de faturamento (auditoria), oportunidades de adequação contratual e potencial para geração própria de energia."
        story.append(Paragraph(resumo, normal_style))
        story.append(Spacer(1, 0.2 * inch))

        # 3. Auditoria e Conformidade (Alertas)
        story.append(Paragraph("2. Auditoria de Faturas e Conformidade (REN 1.000)", heading_style))
        if audit_results:
            story.append(Paragraph("Foram identificados os seguintes pontos de atenção nas últimas faturas:", normal_style))
            story.append(Spacer(1, 0.1 * inch))
            for alert in audit_results:
                # Se for alerta, texto vermelho
                if "ALERTA" in alert or "ERRO" in alert or "violated" in alert:
                    story.append(Paragraph(f"• {alert}", alert_style))
                else:
                    story.append(Paragraph(f"• {alert}", normal_style))
        else:
            story.append(Paragraph("Nenhuma anomalia crítica detectada no período analisado.", success_style))
        story.append(Spacer(1, 0.2 * inch))

        # 4. Otimização Contratual
        story.append(Paragraph("3. Otimização Contratual", heading_style))
        if optimization_results:
            opt_text = f"Modalidade Atual: <b>{optimization_results.get('modalidade_atual', 'N/A')}</b><br/>"
            opt_text += f"Modalidade Sugerida: <b>{optimization_results.get('modalidade_ideal', 'N/A')}</b><br/>"
            opt_text += f"Economia Estimada: <b>R$ {optimization_results.get('economia_anual', 0.0):,.2f}/ano</b>"
            story.append(Paragraph(opt_text, normal_style))
            
            if optimization_results.get('economia_anual', 0) > 0:
                 story.append(Paragraph("Recomendação: Solicitar alteração contratual junto à concessionária.", success_style))
            else:
                 story.append(Paragraph("O contrato atual já está otimizado.", normal_style))
        else:
            story.append(Paragraph("Dados insuficientes para análise de otimização.", normal_style))
        story.append(Spacer(1, 0.2 * inch))

        # 5. Viabilidade Solar (Geração Distribuída)
        story.append(Paragraph("4. Viabilidade de Energia Solar (GD)", heading_style))
        if solar_sim and "erro" not in solar_sim:
            solar_data = [
                ["Parâmetro", "Valor Estimado"],
                ["Potência do Sistema", f"{solar_sim.get('potencia_sistema_kwp', 0)} kWp"],
                ["Geração Mensal Média", f"{solar_sim.get('geracao_mensal_media_kwh', 0)} kWh"],
                ["Investimento Estimado", f"R$ {solar_sim.get('custo_estimado_instalacao', 0):,.2f}"],
                ["Economia Anual", f"R$ {solar_sim.get('economia_anual_estimada', 0):,.2f}"],
                ["Payback Simples", f"{solar_sim.get('payback_anos', 0)} Anos"],
                ["CO2 Evitado", f"{solar_sim.get('co2_evitado_ton_ano', 0)} ton/ano"]
            ]
            
            t = Table(solar_data, colWidths=[2.5*inch, 2.5*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            story.append(t)
            
            if "rateio_creditos" in solar_sim:
                story.append(Spacer(1, 0.1 * inch))
                story.append(Paragraph("<b>Modelo: Autoconsumo Remoto (Consórcio)</b>", normal_style))
        else:
            story.append(Paragraph("Simulação solar não realizada ou inviável.", normal_style))
            
        story.append(Spacer(1, 0.3 * inch))
        
        # 6. Rodapé
        story.append(Paragraph("Gerado automaticamente pelo sistema Energia Pública Inteligente.", styles['Italic']))

        doc.build(story)
        return output_path
