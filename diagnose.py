import argparse,json
from historian.database import Historian
from analytics.incidents import analyze

def main():
    p=argparse.ArgumentParser(); p.add_argument('--db',default='data/rig.db'); p.add_argument('--run-id',type=int,required=True); a=p.parse_args()
    h=Historian(a.db)
    try: print(json.dumps(analyze(h.history(a.run_id)),indent=2))
    finally: h.close()
if __name__=='__main__': main()
