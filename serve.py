"""Publish simulated telemetry in real time; Ctrl+C stops the server."""
import argparse,time,threading,secrets
from run_instrumented import frames
from simulator.scenarios import SCENARIOS
from industrial.plc import PLC
from industrial.modbus_server import ModbusServer

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--scenario',choices=SCENARIOS,default='N02'); p.add_argument('--seconds',type=int,default=1800); p.add_argument('--port',type=int,default=1502); p.add_argument('--speed',type=float,default=1); a=p.parse_args()
    if a.seconds<1 or a.speed<=0: p.error('Positive duration and speed required')
    rows=frames('N02' if a.scenario=='F06' else a.scenario,a.seconds,run_id=secrets.randbits(32)); first,_=next(rows)
    plc=PLC(first)
    with ModbusServer(plc,a.port) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        print(f'FC04 on 127.0.0.1:{a.port}; scenario {a.scenario}',flush=True)
        try:
            start=time.monotonic()
            for frame,_ in rows:
                time.sleep(max(0,start+frame['sim_seconds']/a.speed-time.monotonic()))
                plc.publish(frame,not(a.scenario=='F06' and 60<=frame['sim_seconds']<75))
        except KeyboardInterrupt: pass
        finally: server.shutdown(); thread.join()
if __name__=='__main__': main()
