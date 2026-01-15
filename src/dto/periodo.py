from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class Periodo:
    id: int
    data_inicio: date
    data_fim: date
    
    @property
    def duracao(self) -> int:
        return (self.data_fim - self.data_inicio).days


