from dataclasses import dataclass
from .config import Mode

@dataclass(frozen=True)
class MechanicalState:
    depth: float
    rop: float
    torque: float


def advance(s, c, f, cfg):
    drilling = c.mode == Mode.DRILLING and c.rotary_rpm > 0 and c.wob > 0
    rop = 12*(c.rotary_rpm/120)*(c.wob/80)/f.formation if drilling else 0.
    torque = 8*(c.wob/80)*f.formation if drilling else 0.
    return MechanicalState(s.depth+cfg.dt*rop/3600,rop,torque)
