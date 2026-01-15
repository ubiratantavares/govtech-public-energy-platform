from src.database.connection import SessionLocal
from src.models.entities import FaturaEnergia, UnidadeConsumidora
from src.services.optimization_service import OptimizationService
import logging

# Configura logging
logging.basicConfig(level=logging.INFO)

def testar_otimizacao():
    db = SessionLocal()
    optimizer = OptimizationService()
    
    # Busca uma unidade com faturas
    # Tenta pegar a unidade do seed "Hospital Municipal Mock"
    unidade = db.query(UnidadeConsumidora).filter(UnidadeConsumidora.nome == "Hospital Municipal Mock").first()
    
    if not unidade:
        # Fallback
        unidade = db.query(UnidadeConsumidora).first()
    
    if not unidade:
        print("Nenhuma unidade encontrada.")
        return

    print(f"--- Analisando Unidade: {unidade.nome} (ID: {unidade.id}) ---")
    
    # Busca faturas dessa unidade
    # Precisamos fazer join pois FaturaEnergia liga com Instalacao, não direto com Unidade
    faturas = db.query(FaturaEnergia).join(FaturaEnergia.instalacao).filter(
        FaturaEnergia.instalacao.has(unidade_id=unidade.id)
    ).all()
    
    print(f"Total de faturas encontradas: {len(faturas)}")
    
    if not faturas:
        print("Sem faturas para analisar.")
        return

    # Executa Otimização
    resultado = optimizer.otimizar_contrato(faturas)
    
    print("\n--- Resultado da Otimização ---")
    print(f"Período Analisado: {resultado['analise_periodo_meses']} meses")
    print(f"Demanda Máxima Medida: {resultado['demanda_maxima_medida']:.2f} kW")
    print(f"Sugestão de Demanda Contratada: {resultado['sugestao_demanda_contratada']:.2f} kW")
    print(f"Sugestão de Modalidade: {resultado['sugestao_modalidade']}")
    print(f"Custo Anual Estimado (Verde): R$ {resultado['custo_estimado_anual_verde']:,.2f}")
    print(f"Custo Anual Estimado (Azul): R$ {resultado['custo_estimado_anual_azul']:,.2f}")
    print(f"Economia Estimada: R$ {resultado['economia_estimada_anual']:,.2f}")
    
    db.close()

if __name__ == "__main__":
    testar_otimizacao()
