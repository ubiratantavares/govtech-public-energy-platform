import os
import json
from src.agents.fatura_agent import FaturaExtractionAgent

def test_extraction():
    # Escolhendo um arquivo de exemplo
    pdf_path = "docs/faturas/2019.01.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Arquivo não encontrado: {pdf_path}")
        return

    print(f"--- Iniciando Teste de Extração com Agente ---")
    print(f"Arquivo: {pdf_path}")
    
    agent = FaturaExtractionAgent()
    
    if agent.llm:
        print(f"Modelo Ativo: {type(agent.llm).__name__}")
    else:
        print("Nenhum LLM configurado. O teste falhará.")
        return

    try:
        resultado = agent.run(pdf_path)
        print("\n--- Resultado da Extração (JSON) ---")
        print(json.dumps(resultado, indent=4, ensure_ascii=False))
    except Exception as e:
        print(f"\nErro durante execução: {e}")

if __name__ == "__main__":
    test_extraction()
