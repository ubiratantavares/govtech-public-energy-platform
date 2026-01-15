from dataclasses import dataclass
from src.dto.referencia import Referencia
from src.dto.tipo_bandeira_tarifaria import TipoBandeiraTarifaria

@dataclass(frozen=True)
class BandeiraTarifaria:
    id: int
    referencia: Referencia
    tipo: TipoBandeiraTarifaria
    custo_adicional_por_100_kwh: float   # R$ por 100 kWh
