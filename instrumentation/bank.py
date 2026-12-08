"""Produce one coherent telemetry frame per simulated second."""
import random
from .catalog import TAGS
from .sensor import Sensor, SensorFault

class SensorBank:
    def __init__(self, seed=42, run_id=1):
        if not 0 <= run_id < 2**32: raise ValueError('run_id must fit uint32')
        self.run_id = run_id
        self.sequence = 0
        self.last_time = -1
        self.sensors = {tag.key: Sensor(tag, random.Random(seed+i)) for i,tag in enumerate(TAGS)}

    def sample(self, truth, faults=None):
        faults = faults or {}
        t = truth['sim_seconds']
        if not 0 <= t < 2**32 or int(t)!=t or t <= self.last_time:
            raise ValueError('Expected increasing integer simulation seconds')
        if self.sequence >= 2**32: raise OverflowError('Start a new run')
        if set(faults)-set(self.sensors): raise ValueError('Unknown sensor')
        frame = {'run_id':self.run_id,'sequence':self.sequence,'sim_seconds':int(t),'operating_state':truth['operating_state']}
        mask = 0
        for i,tag in enumerate(TAGS):
            value = self.sensors[tag.key].measure(truth[tag.key],truth['ambient_c'],faults.get(tag.key,SensorFault()))
            frame[tag.key] = value
            if value is None: mask |= 1 << i
        frame['quality_mask'] = mask
        self.sequence += 1
        self.last_time = t
        return frame
