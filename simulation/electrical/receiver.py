"""Ideal 4–20 mA receiver with first-order filtering and ADC."""
import math

def current_ma(pressure):
    if not 0 <= pressure <= 250: raise ValueError('pressure outside transmitter range')
    return 4 + 16*pressure/250

def decode(current, voltage=None):
    if not math.isfinite(current) or not 3.6 < current < 21:
        return None
    voltage = current*.25 if voltage is None else voltage
    if not math.isfinite(voltage) or not 0 <= voltage <= 5: return None
    code = round(voltage/5*4095)
    return (code*5/4095-1)*250/4

def filter_step(previous, target, dt, tau=.025):
    if dt < 0 or tau <= 0: raise ValueError('invalid time')
    return target+(previous-target)*math.exp(-dt/tau)
