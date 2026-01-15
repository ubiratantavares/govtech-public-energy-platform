from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os

def gerar_pdf_mock_grupo_a(filename):
    c = canvas.Canvas(filename, pagesize=A4)
    
    # Cabeçalho Enel
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "Enel Distribuição Rio")
    c.setFont("Helvetica", 10)
    c.drawString(50, 785, "CNPJ: 33.050.071/0001-58")
    
    # Dados do Cliente (Hospital Municipal)
    c.drawString(50, 750, "HOSPITAL MUNICIPAL DE SAO GONCALO")
    c.drawString(50, 735, "RUA DR NILO PECANHA 100")
    c.drawString(50, 720, "CENTRO - SAO GONCALO - RJ - 24440-420")
    c.drawString(50, 705, "No. Medidor: A12345678")
    c.drawString(300, 750, "Mês/Ano: 05/2024")
    c.drawString(300, 735, "Vencimento: 10/06/2024")
    
    # Dados de Leitura (Grupo A)
    c.drawString(50, 650, "Descrição do Faturamento")
    c.line(50, 645, 500, 645)
    
    y = 630
    # Demanda
    c.drawString(50, y, "Demanda Medida Ponta")
    c.drawString(300, y, "110.00 kW")
    y -= 20
    c.drawString(50, y, "Demanda Medida Fora Ponta")
    c.drawString(300, y, "110.00 kW")
    y -= 20
    
    # Consumo
    c.drawString(50, y, "Consumo Ativo Ponta")
    c.drawString(300, y, "550.00 kWh")
    y -= 20
    c.drawString(50, y, "Consumo Ativo Fora Ponta")
    c.drawString(300, y, "2100.00 kWh")
    y -= 20
    
    # Valores Monetários (Simulados)
    c.drawString(50, y, "Total Fatura")
    c.drawString(300, y, "R$ 5.500,00")
    y -= 20
    
    # Impostos
    c.drawString(50, y, "ICMS 20,00%")
    y -= 15
    c.drawString(50, y, "PIS 1,00%")
    y -= 15
    c.drawString(50, y, "COFINS 5,00%")
    
    c.save()
    print(f"PDF gerado: {filename}")

if __name__ == "__main__":
    os.makedirs("docs/faturas_teste", exist_ok=True)
    gerar_pdf_mock_grupo_a("docs/faturas_teste/fatura_grupo_a_enel.pdf")
