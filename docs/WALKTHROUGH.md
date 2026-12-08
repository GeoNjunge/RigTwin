# Code walkthrough
## Reading order
1. `config.py`: immutable dataclasses hold constants, commands and fault factors. Commands represent the requested operating condition; faults alter physical parameters independently.
2. `environment.py`: cosine models a synthetic daily temperature cycle, peak 41°C at 15:00 EAT and minimum 23°C at 03:00.
3. `hydraulics.py`: flow approaches pump displacement times RPM with a 2 s lag. Pressure approaches R(T)Q² with another 2 s lag. Return flow equals inlet minus effective loss. Tank volume integrates the difference in L/s divided by 1000. The model stops at inventory boundaries rather than silently destroying mass. Pressure lag is phenomenological; there is no compressible storage or transport delay.
4. `thermal.py`: heat in minus cooling out divided by thermal capacitance gives temperature change per second. At nominal load, motor equilibrium is ambient +20°C. At half cooling it becomes ambient +40°C. Mud temperature approaches ambient +8°C at nominal load, with a 900 s lag.
5. `mechanics.py`: simplified formation factor changes torque and ROP; depth integrates ROP divided by 3600. This is not a calibrated rock cutting model.
6. `engine.py`: orchestrates each subsystem in a fixed order. Each subsystem returns an immutable new state. Snapshot returns engineering-unit ground truth; it contains no fault labels. The engine does not know about Modbus, storage or UI.
7. `scenarios.py`: changes commands and physical fault factors on a schedule. Changes begin at t=60 s; first affected integer sample is t=61 s. N06/F04/F06/F07 require later layers; F05 currently changes flow only. N01–N05/N07/N08/F01–F03/F08 and DAY have physical behaviour now.
8. `run.py`: advances ten 0.1 s Euler steps per simulated second, writes CSV. This CLI uses the default timestep only.

## Euler integration
For dx/dt = f(x), x_next = x + dt*f(x). Example: at ambient 41°C, motor 61°C, load 1, cooling factor .5, net heat = 4000 - 100*(61-41) = 2000 W. Initial temperature derivative = 2000/120000 = .01667°C/s. One 0.1 s step adds .001667°C. Heating slows as cooling increases with temperature.

## Try it yourself
- Run N02 and F08 for 1800 seconds. Compare motor_c at t=0,60,600,1800. A healthy hot motor remains 61°C; a degraded one rises toward 81°C. A raw 60°C advisory would misclassify healthy operation in this synthetic example. No alarm engine exists yet.
- Run F02 for 120 s. The tank loses 0.12 m³ over 60 s at 2 L/s. Verify with CSV.
- Run N04 and F01: observe how a normal flow change differs from a resistance change. A diagnostic must account for flow and temperature, including lag.
- Run N05: observe startup and delayed pressure response. Explain why comparing against a steady-state equation immediately could be misleading.

## Extension contract
Use RigSimulator(commands=initial_commands), then step(commands, faults) and snapshot(). Snapshot keys match historian names; sensor module will add sequence, run ID, quality mask and acquisition metadata. Keep physical truth and injected fault schedule separate from measurements. Do not pass Faults into diagnostics. Sensor faults should never change the physical state.

## Interview explanation
We use a deterministic lumped-parameter simulator to create correlated process measurements and controlled test cases. We explicitly model ambient temperature and load to distinguish environmental changes from possible equipment degradation. The physical model is a test harness, not a field-validated digital twin.
