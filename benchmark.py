"""Episode-level synthetic comparison; fixed thermal threshold vs contextual model."""
import json
from run_instrumented import frames
from analytics.incidents import analyze,IncidentTracker
from analytics.diagnostics import valid

def benchmark():
    results=[]
    for name in ('N01','N02','N03','N07','F03','F08'):
        rows=[r for r,_ in frames(name,1800)]
        baseline=IncidentTracker(1,1)
        for r in rows:
            v=r['motor_c']; baseline.update(r,{'thermal':(v>60,v<=60,{'measured_c':v}) if valid(r,'motor_c') else None})
        contextual=[i for i in analyze(rows) if i['kind']=='thermal']
        results.append({'scenario':name,'fault':name.startswith('F'),'baseline':bool(baseline.incidents),'contextual':bool(contextual),'contextual_detected_s':contextual[0]['detected'] if contextual else None})
    return results
if __name__=='__main__': print(json.dumps(benchmark(),indent=2))
