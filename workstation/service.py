"""Read models and explicit offline simulation import; no equipment commands."""
import secrets, threading
from historian.database import Historian
from analytics.incidents import analyze
from analytics.reporting import shift_report, incident_window
from run_instrumented import frames
from simulator.scenarios import SCENARIOS

class Service:
    def __init__(self,path): self.path=path; self.lock=threading.Lock()
    def read(self,action,run=None,start=0,end=None,index=0):
        h=Historian(self.path)
        try:
            if action=='runs': return h.summary()
            rows=h.history(run)
            if not rows: raise ValueError('Run has no telemetry')
            if action=='operations':
                from analytics.operations import summarize
                return summarize(rows)
            if action=='live': return rows[-1]
            if action=='history': return [r for r in rows if start<=r['sim_seconds']<=(end if end is not None else rows[-1]['sim_seconds'])]
            if action=='trends':
                from analytics.diagnostics import Diagnostics
                d=Diagnostics(); result=[]
                for row in rows:
                    ev=d.evaluate(row); item=dict(row)
                    for kind,key in [('thermal','expected_c'),('hydraulic','expected_bar')]:
                        item[key]=ev[kind][2][key] if ev[kind] is not None else None
                    result.append(item)
                return result
            if action=='incidents': return analyze(rows)
            if action=='incident':
                incidents=analyze(rows)
                if not 0<=index<len(incidents): raise ValueError('Unknown incident')
                return incident_window(rows,incidents[index])
            if action=='report': return shift_report(rows,start,end if end is not None else rows[-1]['sim_seconds'])
            raise ValueError('Unknown action')
        finally: h.close()
    def demo(self,scenario,seconds):
        if scenario not in SCENARIOS or not 1<=seconds<=3600: raise ValueError('Invalid scenario or duration (1–3600 seconds)')
        if not self.lock.acquire(blocking=False): raise ValueError('Another demo is running')
        try:
            h=Historian(self.path)
            try:
                run=secrets.randbits(32)
                # Offline import deliberately bypasses TCP; outage samples are omitted.
                for row,_ in frames('N02' if scenario=='F06' else scenario,seconds,run_id=run):
                    if scenario=='F06' and 60<=row['sim_seconds']<75: continue
                    h.record(row)
                return {'run_id':run,'mode':'offline synthetic import'}
            finally: h.close()
        finally: self.lock.release()
