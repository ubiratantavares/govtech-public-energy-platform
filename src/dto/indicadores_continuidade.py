from dataclasses import dataclass
from typing import Optional

@dataclass
class IndicadorContinuidade:
    nome: str  # DIC, FIC, DMIC, DICRI
    limite_mensal: float
    apurado_mensal: float
    limite_trimestral: Optional[float] = None
    apurado_trimestral: Optional[float] = None
    limite_anual: Optional[float] = None
    apurado_anual: Optional[float] = None
    meta: Optional[float] = None

@dataclass
class ConjuntoIndicadores:
    dic: Optional[IndicadorContinuidade] = None
    fic: Optional[IndicadorContinuidade] = None
    dmic: Optional[IndicadorContinuidade] = None
    dicri: Optional[IndicadorContinuidade] = None
