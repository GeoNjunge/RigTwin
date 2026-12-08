import argparse,csv
from pathlib import Path
from simulator.engine import RigSimulator
from simulator.scenarios import inputs,SCENARIOS

def generate(name,seconds):
    c,_=inputs(name,0)
    rig=RigSimulator(c)
    yield rig.snapshot()
    for tick in range(seconds*10):
        c,f=inputs(name,tick/10)
        rig.step(c,f)
        if (tick+1)%10==0: yield rig.snapshot()

def main():
    p=argparse.ArgumentParser(description='Synthetic physical ground truth, not sensor telemetry')
    p.add_argument('--scenario',choices=SCENARIOS,default='F08'); p.add_argument('--seconds',type=int,default=1800); p.add_argument('--output',type=Path,default=Path('data/trace.csv'))
    a=p.parse_args()
    if a.seconds<1: p.error('seconds must be positive')
    if a.scenario in ('N06','F04','F05','F06','F07'): p.error('Scenario requires a later instrumentation or communication release')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w',newline='') as out:
        rows=generate(a.scenario,a.seconds); first=next(rows); w=csv.DictWriter(out,fieldnames=list(first)); w.writeheader(); w.writerow(first); w.writerows(rows)
    print(f'Wrote {a.output} (synthetic ground truth; {a.scenario})')
if __name__=='__main__': main()
