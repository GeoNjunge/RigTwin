import argparse,json,csv
from historian.database import Historian

def main():
    p=argparse.ArgumentParser(); p.add_argument('--db',default='data/rig.db'); p.add_argument('--run-id',type=int); p.add_argument('--start',type=int,default=0); p.add_argument('--end',type=int,default=4294967295); p.add_argument('--csv'); a=p.parse_args()
    if a.csv and a.run_id is None: p.error('--csv requires --run-id')
    h=Historian(a.db)
    try:
        if a.run_id is None: print(json.dumps(h.summary(),indent=2)); return
        rows=h.history(a.run_id,a.start,a.end)
        if a.csv and rows:
            with open(a.csv,'w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        else: print(json.dumps(rows,indent=2))
    finally: h.close()
if __name__=='__main__': main()
