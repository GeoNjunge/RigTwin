# RigTwin — Drilling Operations Monitoring in South Lokichar, Kenya

An independent engineering case study exploring how software can help field engineers monitor drilling equipment, investigate unusual readings and prepare operational reports.

## Why I built it

While researching oil exploration in Turkana, I became interested in the GW70 land drilling rig at Amosing and the work involved in monitoring a drilling operation. My research focused on drilling fluid circulation, equipment handling, directional drilling, field measurements and the role of the drilling supervisor.

A drilling team needs to understand what is happening across several systems at once. Pressure, fluid flow, motor temperature and drilling progress are useful individually, but their relationships can tell a more useful story. A hot motor, for example, does not necessarily indicate a cooling fault on a hot afternoon in Turkana.

I wanted to explore how an IT system could bring those measurements together, reduce unnecessary diagnostic alerts and make it easier to review an incident or prepare a shift report.

## What the application does

- Displays drilling measurements, equipment operating time and historical trends in one workstation.
- Compares measured pressure and motor temperature with expected behaviour under current operating conditions.
- Identifies persistent unusual readings and preserves the evidence for later investigation.
- Generates shift summaries and downloadable reports from recorded measurements.
- Provides a rotatable 3D library of representative drilling equipment, including a derrick, mud pump, tanks, blowout preventer and Christmas tree (production wellhead equipment).

## Dashboard

The dashboard supports light and dark modes. The equipment library is accessible from its navigation bar.

![Operations dashboard — dark mode](docs/images/dashboard-dark1.png)

![Operations dashboard — dark mode](docs/images/dashboard-dark2.png)

![Operations dashboard — light mode](docs/images/dashboard-light.png)

![3D equipment library](docs/images/equipment.png)

## Case study: distinguishing a hot afternoon from a cooling fault

I modelled a motor operating at two illustrative ambient temperatures, 25°C and 41°C. The latter represents a deliberately hot operating scenario, not a measured weather record from Amosing.

Instead of treating every motor temperature above 60°C as a fault, the application estimates the expected motor temperature from the surrounding temperature, motor load and thermal response. It flags persistent deviations from that estimate for investigation.

| Synthetic test | Fixed temperature threshold | Context-aware diagnostic |
|---|---:|---:|
| Normal scenarios incorrectly flagged | 1 of 4 | 0 of 4 |
| Cooling-fault scenarios flagged | 2 of 2 | 2 of 2 |

The contextual method detected both cooling faults at simulation second 689, 629 seconds after fault injection. This delay matters: the method is intended for advisory investigation, not emergency protection. The small experiment uses synthetic data and related simulation models; it does not establish real-world accuracy or safety performance. Reproduce it with `python benchmark.py`.

## How the system works

```mermaid
flowchart LR
 A[Physical equipment simulation] --> B[Virtual sensors]
 B --> C[Modbus TCP]
 C --> D[Measurement history]
 D --> E[Diagnostics and reports]
 E --> F[Operations dashboard]
```

I used OpenModelica to model fluid circulation and motor cooling, and Falstad to explore a 4–20 mA pressure transmitter circuit. Python combines exported simulation data with virtual drilling measurements. A read-only Modbus TCP interface transfers measurements to a SQLite database. The browser interface presents the results without requiring specialist software.

The 3D equipment library uses procedural geometry. An integrated illustrative drilling pad combines the equipment, circulation routes, a shortened wellbore and a separate production well. Open the [site viewer](http://localhost:8080/digital_twin/#site) after starting the application. The geometry is not yet animated by telemetry.

## Try it

Python 3.10 or newer; no third-party Python dependencies.

For an immediately available, read-only demonstration with preloaded results:

```bash
python hosted.py
```

Open http://localhost:8080. The hosted demonstration contains a normal hot-weather run and a cooling-fault run. It imports the fault trace through the local Modbus interface before serving the dashboard.

For a live ten-minute replay of thirty simulated minutes:

```bash
python launch.py --mud-csv data/modelica_exports/MudCirculation_normal.csv --thermal-csv data/modelica_exports/thermal_fault.csv --seconds 1800 --speed 3
```

Run the tests with `python -m unittest discover -s tests -v`.

## Scope and limitations

This is an independent educational prototype inspired by the GW70 drilling operation in South Lokichar. It uses synthetic measurements, assumed equipment parameters and conceptual geometry. It is not affiliated with the operator or its contractors, does not use actual field telemetry, and is not a certified safety or equipment control system. It does not replace field engineers, existing alarms or operating procedures.

The project helped me connect software engineering with fluid mechanics, industrial instrumentation and field operations. The main lesson was that useful monitoring depends not only on collecting data, but also on understanding the physical process that produces it.

Further implementation notes are in [docs](docs/), including [deployment instructions](docs/DEPLOYMENT.md).

## Equipment telemetry

The integrated site supports recorded run selection, equipment inspection and illustrative telemetry-driven animation. See [equipment telemetry](docs/LIVE_TWIN.md).

## Incident reconstruction

The 3D viewer links detected incidents to candidate equipment and replays recorded measurements around the event. Missing samples are shown as unavailable. See [incident playback](docs/INCIDENT_PLAYBACK.md) for the diagnostic mapping and limitations.

## Operational cycle

Hosted run 3 demonstrates a compressed drilling cycle with measured-state utilization, connection durations and an operational timeline. See [operational assumptions](docs/OPERATIONS.md).
