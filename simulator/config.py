from dataclasses import dataclass
from enum import IntEnum

class Mode(IntEnum):
    IDLE=0
    STARTUP=1
    DRILLING=2
    SHUTDOWN=3
    CIRCULATION=4
    CONNECTION=5

@dataclass(frozen=True)
class Config:
    dt: float = .1
    initial_depth: float = 1800.
    initial_volume: float = 40.
    tank_capacity: float = 60.
    resistance: float = .16
    beta: float = .015
    thermal_capacity: float = 120000.
    cooling: float = 200.
    heat: float = 4000.

@dataclass(frozen=True)
class Commands:
    ambient: float = 25.
    pump_rpm: float = 100.
    rotary_rpm: float = 120.
    wob: float = 80.
    load: float = 1.
    mode: Mode = Mode.DRILLING

@dataclass(frozen=True)
class Faults:
    restriction: float = 1.
    loss_lps: float = 0.
    cooling: float = 1.
    efficiency: float = 1.
    formation: float = 1.
