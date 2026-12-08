import unittest, threading, tempfile
from pathlib import Path
from simulation.external.importer import frames,read_trace,MUD
from industrial.plc import PLC
from industrial.modbus_server import ModbusServer
from industrial.client import Client
from historian.database import Historian
from historian.collector import poll
from analytics.incidents import analyze
D=Path(__file__).resolve().parents[1]/'data/modelica_exports'
M=D/'MudCirculation_normal.csv'; T=D/'thermal_fault.csv'
class ExternalTests(unittest.TestCase):
    def test_grid(self): self.assertEqual(len(read_trace(M,MUD)),1801)
    def test_mismatch(self):
        with self.assertRaises(ValueError): next(frames(M,D/'MotorCooling_normal.csv'))
    def test_fault(self):
        rows=list(frames(M,T)); self.assertEqual(len(rows),1801); self.assertTrue(any(x['kind']=='thermal' for x in analyze(rows)))
    def test_wire(self):
        rows=list(frames(M,T,seconds=2,broken_at=1)); plc=PLC(rows[0])
        with tempfile.TemporaryDirectory() as d, ModbusServer(plc,0) as server:
            th=threading.Thread(target=server.serve_forever); th.start(); h=Historian(Path(d)/'test.db')
            try:
                for row in rows:
                    plc.publish(row); poll(Client(port=server.server_address[1]),h)
                stored=h.history(1); self.assertEqual(len(stored),3); self.assertIsNone(stored[1]['pressure_bar']); self.assertTrue(stored[1]['quality_mask']&1)
            finally: h.close(); server.shutdown(); th.join()
