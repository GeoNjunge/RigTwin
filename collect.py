import argparse,time
from pathlib import Path
from industrial.client import Client
from historian.database import Historian
from historian.collector import poll

def main():
    p=argparse.ArgumentParser(); p.add_argument('--db',default='data/rig.db'); p.add_argument('--port',type=int,default=1502); p.add_argument('--interval',type=float,default=1); p.add_argument('--samples',type=int,default=0,help='Poll attempts; zero runs until interrupted'); a=p.parse_args()
    if a.interval<=0 or a.samples<0: p.error('Invalid interval or samples')
    Path(a.db).parent.mkdir(parents=True,exist_ok=True)
    store=Historian(a.db); client=Client(port=a.port); n=0
    try:
        while not a.samples or n<a.samples:
            start=time.monotonic(); print(poll(client,store),flush=True); n+=1
            if not a.samples or n<a.samples: time.sleep(max(0,a.interval-(time.monotonic()-start)))
    except KeyboardInterrupt: pass
    finally: store.close()
if __name__=='__main__': main()
