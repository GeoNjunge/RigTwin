"""Canonical FC04 input register codec; network byte order, high word first."""
import struct, math
from instrumentation.catalog import TAGS
COUNT=36

def encode(frame):
    words=[]
    mask=frame['quality_mask']
    for i,tag in enumerate(TAGS):
        v=frame[tag.key]
        if mask & (1<<i): v=float('nan')
        elif v is None or not math.isfinite(v): raise ValueError('Unflagged invalid measurement')
        words.extend(struct.unpack('>HH',struct.pack('>f',v)))
    words.extend(struct.unpack('>8H',struct.pack('>HHIII',frame['operating_state'],mask,frame['sequence'],frame['sim_seconds'],frame['run_id'])))
    return tuple(words)

def decode(words):
    if len(words)!=COUNT: raise ValueError('Expected 36 registers')
    state,mask,seq,t,run=struct.unpack('>HHIII',struct.pack('>8H',*words[28:]))
    frame=dict(operating_state=state,quality_mask=mask,sequence=seq,sim_seconds=t,run_id=run)
    for i,tag in enumerate(TAGS):
        v=struct.unpack('>f',struct.pack('>HH',*words[2*i:2*i+2]))[0]
        if not mask&(1<<i) and not math.isfinite(v): raise ValueError('Unflagged invalid measurement')
        frame[tag.key]=None if mask&(1<<i) else v
    return frame
