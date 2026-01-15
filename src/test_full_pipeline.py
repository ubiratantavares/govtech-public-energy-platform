import os
import json
from src.agents.fatura_agent import FaturaExtractionAgent
from src.agents.audit_agent import AuditAgent

def test_full_pipeline():
    pdf_path = "docs/faturas/2019.01.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Arquivo não encontrado: {pdf_path}")
        return

    print(f"--- 1. Extração (FaturaExtractionAgent) ---")
    extractor = FaturaExtractionAgent()
    if not extractor.llm:
        print("LLM não configurado para extração.")
        return

    try:
        dados_fatura = extractor.run(pdf_path)
        print("Dados Extraídos (Resumo):")
        print(f"Unidade: {dados_fatura.get('unidade_consumidora', {}).get('nome')}")
        print(f"Total: {dados_fatura.get('valores', {}).get('total')}")
    except Exception as e:
        print(f"Erro na extração: {e}")
        return

    if not dados_fatura:
        print("Nenhum dado extraído.")
        return

    print(f"\n--- 2. Auditoria (AuditAgent) ---")
    auditor = AuditAgent()
    if not auditor.llm:
        print("LLM não configurado para auditoria.")
        return

    try:
        relatorio = auditor.run(dados_fatura)
        print("\n=== Relatório de Auditoria ===")
        print(relatorio)
    except Exception as e:
        print(f"Erro na auditoria: {e}")

if __name__ == "__main__":
    test_full_pipeline()
