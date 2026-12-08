"""Measurement transfer function; no access to equipment fault labels."""
from dataclasses import dataclass
import math
import random
from .catalog import Tag

@dataclass(frozen=True)
class SensorFault:
    bias: float = 0.
    frozen: bool = False
    invalid: bool = False
    spike: float = 0.

class Sensor:
    def __init__(self, tag: Tag, rng: random.Random):
        self.tag, self.rng = tag, rng
        self.last = None

    def measure(self, value, ambient, fault=SensorFault()):
        if fault.invalid or not math.isfinite(value) or not math.isfinite(ambient):
            return None
        if fault.frozen and self.last is not None:
            return self.last
        reading = (value + self.rng.gauss(0, self.tag.sigma)
                   + self.tag.thermal_coefficient*(ambient-25)
                   + fault.bias + fault.spike)
        if not math.isfinite(reading):
            return None
        self.last = reading
        return reading
