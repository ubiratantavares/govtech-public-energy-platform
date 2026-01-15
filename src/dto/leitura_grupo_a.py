from dataclasses import dataclass
from src.dto.medidor import Medidor
from src.dto.periodo import Periodo
from src.dto.leitura_base import LeituraBase

@dataclass
class LeituraGrupoA:
    medidor: Medidor
    periodo: Periodo
    leitura_kwh: LeituraBase
    leitura_kw: LeituraBase
    leitura_kvarh: LeituraBase
    ufer: float
    dmcr: float