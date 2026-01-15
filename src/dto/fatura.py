from dataclasses import dataclass, field
from typing import Optional, List
from datetime import date
from src.dto.instalacao import Instalacao
from src.dto.referencia import Referencia
from src.dto.bandeira_tarifaria import BandeiraTarifaria
from src.dto.imposto import Imposto
from src.dto.item_fatura import ItemFatura
from src.dto.indicadores_continuidade import ConjuntoIndicadores

@dataclass
class Fatura:
    instalacao: Instalacao
    referencia: Referencia
    numero_nf: str
    vencimento: date
    bandeira: BandeiraTarifaria
    imposto: Imposto
    relatorio_auditoria: Optional[str] = None
    indicadores: Optional[ConjuntoIndicadores] = None
    itens: List[ItemFatura] = field(default_factory=list)

    @property
    def valor_total_faturado(self) -> float:
        total = 0.0
        for it in self.itens:
            if it.valor_total_faturado:
                total += it.valor_total_faturado
        return total

