"""Observed state intervals, without bridging missing samples."""
from simulator.config import Mode

NAMES={int(m):m.name.lower() for m in Mode}

def summarize(rows):
    rows=sorted(rows,key=lambda r:r['sim_seconds'])
    if not rows: return {'seconds':0,'durations':{},'segments':[],'complete_connections':0,'mean_connection_seconds':None}
    if len({r['run_id'] for r in rows})!=1: raise ValueError('one run required')
    segments=[]
    def add(start,end,state):
        if end<=start:return
        if segments and segments[-1]['state']==state and segments[-1]['end']==start: segments[-1]['end']=end
        else: segments.append(dict(start=start,end=end,state=state))
    add(0,rows[0]['sim_seconds'],'unknown')
    for a,b in zip(rows,rows[1:]):
        dt=b['sim_seconds']-a['sim_seconds']
        if dt<=0: raise ValueError('duplicate or invalid time')
        state=NAMES.get(b['operating_state'],'unknown') if dt==1 and b['sequence']==a['sequence']+1 else 'unknown'
        add(a['sim_seconds'],b['sim_seconds'],state)
    durations={name:0 for name in [*NAMES.values(),'unknown']}
    for s in segments: durations[s['state']]+=s['end']-s['start']
    connections=[s['end']-s['start'] for i,s in enumerate(segments) if s['state']=='connection' and 0<i<len(segments)-1 and segments[i-1]['state']!='unknown' and segments[i+1]['state']!='unknown']
    return dict(seconds=sum(durations.values()),durations=durations,segments=segments,complete_connections=len(connections),mean_connection_seconds=sum(connections)/len(connections) if connections else None)
