# Incident playback

The equipment viewer uses the existing historian and diagnostic episode API. Select a recorded run and an incident, then review its detection evidence and scrub the incident window (30 seconds of available context on either side). Playback advances four simulated seconds per real second. Missing seconds remain unavailable. Return to latest resumes polling.

Red geometry identifies investigation candidates during detected episodes: motor for thermal, pump and transmitter for hydraulic, pump and tank for circulation, transmitter for frozen pressure. Invalid sensor episodes have no generic equipment mapping. Red does not establish a root cause or indicate a certified safety alarm. Unknown episode endings are not recoveries. The evidence panel shows detection-time evidence, not a recalculated diagnosis at each playback position.

The hosted demonstration uses synthetic recorded data. No control commands are issued.
