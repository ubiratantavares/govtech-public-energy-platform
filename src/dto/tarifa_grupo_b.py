from dataclasses import dataclass
from src.dto.tarifa_consumo_base import TarifaConsumoBase

# Tarifa Grupo B- apenas kWh
@dataclass(frozen=True)
class TarifaGrupoB:
    id: int
    tarifa_kwh: TarifaConsumoBase
    


