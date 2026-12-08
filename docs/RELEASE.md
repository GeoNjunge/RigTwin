# Release v0.1
Implemented environment, hydraulics, thermal dynamics, mechanics, orchestration, scenario scheduling, CSV and nine unit tests. No third-party dependencies. Two generated traces included. Original specifications are design targets, not claims of completed features.

Deferred: virtual sensors (including spikes, bias, freeze and invalid quality), communication outages, Modbus, historian, diagnostics, false-alarm evaluation, reporting, UI, FUXA, OpenModelica. Scenario names for deferred faults are reserved and do not yet inject those faults. No physical equipment connection. All coefficients are illustrative; no actual drilling fluid calibration, pressure rating, personnel heat safety or manufacturer limits. Euler timestep is chosen for these simple time constants, not validated for real equipment. Climate reference in original spec not independently rechecked in this release.

## v0.2
Added independent virtual sensors, coherent frames, quality mask and synthetic instrument faults. See INSTRUMENTATION.md and TEST_RESULTS_v02.txt.
