from dataclasses import dataclass
from src.dto.unidade import Unidade
from src.dto.medidor import Medidor
from src.dto.concessionaria import Concessionaria
from src.dto.tipo_grupo import TipoGrupo

@dataclass(frozen=True)
class Instalacao:
    id: int
    unidade: Unidade
    medidor: Medidor
    concessionaria: Concessionaria
    tipo_grupo: TipoGrupo
    

    
    