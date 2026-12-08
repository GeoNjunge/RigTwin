# Diagnostics walkthrough

The detector receives measured frames only. The benchmark alone knows scenario labels. No external dependencies.

## Model and rules
`analytics/diagnostics.py` validates each required measurement against its quality bit and finite numeric value. The thermal observer advances the expected temperature each second by `(ambient + 20*load_pct/100 - expected)/600`. This approximates the healthy motor's thermal inertia, unlike an instantaneous steady-state comparison. It starts from the healthy equilibrium at simulation second zero; on later starts or gaps it initializes from the measured motor temperature, which can hide pre-existing faults. Thermal residual enters at absolute 8 C and clears below 5 C. Hydraulic expected pressure is `.16*exp(-.015*(mud_c-35))*flow**2`; only stable flow windows and drilling state qualify. Entry uses max(10 bar,15% expected); exit max(6 bar,9%). Circulation uses inlet minus outlet, entry above 1 L/s absolute and exit below .5. This is not yet corroborated with tank inventory. Frozen pressure requires a 12-sample exact constant pressure window and changing flow. A stationary frozen sensor may not be detected. Invalid sensor quality is tracked independently.

`analytics/incidents.py` requires five consecutive bad samples to open an episode and five consecutive clear samples to close it. Intermediate residuals do not clear active episodes. Gaps and unavailable evidence terminate active episodes as unknown, not recovered. Evidence is captured at detection. The offline analyzer reconstructs episodes from ordered historian rows; it does not persist incident acknowledgments or run continuously. Communication events remain in the historian. The CLI prints JSON for later reporting.

## Evaluation
`benchmark.py` compares a naive 60 C threshold with the contextual thermal detector on six 1800-second synthetic scenarios using the same seeded measurements. Episode-level classification counts whether any thermal incident occurred per scenario. Four normal scenarios: baseline 1 false positive, contextual 0. Two cooling faults: both detected by both detectors. Contextual detection at second 689 for both, or 629 seconds after injection at second 60. This is slow because of thermal inertia and the chosen residual threshold; the earlier 10-second target from fault onset is not met. The baseline flags the hot fault scenario even before injection, so its positive classification is not evidence of timely fault detection. No real-world performance claim is justified. The detector uses the same nominal model family as the simulator, so model mismatch and field calibration remain untested. Thresholds are illustrative, not safety limits. Never suppress independent equipment protections.

## Reading order
1. Read `valid` and `Diagnostics.evaluate` to see quality gating and residual calculation.
2. Read `IncidentTracker.update` to understand persistence, hysteresis and unknown state.
3. Run `python3 benchmark.py` and inspect `data/diagnostic_benchmark.json`.
4. Run `python3 -m unittest discover -s tests -v`.
5. Collect a run with the previous release's server and collector, query the run ID, then run `diagnose.py`.
