"""Single-process local demo: real TCP acquisition, SQLite and HTTP."""
import argparse, secrets, threading, time
from pathlib import Path
from run_instrumented import frames
from industrial.plc import PLC
from industrial.modbus_server import ModbusServer
from industrial.client import Client
from historian.database import Historian
from historian.collector import poll
from workstation.server import make_server
from simulator.scenarios import SCENARIOS

def acquire(rows, plc, client, store, scenario, stop, interval):
    deadline=time.monotonic()
    for frame in rows:
        if stop.is_set(): break
        plc.publish(frame, not (scenario=='F06' and 60<=frame['sim_seconds']<75))
        poll(client,store)
        deadline+=interval
        if stop.wait(max(0,deadline-time.monotonic())): break

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scenario',choices=SCENARIOS,default='F01'); p.add_argument('--seconds',type=int,default=1800); p.add_argument('--speed',type=float,default=3); p.add_argument('--db',default='data/workstation.db'); p.add_argument('--port',type=int,default=8080); p.add_argument('--modbus-port',type=int,default=1502); p.add_argument('--mud-csv'); p.add_argument('--thermal-csv'); p.add_argument('--broken-at',type=int); a=p.parse_args()
    if a.seconds<1 or a.speed<=0: p.error('Positive seconds and speed required')
    Path(a.db).parent.mkdir(parents=True,exist_ok=True)
    run=secrets.randbits(32)
    if bool(a.mud_csv)!=bool(a.thermal_csv): p.error('Supply both CSV files')
    if a.mud_csv:
        from simulation.external.importer import frames as external_frames
        source=((f,None) for f in external_frames(a.mud_csv,a.thermal_csv,run,a.seconds,a.broken_at))
        a.scenario='EXTERNAL-HYBRID'
    else: source=frames('N02' if a.scenario=='F06' else a.scenario,a.seconds,run_id=run)
    first,_=next(source)
    from itertools import chain
    plc=PLC(first); stop=threading.Event()
    with ModbusServer(plc,a.modbus_port) as tcp, make_server(a.db,a.port) as http:
        def worker():
            h=Historian(a.db)
            try: acquire(chain([first],(f for f,_ in source)),plc,Client(port=tcp.server_address[1]),h,a.scenario,stop,1/a.speed)
            finally: h.close()
        network=threading.Thread(target=tcp.serve_forever,daemon=True); network.start()
        job=threading.Thread(target=worker); job.start()
        print(f'Run {run} | {a.scenario} | http://127.0.0.1:{http.server_port} | Ctrl+C to stop',flush=True)
        try: http.serve_forever()
        except KeyboardInterrupt: pass
        finally: stop.set(); job.join(); tcp.shutdown(); network.join()
if __name__=='__main__': main()
