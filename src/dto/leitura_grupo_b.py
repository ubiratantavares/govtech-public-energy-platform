from dataclasses import dataclass
from typing import Optional
from src.dto.medidor import Medidor
from src.dto.periodo import Periodo
from src.dto.leitura_base import LeituraBase

@dataclass
class LeituraGrupoB:
    medidor: Medidor
    periodo: Periodo
    leitura_kwh: LeituraBase