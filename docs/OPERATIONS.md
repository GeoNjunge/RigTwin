# Operational cycle analysis

CYCLE is a synthetic 30-minute exercise at 41°C. It includes preparation, pump ramp-up, circulation, two drilling periods, two pipe connections and shutdown. Durations are illustrative, not measured at Lokichar. The simulator does not model pipe handling mechanics or actual well-control procedures.

Modbus input register 28 retains states 0–3 and adds 4 (circulation) and 5 (connection). Samples describe the preceding integration interval; analytics attribute each consecutive one-second interval to its ending sample. Gaps are unknown. A connection counts as complete only when bounded by observed non-connection states. No planned/unplanned downtime classification is inferred.

Hosted run 3 contains the cycle. Local command: `python3 launch.py --scenario CYCLE --seconds 1800 --speed 3`. The cycle uses the Python physical plant, not the external Modelica CSV replay. Existing runs remain compatible. The API `/api/operations?run=3` returns durations and observed segments.

Expected full-run durations: idle 90 s, startup 60 s, circulation 270 s, drilling 1020 s, connection 300 s, shutdown 60 s. Nominal physical depth gain 3.4 m. Two connections average 150 s. Drilling utilization 56.67%. These are synthetic exercise results.
