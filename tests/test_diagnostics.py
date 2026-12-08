import unittest
from run_instrumented import frames
from analytics.incidents import analyze
class DiagnosticTests(unittest.TestCase):
    def kinds(self,name,seconds=180): return {i['kind'] for i in analyze(r for r,_ in frames(name,seconds))}
    def test_hot_normal(self): self.assertEqual(self.kinds('N02'),set())
    def test_spike(self): self.assertNotIn('hydraulic',self.kinds('N06'))
    def test_restriction(self): self.assertIn('hydraulic',self.kinds('F01'))
    def test_loss(self): self.assertIn('circulation',self.kinds('F02'))
    def test_bias(self): self.assertIn('hydraulic',self.kinds('F04'))
    def test_frozen(self): self.assertIn('frozen_pressure',self.kinds('F05'))
    def test_invalid(self): self.assertIn('invalid_sensor',self.kinds('F07'))
    def test_heat_fault(self): self.assertIn('thermal',self.kinds('F08',1800))
    def test_speed_change(self): self.assertNotIn('hydraulic',self.kinds('N04'))
    def test_load_change(self): self.assertNotIn('thermal',self.kinds('N07',1800))
