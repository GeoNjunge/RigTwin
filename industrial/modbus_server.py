"""Minimal read-only Modbus TCP FC04 server for local simulation only."""
import socketserver, struct

def receive(sock,n):
    data=bytearray()
    while len(data)<n:
        chunk=sock.recv(n-len(data))
        if not chunk: raise EOFError
        data.extend(chunk)
    return bytes(data)

class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        try:
            while True:
                tid,pid,length,unit=struct.unpack('>HHHB',receive(self.request,7))
                if pid!=0 or not 2<=length<=254: return
                pdu=receive(self.request,length-1); fc=pdu[0]
                if unit!=1: return
                if fc!=4: response=bytes([fc|128,1])
                elif len(pdu)!=5: response=b'\x84\x03'
                else:
                    start,count=struct.unpack('>HH',pdu[1:])
                    if not 1<=count<=125: response=b'\x84\x03'
                    else:
                        try:
                            words=self.server.plc.read(start,count)
                            response=bytes([4,count*2])+struct.pack(f'>{count}H',*words)
                        except IndexError: response=b'\x84\x02'
                self.request.sendall(struct.pack('>HHHB',tid,0,len(response)+1,unit)+response)
        except (EOFError,OSError): return

class ModbusServer(socketserver.ThreadingTCPServer):
    allow_reuse_address=True
    daemon_threads=True
    def __init__(self,plc,port=1502):
        self.plc=plc
        super().__init__(('127.0.0.1',port),Handler)
