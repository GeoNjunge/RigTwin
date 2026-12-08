"""SQLite storage. A poll and its associated sample commit atomically."""
import sqlite3
from datetime import datetime, timezone
from instrumentation.catalog import TAGS
KEYS = ['run_id','sequence','sim_seconds','operating_state','quality_mask'] + [t.key for t in TAGS]
def utc_now(): return datetime.now(timezone.utc).isoformat(timespec='milliseconds')
class Historian:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=5)
        self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA foreign_keys=ON')
        fields=', '.join(t.key+' REAL' for t in TAGS)
        self.db.executescript(f'''CREATE TABLE IF NOT EXISTS telemetry(
          run_id INTEGER NOT NULL, sequence INTEGER NOT NULL, sim_seconds INTEGER NOT NULL,
          operating_state INTEGER NOT NULL, quality_mask INTEGER NOT NULL, acquired_at TEXT NOT NULL,
          {fields}, PRIMARY KEY(run_id,sequence));
          CREATE INDEX IF NOT EXISTS telemetry_sim ON telemetry(run_id,sim_seconds);
          CREATE TABLE IF NOT EXISTS polls(id INTEGER PRIMARY KEY, acquired_at TEXT NOT NULL,
          status TEXT NOT NULL, run_id INTEGER, sequence INTEGER, detail TEXT);
          CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, acquired_at TEXT NOT NULL,
          kind TEXT NOT NULL, run_id INTEGER, sequence INTEGER, detail TEXT);''')
    def close(self): self.db.close()
    def record(self,frame=None,error=None,at=None):
        at=at or utc_now()
        with self.db:
            last=self.db.execute('SELECT * FROM polls ORDER BY id DESC LIMIT 1').fetchone()
            if frame is None:
                status='unavailable'; run=seq=None
                if last is None or last['status']!='unavailable': self._event(at,'outage_started',None,None,error)
            else:
                run,seq=frame['run_id'],frame['sequence']
                previous=self.db.execute('SELECT MAX(sequence) FROM telemetry WHERE run_id=?',(run,)).fetchone()[0]
                cursor=self.db.execute(f"INSERT INTO telemetry ({','.join(KEYS)},acquired_at) VALUES ({','.join('?' for _ in range(len(KEYS)+1))}) ON CONFLICT(run_id,sequence) DO NOTHING",[frame[k] for k in KEYS]+[at])
                status='sample' if cursor.rowcount else 'duplicate'
                if last is not None and last['status']=='unavailable': self._event(at,'outage_ended',run,seq,None)
                if previous is not None and seq>previous+1: self._event(at,'sequence_gap',run,seq,str(seq-previous-1))
            self.db.execute('INSERT INTO polls(acquired_at,status,run_id,sequence,detail) VALUES (?,?,?,?,?)',(at,status,run,seq,error))
        return status
    def _event(self,at,kind,run,seq,detail):
        self.db.execute('INSERT INTO events(acquired_at,kind,run_id,sequence,detail) VALUES (?,?,?,?,?)',(at,kind,run,seq,detail))
    def history(self,run_id,start=0,end=4294967295):
        return [dict(r) for r in self.db.execute('SELECT * FROM telemetry WHERE run_id=? AND sim_seconds BETWEEN ? AND ? ORDER BY sim_seconds,sequence',(run_id,start,end))]
    def summary(self):
        return {'runs':[dict(r) for r in self.db.execute('SELECT run_id,COUNT(*) samples,MIN(sim_seconds) first_second,MAX(sim_seconds) last_second FROM telemetry GROUP BY run_id')], 'polls':dict(self.db.execute('SELECT status,COUNT(*) FROM polls GROUP BY status').fetchall()),'events':[dict(r) for r in self.db.execute('SELECT * FROM events ORDER BY id')]}
