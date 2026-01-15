from dataclasses import dataclass

@dataclass(frozen=True)
class Concessionaria:
    id: int
    nome: str
    sigla: str
    
