from src.database.connection import SessionLocal
from src.models.entities import FaturaEnergia

db = SessionLocal()
fatura = db.query(FaturaEnergia).filter(FaturaEnergia.relatorio_auditoria != None).first()

if fatura:
    print(f"--- Relatório de Auditoria (Fatura ID {fatura.id}) ---")
    print(f"Status Auditoria: {fatura.status_auditoria}")
    print(f"Relatório:\n{fatura.relatorio_auditoria}")
else:
    print("Nenhuma fatura com relatório de auditoria encontrada.")

db.close()
