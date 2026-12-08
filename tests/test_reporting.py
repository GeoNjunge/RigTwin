import unittest,tempfile
from pathlib import Path
from run_instrumented import frames
from analytics.reporting import shift_report,incident_window
from analytics.report_export import write_html
class ReportingTests(unittest.TestCase):
    def setUp(self): self.rows=[r for r,_ in frames('N02',120)]
    def test_full(self):
        r=shift_report(self.rows,0,100); self.assertEqual(r['availability_pct'],100); self.assertEqual(r['unknown_seconds'],0); self.assertEqual(r['drilling_seconds'],100)
    def test_gap(self):
        r=shift_report([x for x in self.rows if x['sim_seconds']!=50],0,100); self.assertEqual(r['received_samples'],99); self.assertEqual(r['unknown_seconds'],2)
    def test_empty(self): self.assertIsNone(shift_report([],0,10)['average_rop_mph'])
    def test_invalid(self):
        with self.assertRaises(ValueError): shift_report(self.rows,10,10)
    def test_incident(self):
        rows=[r for r,_ in frames('F01',150)]; r=shift_report(rows,0,150); self.assertTrue(r['incidents']); self.assertTrue(incident_window(rows,r['incidents'][0]))
    def test_html_escape(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'r.html'; write_html(p,shift_report(self.rows,0,100),['<script>']); self.assertIn('&lt;script&gt;',p.read_text())
