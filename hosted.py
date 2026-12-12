"""Read-only hosted case study; rebuild sample history on each start."""
import os, tempfile
from pathlib import Path
from historian.database import Historian
from simulation.external.importer import frames
from run_instrumented import frames as synthetic
from workstation.server import make_server
from industrial.plc import PLC
from industrial.modbus_server import ModbusServer
from industrial.client import Client
from historian.collector import poll
import threading

def main():
    root=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as tmp:
        db=str(Path(tmp)/'demo.db'); h=Historian(db)
        try:
            exports=root/'data/modelica_exports'
            rows=iter(frames(exports/'MudCirculation_normal.csv',exports/'thermal_fault.csv',run_id=2,seconds=1800))
            first=next(rows); plc=PLC(first)
            with ModbusServer(plc,0) as tcp:
                worker=threading.Thread(target=tcp.serve_forever,daemon=True); worker.start()
                try:
                    client=Client(port=tcp.server_address[1]); poll(client,h)
                    for row in rows: plc.publish(row); poll(client,h)
                finally: tcp.shutdown(); worker.join()
            for row,_ in synthetic('N02',1800,run_id=1): h.record(row)
            for row,_ in synthetic('CYCLE',1800,run_id=3): h.record(row)
        finally: h.close()
        with make_server(db,int(os.environ.get('PORT','8080')),host='0.0.0.0',public=True) as server:
            print('RigTwin hosted demonstration ready',flush=True); server.serve_forever()
if __name__=='__main__': main()
