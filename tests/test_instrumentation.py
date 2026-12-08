import unittest,random
from instrumentation.catalog import TAGS,Tag
from instrumentation.sensor import Sensor,SensorFault
from instrumentation.bank import SensorBank
from run_instrumented import frames
from simulator.engine import RigSimulator

class InstrumentationTests(unittest.TestCase):
    def test_catalog(self): self.assertEqual(len({t.key for t in TAGS}),14)
    def test_replay(self): self.assertEqual(list(frames('N02',10)),list(frames('N02',10)))
    def test_bias(self):
        a=list(frames('F04',65)); b=list(frames('N01',65))
        self.assertEqual(a[60][1],b[60][1]); self.assertAlmostEqual(a[60][0]['pressure_bar']-b[60][0]['pressure_bar'],20)
    def test_spike(self):
        a=list(frames('N06',61)); b=list(frames('N01',61))
        self.assertAlmostEqual(a[60][0]['pressure_bar']-b[60][0]['pressure_bar'],20)
        self.assertEqual(a[61][0],b[61][0])
    def test_freeze(self):
        a=list(frames('F05',80)); self.assertEqual(a[59][0]['pressure_bar'],a[80][0]['pressure_bar']); self.assertNotEqual(a[59][1]['pressure_bar'],a[80][1]['pressure_bar']); self.assertEqual(a[80][0]['quality_mask'],0)
    def test_invalid(self):
        a=list(frames('F07',60))[-1][0]; self.assertIsNone(a['ambient_c']); self.assertEqual(a['quality_mask'],1<<10)
    def test_thermal_drift(self):
        s=Sensor(Tag('x','X','bar',0,.02),random.Random(1)); self.assertAlmostEqual(s.measure(100,41),100.32)
    def test_duplicate_time(self):
        b=SensorBank(); t=RigSimulator().snapshot(); b.sample(t)
        with self.assertRaises(ValueError): b.sample(t)
    def test_recovery(self):
        s=Sensor(TAGS[0],random.Random(1)); self.assertIsNone(s.measure(100,25,SensorFault(invalid=True))); self.assertIsNotNone(s.measure(100,25))
    def test_sequence(self):
        a=list(frames('N01',3,run_id=7)); self.assertEqual([r['sequence'] for r,t in a],[0,1,2,3]); self.assertTrue(all(r['run_id']==7 for r,t in a))
