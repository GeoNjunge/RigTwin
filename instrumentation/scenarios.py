"""Synthetic sensor fault schedule, separate from physical fault schedule."""
from .sensor import SensorFault

def sensor_faults(name,t):
    if name=='N06' and t==60: return {'pressure_bar':SensorFault(spike=20)}
    if t>=60:
        if name=='F04': return {'pressure_bar':SensorFault(bias=20)}
        if name=='F05': return {'pressure_bar':SensorFault(frozen=True)}
        if name=='F07': return {'ambient_c':SensorFault(invalid=True)}
    return {}
