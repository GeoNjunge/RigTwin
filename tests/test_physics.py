import unittest, math
from run import generate
from simulator.engine import RigSimulator
from simulator.config import Commands, Faults
from simulator.environment import ambient_temperature

class PhysicsTests(unittest.TestCase):
    def test_environment(self):
        self.assertAlmostEqual(ambient_temperature(15),41)
        self.assertAlmostEqual(ambient_temperature(3),23)
    def test_conservation(self):
        rows=list(generate('F02',120)); self.assertAlmostEqual(rows[-1]['tank_volume_m3'],40-2*60/1000,places=8)
        self.assertAlmostEqual(list(generate('N01',120))[-1]['tank_volume_m3'],40)
    def test_pressure(self):
        a=list(generate('N01',120))[-1]; b=list(generate('F01',120))[-1]
        self.assertAlmostEqual(b['pressure_bar']/a['pressure_bar'],1.35,places=5)
    def test_heat(self):
        a=list(generate('N02',1800))[-1]; b=list(generate('F08',1800))[-1]
        self.assertAlmostEqual(a['motor_c'],61); self.assertGreater(b['motor_c'],75)
    def test_depth(self):
        self.assertAlmostEqual(list(generate('N01',360))[-1]['depth_m'],1801.2,places=7)
        rows=list(generate('N08',120)); self.assertAlmostEqual(rows[-1]['depth_m'],rows[60]['depth_m'])
    def test_repeatability(self): self.assertEqual(list(generate('N03',10)),list(generate('N03',10)))
    def test_invalid(self):
        r=RigSimulator()
        with self.assertRaises(ValueError): r.step(Commands(load=2))
        with self.assertRaises(ValueError): r.step(faults=Faults(cooling=0))
    def test_finite(self):
        for row in generate('N05',120): self.assertTrue(all(math.isfinite(x) for x in row.values()))
    def test_boundary(self):
        r=RigSimulator(); r.hydraulic=type(r.hydraulic)(25,100,25,.001)
        with self.assertRaises(RuntimeError): r.step(faults=Faults(loss_lps=25))
if __name__=='__main__': unittest.main()
