# Equipment telemetry visualization

The equipment viewer reads the existing historian via `/api/runs` and `/api/live` once per second. It supports run selection and projected polygon picking. Missing measurements are displayed as unavailable. Repeated sequences stop animation after three polls; a completed hosted replay is not a live equipment connection.

Geometry is refreshed at 8 Hz. Pump, shaft and flow markers are illustrative animations driven by recorded measurements; they are not mechanical position estimates. Motor load is an activity proxy, not shaft speed. Tank surface height is scaled to the simulator's 60 m³ capacity. Well depth is displayed numerically, not geometrically scaled. No actuator commands or safety controls are exposed. Browser rendering and interaction require manual acceptance testing.
