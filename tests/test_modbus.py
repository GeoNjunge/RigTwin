import unittest,threading,struct,socket
from run_instrumented import frames
from industrial.register_map import encode,decode
from industrial.plc import PLC
from industrial.modbus_server import ModbusServer,receive
from industrial.client import Client,ModbusError
class TestModbus(unittest.TestCase):
    def setUp(self):
        self.frame=next(frames('N02',1))[0]; self.plc=PLC(self.frame); self.server=ModbusServer(self.plc,0); self.thread=threading.Thread(target=self.server.serve_forever); self.thread.start(); self.client=Client(port=self.server.server_address[1])
    def tearDown(self): self.server.shutdown(); self.server.server_close(); self.thread.join()
    def test_vector(self):
        self.frame['pressure_bar']=1.; self.assertEqual(encode(self.frame)[:2],(0x3f80,0))
    def test_roundtrip(self):
        row=self.client.sample(); self.assertAlmostEqual(row['pressure_bar'],self.frame['pressure_bar'],places=4); self.assertEqual(row['run_id'],self.frame['run_id'])
    def test_invalid(self):
        self.frame['ambient_c']=None; self.frame['quality_mask']=1<<10; self.plc.publish(self.frame); self.assertIsNone(self.client.sample()['ambient_c'])
    def test_range(self):
        with self.assertRaises(ModbusError): self.client.read(35,2)
    def test_outage_recovery(self):
        self.plc.publish(self.frame,False)
        with self.assertRaises((EOFError,OSError)): self.client.sample()
        self.plc.publish(self.frame); self.assertEqual(self.client.sample()['sequence'],0)
    def test_write_rejected(self):
        with socket.create_connection(('127.0.0.1',self.server.server_address[1])) as s:
            s.sendall(struct.pack('>HHHBBHH',1,0,6,1,6,0,99)); self.assertEqual(receive(s,9)[-2:],b'\x86\x01')
    def test_publish(self):
        self.frame['sequence']=42; self.plc.publish(self.frame); self.assertEqual(self.client.sample()['sequence'],42)
