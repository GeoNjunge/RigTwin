from dataclasses import replace
from .config import Commands, Faults, Mode
from .environment import ambient_temperature

SCENARIOS=('N01','N02','N03','N04','N05','N06','N07','N08','F01','F02','F03','F04','F05','F06','F07','F08','DAY','CYCLE')

def inputs(name,t):
    if name not in SCENARIOS: raise ValueError(name)
    c=Commands(ambient=41. if name in ('N02','F08') else 25.)
    f=Faults()
    if name=='CYCLE':
        from .cycle import commands_at
        return commands_at(t), f
    if name=='DAY': c=replace(c,ambient=ambient_temperature(t/3600))
    if name=='N03': c=replace(c,ambient=25+16*min(t/3600,1))
    if name=='N05' and t<60: c=replace(c,pump_rpm=0,rotary_rpm=0,wob=0,load=0,mode=Mode.IDLE)
    if name=='N05' and 60<=t<90: c=replace(c,pump_rpm=100*(t-60)/30,rotary_rpm=0,wob=0,load=(t-60)/30,mode=Mode.STARTUP)
    if t>=60:
        if name in ('N04','F05'): c=replace(c,pump_rpm=75)
        if name=='N07': c=replace(c,load=.5)
        if name=='N08': c=replace(c,pump_rpm=0,rotary_rpm=0,wob=0,load=0,mode=Mode.SHUTDOWN if t<90 else Mode.IDLE)
        if name=='F01': f=replace(f,restriction=1.35)
        if name=='F02': f=replace(f,loss_lps=2.)
        if name in ('F03','F08'): f=replace(f,cooling=.5)
    if name=='N07' and t<60: c=replace(c,load=.25)
    return c,f
