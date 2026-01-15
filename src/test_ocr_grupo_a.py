from src.services.ocr_service import OCRService
import json

def testar_extracao_grupo_a():
    ocr = OCRService()
    arquivo = "docs/faturas_teste/fatura_grupo_a_enel.pdf"
    
    print(f"Processando {arquivo}...")
    try:
        fatura = ocr.processar_pdf(arquivo)
        
        print("\n--- Dados Extraídos ---")
        print(f"Unidade: {fatura.instalacao.unidade.nome}")
        print(f"Endereço: {fatura.instalacao.unidade.endereco.logradouro}")
        print(f"Medidor: {fatura.instalacao.medidor.identificador}")
        print(f"Total: R$ {fatura.valor_total_faturado}")
        
        print("\n--- Itens da Fatura ---")
        for item in fatura.itens:
            print(f"- {item.descricao}: {item.quantidade} (Tipo: {item.tipo})")
            
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    testar_extracao_grupo_a()
