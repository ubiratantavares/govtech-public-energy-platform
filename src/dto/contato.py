from dataclasses import dataclass

@dataclass(frozen=True)
class Contato:
    id: int
    telefone: str
    email: str