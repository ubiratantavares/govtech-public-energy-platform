from dataclasses import dataclass
from src.dto.endereco import Endereco
from src.dto.contato import Contato

@dataclass(frozen=True)
class Unidade:
    id: int
    nome: str
    endereco: Endereco
    contato: Contato
