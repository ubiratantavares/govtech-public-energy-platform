from dataclasses import dataclass
from src.dto.tipo_item_fatura import TipoItemFatura

@dataclass
class ItemFatura:
    tipo: TipoItemFatura
    descricao: str
    quantidade: float
    tarifa: float
    valor_total_faturado: float    

    @property
    def valor_total_calculado(self) -> float:
        return self.quantidade * self.tarifa
