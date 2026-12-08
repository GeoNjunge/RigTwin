"""Episode lifecycle: consecutive evidence, hysteresis, explicit unknown state."""
class IncidentTracker:
    def __init__(self, persistence=5, recovery=5):
        self.persistence=persistence; self.recovery=recovery; self.states={}; self.incidents=[]; self.previous=None
    def update(self,row,results):
        t=row['sim_seconds']; identity=(row['run_id'],t,row['sequence'])
        if self.previous and identity!=(self.previous[0],self.previous[1]+1,self.previous[2]+1):
            for s in self.states.values():
                if s['active']: s['active']['status']='unknown'; s['active']['end']=self.previous[1]
            self.states.clear()
        self.previous=identity
        for kind,result in results.items():
            s=self.states.setdefault(kind,{'bad':0,'good':0,'active':None,'start':None})
            if result is None:
                if s['active']: s['active']['status']='unknown'; s['active']['end']=t
                s.update(bad=0,good=0,active=None,start=None); continue
            bad,good,evidence=result
            if bad:
                if not s['bad']: s['start']=t
                s['bad']+=1; s['good']=0
                if s['active'] is None and s['bad']>=self.persistence:
                    s['active']={'run_id':row['run_id'],'kind':kind,'start':s['start'],'detected':t,'end':None,'status':'active','evidence':evidence}; self.incidents.append(s['active'])
            else:
                s['bad']=0; s['good']=s['good']+1 if good else 0
                if s['active'] and s['good']>=self.recovery:
                    s['active'].update(status='cleared',end=t); s['active']=None

def analyze(rows):
    from .diagnostics import Diagnostics
    d=Diagnostics(); tracker=IncidentTracker()
    for row in rows: tracker.update(row,d.evaluate(row))
    return tracker.incidents
