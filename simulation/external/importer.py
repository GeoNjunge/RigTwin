"""Strict one-second alignment of exported Modelica traces."""
import csv, math
from run import generate
from instrumentation.bank import SensorBank
from simulation.electrical.receiver import current_ma, decode

MUD=('ambient_c','pressure_bar','flow_in_lps','flow_out_lps','tank_volume_m3','mud_c','pump_rpm','load')
THERMAL=('ambient_c','motor_c','load')

def read_trace(path, keys):
    rows={}; previous=-1
    with open(path,newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        if not set(('time',*keys)) <= set(reader.fieldnames or []): raise ValueError(f'Missing columns: {path}')
        for r in reader:
            t=float(r['time']); values={k:float(r[k]) for k in keys}
            if not math.isfinite(t) or t<previous or t<0 or not all(map(math.isfinite,values.values())): raise ValueError('Invalid trace')
            previous=t
            if abs(t-round(t))<1e-7: rows[round(t)]=values # last event sample wins
    if not rows or min(rows)!=0 or len(rows)!=max(rows)+1: raise ValueError('Expected complete integer-second grid starting at zero')
    return rows

def frames(mud_path,thermal_path,run_id=1,seconds=None,broken_at=None):
    mud=read_trace(mud_path,MUD); thermal=read_trace(thermal_path,THERMAL)
    if max(mud)!=max(thermal): raise ValueError('Trace durations differ')
    end=max(mud) if seconds is None else seconds
    if not 0<=end<=max(mud): raise ValueError('Requested duration outside trace')
    for t in range(end+1):
        if abs(mud[t]['ambient_c']-thermal[t]['ambient_c'])>.01 or abs(mud[t]['load']-thermal[t]['load'])>.001: raise ValueError(f'Ambient/load mismatch at {t}s')
    bank=SensorBank(run_id=run_id)
    for t,truth in enumerate(generate('N02',end)):
        truth.update({k:v for k,v in mud[t].items() if k!='load'})
        truth.update(motor_c=thermal[t]['motor_c'],load_pct=100*mud[t]['load'])
        frame=bank.sample(truth)
        p=frame['pressure_bar']
        frame['pressure_bar']=decode(current_ma(p)) if p is not None and 0<=p<=250 and not (broken_at is not None and t>=broken_at) else None
        if frame['pressure_bar'] is None: frame['quality_mask']|=1
        yield frame
