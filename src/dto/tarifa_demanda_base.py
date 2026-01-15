from dataclasses import dataclass
from datetime import date
from src.dto.periodo import Periodo

@dataclass(frozen=True)
class TarifaDemandaBase:
    periodo: Periodo
    valor_tusd: float
