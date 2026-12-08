# RigTwin requirements v1
Primary workflow: review shift data, investigate deviations, add notes, export report. Offline advisory workstation for synthetic rig, not a safety system.

Must: deterministic physical simulator; virtual sensors; read-only Modbus TCP; SQLite historian; pressure, flow, thermal and data-quality diagnostics; incident history and evidence; shift summary and CSV/HTML export; simple browser charts; baseline comparison. Should: notes, FUXA. Optional: OpenModelica FMU. Defer MWD/LWD, OPC UA, WITSML, ML, cloud.

## Data and interfaces
SQLite telemetry unique(run_id,sequence), indexed(run_id,sim_seconds), UTC acquisition timestamp, all tags and quality mask. Incidents keyed by run/type/episode; notes linked to shift or incident. GET /api/live, /api/history, /api/incidents, /api/incidents/{id}, /api/reports/shift, /api/reports/export. Local simulation-only scenario control. History and reports filter by run and simulation interval. Never integrate across missing samples; report unknown duration separately. Active drilling ROP = valid drilling progress / valid drilling hours, label coverage. Report start/end depth, progress, time by state, pressure/torque summaries, fluid imbalance integral, incident overlap and availability. CSV export includes units and synthetic label.

## Acceptance and build order
1. Simulator + sensors (65 min): deterministic traces, conservation and finite state tests.
2. Modbus + historian (70 min): known register vector, coherent snapshots, reconnect, duplicate prevention.
3. Diagnostics (50 min): scenario tests and baseline comparison, no ground truth leakage.
4. Reporting (35 min): hand-calculated fixture, missing data coverage, CSV.
5. FastAPI + simple HTML/Plotly (60 min): incident evidence and report workflow.
6. Integration/docs (45 min): replay, restart persistence, screenshots and limitations. Setup 15 min. Total 340 min; timebox optional integrations separately. Target <100 ms diagnostic processing/sample on local CPU, measure rather than claim. No GPU, no internet after dependency installation. No physical control or certified safety claims.
