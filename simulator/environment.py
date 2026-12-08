import math

def ambient_temperature(local_hour: float) -> float:
    """Synthetic EAT daily cycle, not observed weather."""
    return 32 + 9 * math.cos(2 * math.pi * (local_hour - 15) / 24)
