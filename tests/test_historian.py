import unittest,tempfile,threading
from pathlib import Path
from historian.database import Historian
from historian.collector import poll
from industrial.client import Client
from industrial.plc import PLC
from industrial.modbus_server import ModbusServer
from run_instrumented import frames
class TestHistorian(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'test.db'; self.h=Historian(self.path); self.f=next(frames('N02',1))[0]
    def tearDown(self): self.h.close(); self.tmp.cleanup()
    def test_duplicate(self):
        self.assertEqual(self.h.record(self.f),'sample'); self.assertEqual(self.h.record(self.f),'duplicate'); self.assertEqual(len(self.h.history(self.f['run_id'])),1)
    def test_restart(self):
        self.h.record(self.f); self.h.close(); self.h=Historian(self.path); self.assertEqual(self.h.record(self.f),'duplicate')
    def test_run_identity(self):
        self.h.record(self.f); self.f['run_id']+=1; self.h.record(self.f); self.assertEqual(len(self.h.summary()['runs']),2)
    def test_null(self):
        self.f['ambient_c']=None; self.f['quality_mask']=1<<10; self.h.record(self.f); self.assertIsNone(self.h.history(self.f['run_id'])[0]['ambient_c'])
    def test_gap(self):
        self.h.record(self.f); self.f['sequence']=5; self.h.record(self.f); self.assertEqual(self.h.summary()['events'][0]['detail'],'4')
    def test_outage(self):
        self.h.record(error='timeout'); self.h.record(error='timeout'); self.h.record(self.f); self.assertEqual([e['kind'] for e in self.h.summary()['events']],['outage_started','outage_ended'])
    def test_network(self):
        plc=PLC(self.f)
        with ModbusServer(plc,0) as s:
            t=threading.Thread(target=s.serve_forever); t.start()
            try:
                c=Client(port=s.server_address[1]); self.assertEqual(poll(c,self.h),'sample'); plc.publish(self.f,False); self.assertEqual(poll(c,self.h),'unavailable'); plc.publish(self.f); self.assertEqual(poll(c,self.h),'duplicate')
            finally: s.shutdown(); t.join()
