import unittest
from simulation.electrical.receiver import current_ma,decode,filter_step
class ElectricalTests(unittest.TestCase):
 def test_endpoints(self):
  self.assertEqual(current_ma(0),4); self.assertEqual(current_ma(250),20)
 def test_midrange(self):
  self.assertAlmostEqual(decode(current_ma(150)),150,delta=.04)
 def test_faults(self):
  for i in (0,3,21,22,float('nan')): self.assertIsNone(decode(i))
 def test_quantization(self):
  for p in range(251): self.assertAlmostEqual(decode(current_ma(p)),p,delta=.04)
 def test_filter(self):
  self.assertAlmostEqual(filter_step(1,5,.025),5-4/2.718281828,places=6)
