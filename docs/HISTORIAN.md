# Industrial historian

## Architecture
Simulator → sensor bank → PLC → Modbus TCP → Client → collector → SQLite. The collector never reads simulation truth or scenario labels. The database is independent of the transport.

## Code walkthrough
- `historian/collector.py`: validates each decoded measurement against its quality bit. Transport and malformed data errors become unavailable polls; database errors propagate rather than masquerading as network failures.
- `historian/database.py`: owns schema, transactions, historical queries and events. WAL allows concurrent readers. A composite primary key `(run_id, sequence)` makes repeated reads idempotent across collector restarts. A poll and its sample/events commit together. Invalid readings are SQL NULL, never fabricated zeroes.
- `collect.py`: polls on a monotonic clock, with one new TCP connection per attempt through the existing client. A timeout may extend the interval; no overlapping requests.
- `query_history.py`: summary or run-specific inclusive simulation-time range, with optional CSV export.

## Data model
`telemetry`: one row per unique sample, 14 sensor columns, quality mask, operating state, simulation seconds, run ID, sequence and UTC acquisition timestamp. `polls`: every acquisition attempt, including duplicate and unavailable status. `events`: outage_started, outage_ended and sequence_gap. Sequence gaps count skipped samples between observed sequences, not necessarily network losses (accelerated simulation or polling phase can cause gaps). No backfill is available from the snapshot-only PLC.

## Exercise
Start `python3 serve.py --scenario F06 --seconds 100` and in another terminal run `python3 collect.py --samples 100`. Run `python3 query_history.py` to find a run ID and events. Substitute the ID in `python3 query_history.py --run-id 123 --start 50 --end 85 --csv data/incident.csv`. Stop and restart the collector against the same server to see duplicate protection. Use F07 to inspect NULL ambient measurements. Do not interpret a missing sample as zero flow.

## Limitations
Single collector per database and one source stream; outage events reflect observed poll transitions, not exact outage boundaries. A collector shutdown is not itself a detected outage. Repeated snapshots are logged as duplicates, not automatically classified as stale sensors. No sequence wrap handling, retention policy or production security. A 32-bit run ID can collide. CSV export currently writes only nonempty results. Diagnostics and reports are future releases. All data synthetic.

## Validation
Run `python3 -m unittest discover -s tests -v`. Seven new tests cover persistence, duplicate handling, run identity, invalid values, gaps, outage transitions and actual TCP recovery. See TEST_RESULTS_v04.txt.
