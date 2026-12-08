# Physical model v1
Educational representative land rig; not calibrated to Amosing. Internal units: seconds, m³, L/s, bar, °C, kN, kN·m, RPM. Convert to SI for power and MSE.

Turkana county climate assessment reports 20–41°C, mean 30.5°C: https://climatefinanceken.go.ke/sites/default/files/2025-05/REVISED%20TURKANA%20COUNTY%20PARTICIPATORY%20CLIMATE%20RISK%20ASSESSMENT.pdf
Synthetic ambient cycle Ta=32+9*cos(2*pi*(local_hour-15)/24), 23–41°C. Constant 20–41°C tests also supported. Local time EAT UTC+3. Dust is represented only by reduced cooling; no personnel heat-risk model.

## State and equations
- Initial depth 1800 m; tank 40 m³, capacity 60 m³; nominal flow 25 L/s, pump speed 100 RPM (assumed). Qtarget=0.25*pump_rpm*efficiency_factor. dQ/dt=(Qtarget-Q)/2 s.
- Mud temperature Tf: dTf/dt=(Ta+8*load_fraction-Tf)/900 s. Initial Tf=35°C. Surrogate, not measured rheology.
- R=0.16*exp(-0.015*(Tf-35))*restriction_factor in bar/(L/s)^2. Pressure target R*Q²; dP/dt=(target-P)/2 s. Pressure lag is phenomenological, not a compressible hydraulic model.
- Qreturn=max(0,Q-loss_lps); dV/dt=(Qreturn-Q)/1000. Stop scenario at inventory boundary, do not silently clamp mass. No transport delay or transfers in MVP.
- Motor dTm/dt=(4000*load_fraction-200*cooling_factor*(Tm-Ta))/120000. Initialize at equilibrium. Load is independent simulated input, 0–1. Motor temperature is not a safety rating.
- Nominal rotary speed 120 RPM, WOB 80 kN, torque 8 kN·m, ROP 12 m/h, bit diameter .2159 m. In drilling state ROP=12*(rpm/120)*(wob/80)/formation_factor; torque=8*(wob/80)*formation_factor. Outside drilling ROP=0. dMD/dt=ROP/3600. MSE only for positive ROP and valid drilling data; convert WOB to N, torque to N m, ROP to m/s.
- States IDLE=0, STARTUP=1, DRILLING=2, SHUTDOWN=3. Physics step .1 s, sample every 1 simulated second. Seed RNG. Separate simulation clock and UTC acquisition clock.

## Diagnostics
Independent nominal predictor uses measured ambient, load, mud temperature and flow; never receives injected fault factors. Thermal predictor integrates nominal energy balance, rather than comparing steady state during transient operation. Pressure predictor uses same nominal lag. Invalid inputs yield UNKNOWN, not normal. No adaptive baseline learning in MVP. All coefficients fictional.
