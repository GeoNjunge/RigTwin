# External simulation replay (v1.4)
Raw exports supplied by the user are preserved in data/modelica_exports. The 41 C mud normal and 41 C thermal fault traces are compatible; the 25 C thermal normal trace is retained but rejected when paired with the hot mud trace. Each export has 1803 rows, reduced to 1801 integer-second samples (last sample wins at duplicate event timestamps; non-grid event samples omitted). No interpolation or missing samples accepted.

Run from repository root:

    python3 launch.py --mud-csv data/modelica_exports/MudCirculation_normal.csv --thermal-csv data/modelica_exports/thermal_fault.csv --seconds 1800 --speed 20 --db data/external.db

Open http://127.0.0.1:8080. Optional --broken-at 120 injects an invalid pressure loop from second 120. Use a fresh database for an isolated demonstration. The launcher polls each published frame via real local TCP, then stores it in SQLite. Ctrl+C exits; completed replay leaves dashboard available.

Hybrid source: pressure, flows, tank, mud temperature, pump speed, ambient, motor temperature and load come from CSV; rotary speed, torque, WOB, ROP, depth and operating state come from the existing N02 Python simulator. Sensor noise is applied to all measurements, then pressure is converted through ideal 4–20 mA and ADC receiver; no live Falstad or Modelica connection, no explicit RC transient replay. This is a composite demonstration, not a coupled physical solver. Use constant drilling/load scenarios for mechanical consistency. Missing hydraulic restriction export and hot healthy thermal export remain pending. No real equipment or safety validation.
