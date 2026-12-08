# Workstation v0.7

Run `python3 workstation.py` and open http://127.0.0.1:8080. Expand Generate offline demonstration, select a scenario and generate. Choose F08 and 1800 seconds for a thermal incident, or F01 and 150 seconds for a fast hydraulic demonstration. Click an incident to inspect its evidence and trend. Choose shift boundaries and Calculate, then open HTML or CSV. Observations are included in HTML only.

## Architecture
`service.py` owns database queries and offline demonstration imports. `server.py` maps HTTP requests to service methods and serves static assets. `static/app.js` renders measurements, SVG trends and reports; CSS handles layout. No external dependencies or CDN. The browser polls every five seconds. It displays the last recorded acquisition timestamp, not a guarantee of live connectivity.

For actual TCP acquisition, start `python3 serve.py --scenario F01 --seconds 150` and `python3 collect.py --db data/workstation.db --samples 150` in separate terminals. Keep the workstation running. Refresh to select the new run. Do not use offline demo generation concurrently with a live collector in the same database (single writer assumption).

API: GET /api/runs; /api/live?run=ID; /api/history?run=ID&start=0&end=150; /api/incidents?run=ID; /api/incident?run=ID&index=0; /api/report?run=ID&start=0&end=150; /api/export with the same parameters plus format=csv or html. POST /api/demo accepts JSON scenario and seconds. Offline F06 omits samples, not actual network failures. Actual outage testing remains in v0.3/v0.4.

## Limitations
Localhost only; no authentication or production hardening. Historical replay diagnostics, not a real-time alarm service. Full run history is fetched and analysed on each refresh; suitable for short demonstrations only. Incident index is positional and may change on refresh. No FUXA, FastAPI or external client interoperability verification. No persisted notes or acknowledgements. Expected values are in incident evidence, not continuous predicted trend overlays. Synthetic model only; never use for real safety decisions.
