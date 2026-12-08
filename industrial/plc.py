"""Thread-safe immutable register snapshot, independent of transport."""
from threading import Lock
from .register_map import encode
class PLC:
    def __init__(self,frame):
        self.lock=Lock(); self.words=encode(frame); self.available=True
    def publish(self,frame,available=True):
        words=encode(frame)
        with self.lock: self.words=words; self.available=available
    def read(self,start,count):
        with self.lock:
            if not self.available: raise ConnectionError('Simulated acquisition outage')
            if start<0 or count<1 or start+count>len(self.words): raise IndexError('Invalid register range')
            return self.words[start:start+count]
