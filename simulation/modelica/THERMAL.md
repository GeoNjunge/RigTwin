# Motor cooling experiment
Paste MotorCooling.mo into OpenModelica Playground with the Modelica Standard Library available. Simulate MotorCooling from 0 to 1800 seconds, interval 1 s, tolerance 1e-6. Change scenario (1–4) and repeat. Plot motor_c, expected_c, residual_c, heat_rejected_w and energy_balance_w separately by units. The default is hot degraded. The diagram uses connected thermal ports; heat source and conductance are prescribed signals. This is a lumped thermal model, not an electrical motor or airflow CFD model.

Heat balance: C*dT/dt = rated_heat*load - G*cooling_fraction*(T-Ta). Initial temperature is healthy equilibrium. At 60 s scenarios 3/4 halve conductance, representing hypothetical cooling degradation, not measured dust effects. Healthy rise is 20 K; degraded equilibrium rise is 40 K. After degradation the time constant is 1200 s. The independent healthy reference assumes constant ambient and load. No sensor noise is included here; existing RigTwin instrumentation remains separate.

Expected final temperatures: 45, 61, 60.31, 76.31 °C for scenarios 1–4. energy_balance_w should be near zero. thermal_reference.csv is analytical, not OpenModelica output. Export time and named variables if the playground supports CSV export; keep each scenario separate. No live adapter yet. Do not use these temperatures as equipment safety limits.

Troubleshooting: load the Modelica Standard Library if missing; if the browser cannot render diagram annotations, use text simulation. Compiler not available in authoring environment, so compilation is pending user verification.
