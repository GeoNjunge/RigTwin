# Sensor catalog v1
Read-only Modbus TCP localhost:1502, unit 1, FC04, zero-based input registers, IEEE754 float32 big-endian high word first. Publish one coherent snapshot per second. Read all 36 registers in one request. Quality bit i=1 means float tag i invalid; stale sequence detected separately. Invalid values stored as NULL, never zero. Sequence and run ID unsigned 32-bit; deduplicate by (run_id,sequence). UTC acquisition timestamp stored by collector; simulation time separate.

| Offset | Tag | Unit | Noise sigma |
|---|---|---|---|
|0|PT-101|bar|0.5|
|2|FT-101|L/s|0.15|
|4|FT-102|L/s|0.15|
|6|LT-101|m³|0.03|
|8|ST-101|RPM|0.5|
|10|TQ-101|kN·m|0.05|
|12|WT-101|kN|0.2|
|14|ROP-101|m/h|0.1|
|16|MD-101|m|0.01|
|18|ST-102|RPM|0.5|
|20|TT-001|°C|0.2|
|22|TT-102|°C|0.3|
|24|TT-103|°C|0.2|
|26|LD-101|%|0.5|
|28|Operating state|uint16|—|
|29|Invalid bitmask|uint16|—|
|30|Sequence|uint32|—|
|32|Elapsed simulation seconds|uint32|—|
|34|Run ID|uint32|—|

Float tags occupy offset and offset+1. Use struct.pack('>f',value) and unpack('>HH',bytes). Test known vector 1.0 = 0x3f80,0x0000. Keep server on loopback; no real equipment connection. Fault injection separate from telemetry interface.
