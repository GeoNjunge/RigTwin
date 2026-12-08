"""Independent TCP client; no simulator or ground-truth imports."""
import socket,struct
from .modbus_server import receive
from .register_map import decode,COUNT
class ModbusError(Exception): pass
class Client:
    def __init__(self,host='127.0.0.1',port=1502,timeout=2):
        self.host=host; self.port=port; self.timeout=timeout; self.tid=0
    def read(self,start=0,count=COUNT):
        self.tid=(self.tid+1)%65536
        with socket.create_connection((self.host,self.port),self.timeout) as s:
            s.sendall(struct.pack('>HHHBBHH',self.tid,0,6,1,4,start,count))
            tid,pid,length,unit=struct.unpack('>HHHB',receive(s,7))
            if (tid,pid,unit)!=(self.tid,0,1) or not 2<=length<=254: raise ModbusError('Invalid MBAP')
            pdu=receive(s,length-1)
            if pdu[0]==132: raise ModbusError(f'Exception {pdu[1]}')
            if len(pdu)!=2+2*count or pdu[:2]!=bytes([4,count*2]): raise ModbusError('Invalid response')
            return struct.unpack(f'>{count}H',pdu[2:])
    def sample(self): return decode(self.read())
