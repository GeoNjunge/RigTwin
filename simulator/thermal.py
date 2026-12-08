from dataclasses import dataclass
from .config import Config, Commands, Faults

@dataclass(frozen=True)
class ThermalState:
    motor: float
    mud: float


def advance(s: ThermalState, c: Commands, f: Faults, cfg: Config):
    motor = s.motor + cfg.dt*(cfg.heat*c.load-cfg.cooling*f.cooling*(s.motor-c.ambient))/cfg.thermal_capacity
    mud = s.mud + cfg.dt*(c.ambient+8*c.load-s.mud)/900
    return ThermalState(motor,mud)
