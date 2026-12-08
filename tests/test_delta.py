import json, unittest
from test_workstation import WorkstationTests
class DeltaTests(unittest.TestCase):
    def test_delta(self):
        w=WorkstationTests(); w.setUp()
        try:
            run=w.demo(); rows=json.loads(w.get(f'/api/delta?run={run}&after=98'))
            self.assertEqual([r['sequence'] for r in rows],[99,100])
            self.assertEqual(json.loads(w.get(f'/api/delta?run={run}&after=100')),[])
        finally: w.tearDown()
