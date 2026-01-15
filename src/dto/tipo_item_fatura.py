from enum import Enum

class TipoItemFatura(Enum):
    CONSUMO_BT = ("CONSUMO_BT", "Valor consumo do mês - BT")
    CONSUMO_FP = ("CONSUMO_FP", "Consumo Fora Ponta")
    CONSUMO_P = ("CONSUMO_P", "Consumo Ponta")
    DEMANDA_ATIVA = ("DEMANDA_ATIVA", "Demanda ativa contratada/faturada")
    DEMANDA_ULTRAPASSAGEM = ("DEMANDA_ULTRAPASSAGEM", "Ultrapassagem de Demanda")
    REAT_EXC_FP = ("REAT_EXC_FP", "Consumo reativo excedente fora ponta")
    ENERGIA_REATIVA = ("ENERGIA_REATIVA", "Energia Reativa")
    ADICIONAL_BANDEIRA = ("ADICIONAL_BANDEIRA", "Adicional de Bandeira Tarifária")
    CIP = ("CIP", "Contribuição de Iluminação Pública")
    JUROS = ("JUROS", "Juros aplicados")
    ATUAL_MONET = ("ATUAL_MONET", "Atualização monetária do mês")
    OUTROS = ("OUTROS", "Outros itens")

    def __init__(self, codigo: str, descricao_padrao: str):
        self.codigo = codigo
        self.descricao_padrao = descricao_padrao
