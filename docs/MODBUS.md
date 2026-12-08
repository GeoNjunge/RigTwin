# Industrial communication walkthrough

## Why Modbus?
The sensor bank publishes measurements, but clients should not import the simulator. Modbus TCP provides a wire contract between independently running processes. This educational implementation supports only function 04 (read input registers), unit 1, loopback TCP port 1502. PyModbus was unavailable in the build environment, so the implementation uses Python sockets and struct; no claim of full protocol compliance or third-party interoperability testing is made.

## Read the code in order
1. `industrial/register_map.py`: the 14 sensor values occupy 28 words. Each IEEE754 float uses two 16-bit words, high word first. For example 1.0 becomes 0x3f80, 0x0000. The last eight words carry state, invalid mask, sequence, simulated seconds and run ID. See specification/SENSOR_CATALOG.md for offsets. Invalid floats are NaN on the wire and None after decoding; the quality bit is authoritative.
2. `industrial/plc.py`: a lock protects replacement and reading of the immutable snapshot. One request for all 36 registers avoids mixing frames. This is not a real PLC or safety controller.
3. `industrial/modbus_server.py`: MBAP header is seven bytes (transaction ID, protocol ID, length, unit ID); length includes unit ID and PDU. FC04 request carries start and count; response carries byte count and words. TCP is a byte stream, so receive loops until all bytes arrive. Unsupported functions return exception 01, bad ranges 02, bad request values 03. The server closes connections during a simulated outage.
4. `industrial/client.py`: sends a request, verifies transaction/header and response length, decodes the frame. Each poll opens a fresh connection; a later poll can recover from a failure. No simulator imports.
5. `serve.py`: advances the existing sensor generator and publishes at one simulated second per wall second by default. Run IDs are randomly assigned per process. `--speed` accelerates playback, so polling may skip frames; use speed 1 for live acquisition. The server exits at the end of the requested duration.

## Exercises
Run `python3 serve.py --scenario F06 --seconds 100` and in a second terminal `python3 read_modbus.py --samples 100`. Between simulation seconds 60 and 74 the connection is closed without a response; from second 75 reads recover. Physics continues during the outage. F07 instead publishes a valid frame with an invalid ambient temperature field. Compare the two failure modes. F04 publishes a biased pressure value without a quality flag; the future diagnostics engine must identify inconsistencies.

## FUXA preparation
For a future Modbus TCP connection use host 127.0.0.1 (when running in the same network namespace), port 1502, unit 1, input registers FC04, float32 big-endian high word first, offsets from the catalog. Some clients display one-based or 30001-style addresses; verify against the known values. FUXA has not been installed or tested. Keep the service local; do not expose this educational server to industrial networks. No authentication, TLS, write support or production hardening.

## Validation
`python3 -m unittest discover -s tests -v` runs prior tests and seven new tests including actual loopback TCP requests, invalid quality, write rejection, register range, outage/recovery and snapshot updates. See TEST_RESULTS_v03.txt. No historian or diagnostic logic yet.
