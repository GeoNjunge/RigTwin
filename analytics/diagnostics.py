"""Advisory diagnostics, consuming measured frames only."""
import math
from collections import deque
from instrumentation.catalog import TAGS
BITS={t.key:i for i,t in enumerate(TAGS)}

def valid(row,*keys):
    return all(not row['quality_mask'] & (1<<BITS[k]) and isinstance(row.get(k),(int,float)) and math.isfinite(row[k]) for k in keys)

class Diagnostics:
    def __init__(self):
        self.previous=None; self.thermal=None; self.window=deque(maxlen=12); self.mode_age=0
    def evaluate(self,r):
        p=self.previous; self.previous=r
        contiguous=p is not None and r['run_id']==p['run_id'] and r['sim_seconds']==p['sim_seconds']+1 and r['sequence']==p['sequence']+1
        if not contiguous:
            self.thermal=None; self.window.clear(); self.mode_age=0
        self.mode_age=self.mode_age+1 if contiguous and p['operating_state']==r['operating_state'] else 1
        out={k:None for k in ('thermal','hydraulic','circulation','frozen_pressure','invalid_sensor')}
        out['invalid_sensor']=(bool(r['quality_mask']),not bool(r['quality_mask']),{'quality_mask':r['quality_mask']})
        if valid(r,'ambient_c','motor_c','load_pct'):
            a,m,l=(r[k] for k in ('ambient_c','motor_c','load_pct'))
            if self.thermal is None: self.thermal=a+20*l/100 if r['sim_seconds']==0 else m
            else: self.thermal+=(a+20*l/100-self.thermal)/600
            residual=m-self.thermal
            out['thermal']=(abs(residual)>8,abs(residual)<5,{'expected_c':self.thermal,'measured_c':m,'residual_c':residual})
        else: self.thermal=None
        if valid(r,'pressure_bar','flow_in_lps','mud_c'):
            q=r['flow_in_lps']; self.window.append((r['pressure_bar'],q))
            if len(self.window)==12:
                pressures,flows=zip(*self.window); frozen=max(pressures)-min(pressures)<1e-6 and max(flows)-min(flows)>1
                out['frozen_pressure']=(frozen,max(pressures)-min(pressures)>1e-6,{'pressure_span':max(pressures)-min(pressures),'flow_span':max(flows)-min(flows)})
            stable=len(self.window)==12 and max(x[1] for x in self.window)-min(x[1] for x in self.window)<1.5
            if r['operating_state']==2 and self.mode_age>=12 and q>5 and stable:
                expected=.16*math.exp(-.015*(r['mud_c']-35))*q*q; residual=r['pressure_bar']-expected
                out['hydraulic']=(abs(residual)>max(10,.15*expected),abs(residual)<max(6,.09*expected),{'expected_bar':expected,'residual_bar':residual,'measured_bar':r['pressure_bar']})
        else: self.window.clear()
        if valid(r,'flow_in_lps','flow_out_lps') and r['operating_state']==2 and self.mode_age>=12:
            delta=r['flow_in_lps']-r['flow_out_lps']; out['circulation']=(abs(delta)>1,abs(delta)<.5,{'imbalance_lps':delta})
        return out
