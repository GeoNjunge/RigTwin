"""Canonical register order; bit index equals float index."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Tag:
    key: str
    name: str
    unit: str
    sigma: float
    thermal_coefficient: float = 0.0

TAGS = (
    Tag('pressure_bar','PT-101','bar',.5,.02),
    Tag('flow_in_lps','FT-101','L/s',.15),
    Tag('flow_out_lps','FT-102','L/s',.15),
    Tag('tank_volume_m3','LT-101','m3',.03),
    Tag('rpm','ST-101','rpm',.5),
    Tag('torque_knm','TQ-101','kNm',.05),
    Tag('wob_kn','WT-101','kN',.2),
    Tag('rop_mph','ROP-101','m/h',.1),
    Tag('depth_m','MD-101','m',.01),
    Tag('pump_rpm','ST-102','rpm',.5),
    Tag('ambient_c','TT-001','C',.2),
    Tag('motor_c','TT-102','C',.3,.01),
    Tag('mud_c','TT-103','C',.2),
    Tag('load_pct','LD-101','%',.5),
)
