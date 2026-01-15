from dataclasses import dataclass

@dataclass(frozen=True)
class Imposto:
    pis: float                     
    cofins: float                  
    icms: float                    

