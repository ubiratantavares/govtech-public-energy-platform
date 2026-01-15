
from dataclasses import dataclass
from src.dto.posto_horario import PostoHorario
from src.dto.tarifa_demanda_base import TarifaDemandaBase
from src.dto.tarifa_consumo_base import TarifaConsumoBase

# Tarifa Grupo A - demanda e posto horário
@dataclass(frozen=True)
class TarifaGrupoA:
    id: int
    posto: TipoPostoHorario                     
    tarifa_kw: TarifaDemandaBase 
    tarifa_kwh: TarifaConsumoBase

