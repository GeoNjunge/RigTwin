"""Pure reporting calculations; one-second intervals, no interpolation across gaps."""
from analytics.diagnostics import valid
from analytics.incidents import analyze

def shift_report(rows,start,end):
    if end<=start: raise ValueError('end must exceed start')
    rows=sorted(rows,key=lambda r:r['sim_seconds'])
    if len({r['run_id'] for r in rows})>1: raise ValueError('one run required')
    if len({r['sim_seconds'] for r in rows})!=len(rows): raise ValueError('duplicate simulation time')
    selected=[r for r in rows if start<=r['sim_seconds']<end]
    by_time={r['sim_seconds']:r for r in rows}
    drilling=other=0; progress=0.; depth_intervals=0; imbalance=0.; flow_seconds=0
    for r in selected:
        nxt=by_time.get(r['sim_seconds']+1)
        if nxt is None or nxt['sequence']!=r['sequence']+1: continue
        if nxt['operating_state']==2:
            drilling+=1
            if valid(r,'depth_m') and valid(nxt,'depth_m'):
                progress+=nxt['depth_m']-r['depth_m']; depth_intervals+=1
        else: other+=1
        if valid(r,'flow_in_lps','flow_out_lps'):
            imbalance+=(r['flow_in_lps']-r['flow_out_lps'])/1000; flow_seconds+=1
    def values(key): return [r[key] for r in selected if valid(r,key)]
    pressures=values('pressure_bar'); temperatures=values('ambient_c')
    incidents=[i for i in analyze([r for r in rows if r['sim_seconds']<end]) if i['detected']<end and (i['end'] is None or i['end']>=start)]
    return dict(start=start,end=end,expected_samples=end-start,received_samples=len(selected),availability_pct=100*len(selected)/(end-start),drilling_seconds=drilling,other_seconds=other,unknown_seconds=end-start-drilling-other,observed_drilling_progress_m=progress if depth_intervals else None,depth_coverage_seconds=depth_intervals,average_rop_mph=progress*3600/depth_intervals if depth_intervals else None,peak_pressure_bar=max(pressures,default=None),peak_ambient_c=max(temperatures,default=None),observed_flow_imbalance_m3=imbalance if flow_seconds else None,flow_coverage_seconds=flow_seconds,incidents=incidents)

def incident_window(rows,incident,padding=30):
    if padding<0: raise ValueError('negative padding')
    end=incident['end'] if incident['end'] is not None else max((r['sim_seconds'] for r in rows),default=incident['detected'])
    return [dict(r,phase='before' if r['sim_seconds']<incident['start'] else 'after' if r['sim_seconds']>end else 'during') for r in rows if r['run_id']==incident['run_id'] and incident['start']-padding<=r['sim_seconds']<=end+padding]
