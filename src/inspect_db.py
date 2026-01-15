from src.database.connection import SessionLocal
from src.models.entities import FaturaEnergia, ItemFatura

db = SessionLocal()
faturas = db.query(FaturaEnergia).all()

print(f"Total de faturas: {len(faturas)}")
for f in faturas:
    print(f"Fatura ID {f.id} - Total: {f.valor_total_fatura}")
    for item in f.itens:
        print(f"  - {item.descricao}: {item.quantidade} (Tipo: {item.tipo})")

db.close()
