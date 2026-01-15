from dataclasses import dataclass
from datetime import date
from src.dto.periodo import Periodo

@dataclass(frozen=True)
class TarifaConsumoBase:
    periodo: Periodo
    valor_tusd: float                # R$/kWh (TUSD energia)
    valor_te: float                  # R$/kWh (TE energia)

    @property
    def tusd_te(self) -> float:
        return self.valor_tusd + self.valor_te
