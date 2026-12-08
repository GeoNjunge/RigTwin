"""Physical ground truth only. No sensor noise, network or database dependencies."""
import math
from .config import Config, Commands, Faults
from . import hydraulics, thermal, mechanics

class RigSimulator:
    def __init__(self, commands=Commands(), config=Config()):
        self.config=config
        if not 0 < config.dt <= .1: raise ValueError('dt must be in (0, 0.1]')
        self.ticks=0
        self.commands=commands
        self._validate(commands, Faults())
        q=.25*commands.pump_rpm
        self.hydraulic=hydraulics.HydraulicState(q,hydraulics.pressure_target(q,35,config),q,config.initial_volume)
        self.thermal=thermal.ThermalState(commands.ambient+config.heat*commands.load/config.cooling,35.)
        self.mechanical=mechanics.MechanicalState(config.initial_depth,0.,0.)
        initial=mechanics.advance(self.mechanical,commands,Faults(),config)
        self.mechanical=mechanics.MechanicalState(config.initial_depth,initial.rop,initial.torque)

    @staticmethod
    def _validate(c,f):
        values=[c.ambient,c.pump_rpm,c.rotary_rpm,c.wob,c.load,f.restriction,f.loss_lps,f.cooling,f.efficiency,f.formation]
        if not all(math.isfinite(x) for x in values): raise ValueError('Nonfinite input')
        if min(c.pump_rpm,c.rotary_rpm,c.wob,f.loss_lps)<0 or not 0<=c.load<=1 or min(f.restriction,f.cooling,f.formation)<=0 or not 0<=f.efficiency<=1: raise ValueError('Invalid command or fault')

    def step(self, commands=Commands(), faults=Faults()):
        self._validate(commands,faults)
        t=thermal.advance(self.thermal,commands,faults,self.config)
        h=hydraulics.advance(self.hydraulic,commands,faults,t.mud,self.config)
        m=mechanics.advance(self.mechanical,commands,faults,self.config)
        self.thermal,self.hydraulic,self.mechanical=t,h,m
        self.commands=commands
        self.ticks+=1

    def snapshot(self):
        h,t,m,c=self.hydraulic,self.thermal,self.mechanical,self.commands
        return {'sim_seconds':round(self.ticks*self.config.dt,9),'pressure_bar':h.pressure,'flow_in_lps':h.flow,'flow_out_lps':h.return_flow,'tank_volume_m3':h.volume,'rpm':c.rotary_rpm,'torque_knm':m.torque,'wob_kn':c.wob,'rop_mph':m.rop,'depth_m':m.depth,'pump_rpm':c.pump_rpm,'ambient_c':c.ambient,'motor_c':t.motor,'mud_c':t.mud,'load_pct':100*c.load,'operating_state':int(c.mode)}
