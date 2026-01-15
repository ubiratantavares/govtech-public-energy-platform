from dataclasses import dataclass

@dataclass(frozen=True)
class Endereco:
    id: int
    tipo_logradouro: str
    logradouro: str
    numero: str
    complemento: str
    bairro: str
    cidade: str
    estado: str
    cep: str
    latitude: float
    longitude: float