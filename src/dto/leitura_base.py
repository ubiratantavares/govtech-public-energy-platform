from dataclasses import dataclass


# Classe genérica para qualquer tipo de leitura
@dataclass
class LeituraBase:
    leitura_anterior: int
    leitura_atual: int
    constante: float
    valor: float

    @property
    def valor_calculado(self) -> float:
        return (self.leitura_atual - self.leitura_anterior) * self.constante