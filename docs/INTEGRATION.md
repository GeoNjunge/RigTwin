# Integration and handoff

## FUXA (optional, unverified)
Install FUXA using its official instructions: https://github.com/frangoteam/FUXA . Run it on the same host/network namespace as RigTwin. Create a Modbus TCP device targeting 127.0.0.1:1502, unit 1, input registers (FC04), zero-based offsets. Some interfaces display one-based or 30001-style addresses: confirm using a known value. Configure Float32 big-endian, high word first, two registers per tag. See specification/SENSOR_CATALOG.md for the full map. Use read-only tags; no writes. Start `python3 serve.py --scenario N02 --seconds 1800` for a stable live source. Docker/WSL networking may require separate configuration; the server intentionally binds only to loopback. Do not expose it to external networks. No FUXA project file or verified connection is supplied.

## Integrated launcher
The acquisition worker publishes each simulated frame, reads it back through actual TCP and commits it to SQLite. It waits 1/speed seconds between frames, so actual runtime includes processing overhead. The worker finishes after the selected duration; the HTTP server remains available. Offline demo generation is separate and should be performed after the live worker finishes to avoid mixing poll-event streams. The original separate-process commands remain available.

## Verification
55 automated tests passed; JavaScript syntax check passed. Chromium navigation was blocked by administrator policy, so no verified screenshot or browser interaction claim is made. FUXA was not installed or tested. Run the browser manually and verify scenario selection, chart overlays, incident selection and report export before presenting.
