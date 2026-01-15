from dataclasses import dataclass

@dataclass(frozen=True)
class Medidor:
    id: int
    identificador: str
    constante_kwh: float
    constante_kw: float
    constante_kvarh: float
    
