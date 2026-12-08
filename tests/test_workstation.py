import unittest,tempfile,threading,json,urllib.request,urllib.error
from pathlib import Path
from workstation.server import make_server
class WorkstationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.server=make_server(str(Path(self.tmp.name)/'test.db'),0); self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start(); self.base=f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self): self.server.shutdown(); self.server.server_close(); self.thread.join(); self.tmp.cleanup()
    def get(self,path):
        with urllib.request.urlopen(self.base+path) as r: return r.read()
    def demo(self,scenario='F01'):
        req=urllib.request.Request(self.base+'/api/demo',data=json.dumps({'scenario':scenario,'seconds':100}).encode(),headers={'Content-Type':'application/json'}); return json.loads(urllib.request.urlopen(req).read())['run_id']
    def test_static(self): self.assertIn(b'Operations workstation',self.get('/')); self.assertIn(b'async function',self.get('/app.js'))
    def test_empty(self): self.assertEqual(json.loads(self.get('/api/runs'))['runs'],[])
    def test_pipeline(self):
        run=self.demo(); q=f'?run={run}'; self.assertEqual(json.loads(self.get('/api/live'+q))['sim_seconds'],100); self.assertEqual(len(json.loads(self.get('/api/history'+q))),101); self.assertTrue(json.loads(self.get('/api/incidents'+q))); self.assertTrue(json.loads(self.get('/api/incident'+q))); self.assertEqual(json.loads(self.get('/api/report'+q+'&end=100'))['availability_pct'],100); self.assertIn(b'Shift report',self.get('/api/export'+q+'&end=100')); self.assertIn(b'availability_pct',self.get('/api/export'+q+'&end=100&format=csv'))
    def test_gap(self):
        run=self.demo('F06'); self.assertEqual(len(json.loads(self.get(f'/api/history?run={run}'))),86)
    def test_invalid(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.get('/api/live?run=999')
        self.assertEqual(e.exception.code,400)
