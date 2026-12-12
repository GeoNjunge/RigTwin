import unittest
from run import generate
from run_instrumented import frames
from analytics.operations import summarize
from industrial.register_map import encode,decode

class OperationsTests(unittest.TestCase):
    def test_cycle(self):
        rows=[r for r,_ in frames('CYCLE',1800)]
        result=summarize(rows)
        self.assertEqual(result['durations'],dict(idle=90,startup=60,drilling=1020,shutdown=60,circulation=270,connection=300,unknown=0))
        self.assertEqual(result['complete_connections'],2)
        self.assertEqual(result['mean_connection_seconds'],150)
        self.assertEqual(decode(encode(rows[751]))['operating_state'],5)
    def test_progress(self):
        rows=list(generate('CYCLE',1800))
        self.assertAlmostEqual(rows[-1]['depth_m']-rows[0]['depth_m'],3.4,places=6)
    def test_gap(self):
        rows=[r for r,_ in frames('CYCLE',20)]
        result=summarize(rows[:5]+rows[10:])
        self.assertEqual(result['durations']['unknown'],6)
        self.assertEqual(result['seconds'],20)
