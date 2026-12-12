"""Illustrative compressed drilling exercise; not an actual rig procedure."""
from .config import Commands, Mode

# Half-open intervals in simulated seconds; repeat after 1800 s.
SCHEDULE = ((90,Mode.IDLE),(150,Mode.STARTUP),(240,Mode.CIRCULATION),
            (750,Mode.DRILLING),(900,Mode.CONNECTION),(990,Mode.CIRCULATION),
            (1500,Mode.DRILLING),(1650,Mode.CONNECTION),(1740,Mode.CIRCULATION),
            (1800,Mode.SHUTDOWN))

def commands_at(t):
    t=t%1800
    start=0
    for end,mode in SCHEDULE:
        if t<end: break
        start=end
    pump={Mode.IDLE:0,Mode.STARTUP:100*(t-start)/60,Mode.CIRCULATION:100,
          Mode.DRILLING:100,Mode.CONNECTION:0,Mode.SHUTDOWN:100*(end-t)/60}[mode]
    drilling=mode==Mode.DRILLING
    return Commands(ambient=41,pump_rpm=pump,rotary_rpm=120 if drilling else 0,
                    wob=80 if drilling else 0,load=pump/100,mode=mode)
