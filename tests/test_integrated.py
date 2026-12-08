import unittest,tempfile,threading,json,urllib.request
from pathlib import Path
from launch import acquire
from run_instrumented import frames
from industrial.plc import PLC
from industrial.modbus_server import ModbusServer
from industrial.client import Client
from historian.database import Historian
from workstation.server import make_server
class IntegratedTests(unittest.TestCase):
    def test_tcp_to_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=str(Path(tmp)/'rig.db'); rows=[f for f,_ in frames('F01',100,run_id=42)]; plc=PLC(rows[0]); h=Historian(path)
            with ModbusServer(plc,0) as tcp, make_server(path,0) as http:
                threads=[threading.Thread(target=s.serve_forever,daemon=True) for s in (tcp,http)]
                for t in threads:t.start()
                try:
                    acquire(rows,plc,Client(port=tcp.server_address[1]),h,'F01',threading.Event(),0)
                    def get(endpoint):
                        with urllib.request.urlopen(f'http://127.0.0.1:{http.server_port}/api/{endpoint}') as r:return json.load(r)
                    self.assertEqual(get('live?run=42')['sim_seconds'],100)
                    self.assertEqual(len(get('history?run=42')),101)
                    self.assertTrue(any(i['kind']=='hydraulic' for i in get('incidents?run=42')))
                    self.assertEqual(get('report?run=42&end=100')['availability_pct'],100)
                finally:
                    for s in (tcp,http):s.shutdown()
                    for t in threads:t.join()
                    h.close()
