"""Offline telemetry generator. Truth is optional and kept in a separate file."""
import argparse,csv
from pathlib import Path
from run import generate
from simulator.scenarios import SCENARIOS
from instrumentation.bank import SensorBank
from instrumentation.scenarios import sensor_faults

def frames(name,seconds,seed=42,run_id=1):
    if name=='F06': raise ValueError('Communication fault belongs to next release')
    bank=SensorBank(seed,run_id)
    for truth in generate(name,seconds):
        yield bank.sample(truth,sensor_faults(name,truth['sim_seconds'])),truth

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scenario',choices=[s for s in SCENARIOS if s!='F06'],default='F04')
    p.add_argument('--seconds',type=int,default=120)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--run-id',type=int,default=1)
    p.add_argument('--output',type=Path,default=Path('data/telemetry.csv'))
    p.add_argument('--truth',type=Path)
    a=p.parse_args()
    if a.seconds<1: p.error('seconds must be positive')
    if a.truth and a.truth.resolve()==a.output.resolve(): p.error('Use separate paths')
    from contextlib import ExitStack
    with ExitStack() as stack:
        def writer(path,row):
            path.parent.mkdir(parents=True,exist_ok=True)
            f=stack.enter_context(path.open('w',newline=''))
            w=csv.DictWriter(f,fieldnames=list(row)); w.writeheader(); return w
        rows=frames(a.scenario,a.seconds,a.seed,a.run_id)
        first,truth=next(rows); w=writer(a.output,first); w.writerow(first)
        tw=writer(a.truth,truth) if a.truth else None
        if tw: tw.writerow(truth)
        for row,truth in rows:
            w.writerow(row)
            if tw: tw.writerow(truth)
    print(f'Wrote {a.output}: {a.seconds+1} synthetic samples')
if __name__=='__main__': main()
