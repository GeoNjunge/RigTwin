"""Transport failures are recorded separately from equipment readings."""
import math
from industrial.client import ModbusError
from instrumentation.catalog import TAGS

def validate(frame):
    for i,tag in enumerate(TAGS):
        value=frame[tag.key]
        if frame['quality_mask'] & (1<<i):
            if value is not None: raise ValueError('Invalid flag must map to None')
        elif value is None or not math.isfinite(value): raise ValueError('Unflagged invalid value')
    return frame

def poll(client,store):
    try: frame=validate(client.sample())
    except (OSError,EOFError,ModbusError,ValueError) as exc:
        return store.record(error=f'{type(exc).__name__}: {exc}')
    return store.record(frame)
