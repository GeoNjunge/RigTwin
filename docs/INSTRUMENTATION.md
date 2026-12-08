# Virtual instrumentation walkthrough

Read `catalog.py`, `sensor.py`, `bank.py`, then `run_instrumented.py`. The physical simulator is unchanged. Each second its snapshot is converted into a measurement frame. The diagnostic engine will receive only that frame, never the truth or fault schedule.

## Transfer function

Measured value = physical value + Gaussian noise + k(Tambient − 25°C) + injected bias + transient spike. Noise sigma is in the sensor's engineering units. The thermal coefficient is a fictional linear surrogate, not a manufacturer calibration curve. At 41°C a pressure coefficient of 0.02 bar/K adds 0.32 bar. This models instrument drift separately from the temperature-dependent hydraulic resistance already in the physics. Do not confuse these effects or compensate twice.

`Sensor` owns its random generator and previous valid reading. Independent seeded generators make runs reproducible. A frozen instrument returns its last value without setting the invalid bit: a real instrument may continue transmitting plausible but stale values. A disconnected instrument returns None and sets its bit. CSV stores None as an empty field. Noise is intentionally not clipped; small negative readings near zero are possible and later diagnostics must use operating context. Depth noise means raw end-minus-start depth has uncertainty.

`SensorBank` owns sequence numbers and the coherent frame. The fourteen float tags follow the register map. Bit i of quality_mask marks tag i invalid. A zero mask does not prove accuracy. Sequence freshness is distinct from individual sensor freezing. Simulation seconds are not wall-clock timestamps. The collector will add UTC acquisition timestamps. Use distinct run IDs for separate runs in a shared historian.

## Exercises

1. Run N06 and compare seconds 59–61 with N01 using the same seed. Why should a one-sample spike not become a persistent advisory incident?
2. Run F05. Pressure remains identical after second 60 while pump flow changes. Why is a quality mask alone insufficient?
3. Run F07. Verify the ambient column is empty and mask is 1024. Why must thermal diagnostics report unavailable rather than normal?
4. Compare N02 and F08: hot healthy equipment versus cooling degradation. A later detector must account for load and thermal dynamics, not just temperature.

## Scope

This is a digital measurement surrogate, not an electrical 4–20 mA circuit or calibrated industrial instrument. No Modbus transport yet. F06 is reserved for transport failure. No diagnostic performance has been measured. All data and coefficients are synthetic.
