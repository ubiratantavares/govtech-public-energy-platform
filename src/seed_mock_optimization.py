from datetime import date
from src.database.connection import SessionLocal
from src.models.entities import FaturaEnergia, ItemFatura, InstalacaoEntity, UnidadeConsumidora, EnderecoEntity, TipoItemFaturaEnum, TipoGrupoEnum

db = SessionLocal()

# 1. Cria Unidade/Instalação Mock Grupo A
endereco = EnderecoEntity(logradouro="Rua Teste", numero="100", cidade="São Gonçalo", estado="RJ")
unidade = UnidadeConsumidora(nome="Hospital Municipal Mock", endereco=endereco)
instalacao = InstalacaoEntity(
    codigo_instalacao="INST-MOCK-A4", 
    concessionaria_nome="Enel RJ", 
    tipo_grupo=TipoGrupoEnum.A,
    unidade=unidade
)

db.add(unidade)
db.add(instalacao)
db.commit()

# 2. Cria 3 Faturas com perfil de consumo variado
# Mês 1: Demanda 100, Ponta 500, Fora Ponta 2000
f1 = FaturaEnergia(
    instalacao_id=instalacao.id,
    mes_referencia=1,
    ano_referencia=2024,
    valor_total_fatura=5000.0,
    data_vencimento=date(2024, 2, 10)
)
db.add(f1)
db.commit()

itens_f1 = [
    ItemFatura(fatura_id=f1.id, tipo=TipoItemFaturaEnum.DEMANDA_ATIVA, descricao="Demanda Medida", quantidade=100.0, tarifa_unitaria=20.0, valor_item=2000.0),
    ItemFatura(fatura_id=f1.id, tipo=TipoItemFaturaEnum.CONSUMO_P, descricao="Consumo Ponta", quantidade=500.0, tarifa_unitaria=1.5, valor_item=750.0),
    ItemFatura(fatura_id=f1.id, tipo=TipoItemFaturaEnum.CONSUMO_FP, descricao="Consumo Fora Ponta", quantidade=2000.0, tarifa_unitaria=0.5, valor_item=1000.0)
]
db.add_all(itens_f1)

# Mês 2: Demanda 110 (Pico), Ponta 550, Fora Ponta 2100
f2 = FaturaEnergia(
    instalacao_id=instalacao.id,
    mes_referencia=2,
    ano_referencia=2024,
    valor_total_fatura=5500.0,
    data_vencimento=date(2024, 3, 10)
)
db.add(f2)
db.commit()

itens_f2 = [
    ItemFatura(fatura_id=f2.id, tipo=TipoItemFaturaEnum.DEMANDA_ATIVA, descricao="Demanda Medida", quantidade=110.0, tarifa_unitaria=20.0, valor_item=2200.0),
    ItemFatura(fatura_id=f2.id, tipo=TipoItemFaturaEnum.CONSUMO_P, descricao="Consumo Ponta", quantidade=550.0, tarifa_unitaria=1.5, valor_item=825.0),
    ItemFatura(fatura_id=f2.id, tipo=TipoItemFaturaEnum.CONSUMO_FP, descricao="Consumo Fora Ponta", quantidade=2100.0, tarifa_unitaria=0.5, valor_item=1050.0)
]
db.add_all(itens_f2)

db.commit()
print("Dados Mock Grupo A inseridos com sucesso.")
db.close()
