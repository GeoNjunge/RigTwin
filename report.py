import argparse,json
from pathlib import Path
from historian.database import Historian
from analytics.reporting import shift_report,incident_window
from analytics.report_export import write_html,write_csv

def main():
    p=argparse.ArgumentParser(); p.add_argument('--db',default='data/rig.db'); p.add_argument('--run-id',type=int,required=True); p.add_argument('--start',type=int,default=0); p.add_argument('--end',type=int,required=True); p.add_argument('--output',default='data/report'); p.add_argument('--note',action='append',default=[]); a=p.parse_args()
    h=Historian(a.db)
    try: rows=h.history(a.run_id)
    finally: h.close()
    if not rows: p.error('run has no telemetry')
    r=shift_report(rows,a.start,a.end); r['run_id']=a.run_id; r['notes']=a.note
    out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(r,indent=2)); write_html(out/'report.html',r,a.note)
    write_csv(out/'summary.csv',[{k:v for k,v in r.items() if k not in ('incidents','notes')}])
    for n,i in enumerate(r['incidents']): write_csv(out/f'incident_{n+1}.csv',incident_window(rows,i))
    print(json.dumps(r,indent=2))
if __name__=='__main__': main()
