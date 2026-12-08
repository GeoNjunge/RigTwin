import math
from dataclasses import dataclass
from .config import Config, Commands, Faults

@dataclass(frozen=True)
class HydraulicState:
    flow: float
    pressure: float
    return_flow: float
    volume: float


def pressure_target(flow, mud_temp, config, restriction=1.):
    return config.resistance * math.exp(-config.beta*(mud_temp-35)) * restriction * flow**2


def advance(s: HydraulicState, c: Commands, f: Faults, mud_temp: float, cfg: Config):
    dt = cfg.dt
    flow = s.flow + dt*(.25*c.pump_rpm*f.efficiency-s.flow)/2
    pressure = s.pressure + dt*(pressure_target(flow,mud_temp,cfg,f.restriction)-s.pressure)/2
    ret = max(0., flow-f.loss_lps)
    volume = s.volume + dt*(ret-flow)/1000
    if not 0 <= volume <= cfg.tank_capacity:
        raise RuntimeError('Synthetic inventory boundary reached; simulation stopped')
    return HydraulicState(flow,pressure,ret,volume)
