"""Wall-time worker health and simulated deadline quality are separate streams."""

import json
import sqlite3
import threading
from time import monotonic

from flowcast_app.forecast import now
from flowcast_app.operations import alerts
from flowcast_app.operations.events import HOUR, digest, encoded, instant
from flowcast_app.operations.state import Store, connect
from flowcast_app.operations.statistics import threshold


def initialize(store):
    alerts.initialize(store)
    store.db.executescript("""
        CREATE TABLE IF NOT EXISTS runtime(id INTEGER PRIMARY KEY CHECK(id=1),payload
          TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS quality(clock INTEGER PRIMARY KEY,payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS blockers(code TEXT PRIMARY KEY,reason TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS health_cursor(id INTEGER PRIMARY KEY CHECK(id=1),
          high INTEGER NOT NULL);
        INSERT OR IGNORE INTO health_cursor VALUES(1,0);
        CREATE TABLE IF NOT EXISTS segments(id TEXT PRIMARY KEY,started TEXT NOT NULL,ended TEXT,
          start_clock INTEGER NOT NULL,speed INTEGER NOT NULL,state TEXT NOT NULL,result FCJSON);
    """)


class Heartbeat:
    def __init__(self, store, budgets, services, speed):
        self.path, self.budgets, self.services, self.speed = store.path, budgets, services, speed
        self.initial_clock = store.info()["clock"]
        self.started = monotonic()
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.watch, name="FlowCast heartbeat", daemon=True)
        self.supervisor = threading.Thread(
            target=self.supervise, name="FlowCast health observer", daemon=True
        )

    def start(self):
        self.thread.start()
        self.supervisor.start()

    def supervise(self):
        store = Store(self.path, verify=False)
        try:
            while not self.stop.wait(5):
                try:
                    check_heartbeat(store)
                except sqlite3.OperationalError:
                    pass
        finally:
            store.close()

    def watch(self):
        db = connect(self.path)
        try:
            while True:
                try:
                    info = db.execute("SELECT clock,state,phase FROM state").fetchone()
                    elapsed = monotonic() - self.started
                    payload = {
                        "actual_at_utc": now(),
                        "monotonic_at": monotonic(),
                        "clock": info["clock"],
                        "phase": info["phase"],
                        "state": info["state"],
                        "requested_speed": self.speed,
                        "achieved_speed": (info["clock"] - self.initial_clock) / 1e6 / elapsed
                        if elapsed > 0
                        else None,
                        "wall_seconds": elapsed,
                        "wall_backlog_seconds": max(
                            0, elapsed - (info["clock"] - self.initial_clock) / 1e6 / self.speed
                        )
                        if self.speed
                        else None,
                        "sampled_peak_rss": getattr(self.budgets, "peak_rss", None),
                        "minimum_available": getattr(self.budgets, "minimum_available", None),
                        "spill": getattr(self.budgets, "current_spill", None),
                        "resource_breach": getattr(self.budgets, "breach", None),
                        "database_bytes": self.path.stat().st_size,
                        "wal_bytes": self.path.with_name(self.path.name + "-wal").stat().st_size
                        if self.path.with_name(self.path.name + "-wal").exists()
                        else 0,
                        "cache_resident": len(self.services.registry.cache)
                        if hasattr(self.services, "registry")
                        else None,
                    }
                    db.execute(
                        (
                            "INSERT INTO runtime VALUES(1,?) ON CONFLICT(id) DO "
                            "UPDATE SET payload=excluded.payload"
                        ),
                        [encoded(payload)],
                    )
                except sqlite3.OperationalError:
                    # Writer busy is retained as a stale heartbeat, never invented as healthy.
                    pass
                if self.stop.wait(2):
                    break
        finally:
            db.close()

    def close(self):
        self.stop.set()
        if self.thread.ident is not None:
            self.thread.join()
        if self.supervisor.ident is not None:
            self.supervisor.join()


def check_heartbeat(store, actual=None):
    wall_override = actual is not None
    actual = instant(now()) if actual is None else actual
    info = store.info()
    if info["state"] != "running":
        return
    row = store.db.execute("SELECT payload FROM runtime WHERE id=1").fetchone()
    if not row:
        return
    metadata = json.loads(row[0])
    last = instant(metadata["actual_at_utc"])
    age = (
        (actual - last) / 1e6
        if wall_override or "monotonic_at" not in metadata
        else monotonic() - metadata["monotonic_at"]
    )
    alerts.observe(
        store,
        digest("heartbeat-condition-v1", [store.logical_run]),
        "heartbeat",
        info["clock"],
        2 if age > 30 else 0,
        "heartbeat:" + str(actual),
        observation_time=actual,
    )


def boundary(store, clock):
    last = store.db.execute("SELECT high FROM health_cursor WHERE id=1").fetchone()[0]
    invalid = store.db.execute(
        "SELECT id FROM deliveries WHERE seq>? AND arrival<=? "
        "AND disposition IN ('rejected_invalid','quarantined_conflict') LIMIT 1",
        [last, clock],
    ).fetchone()
    if invalid or clock % HOUR == 0:
        alerts.observe(
            store,
            digest("operational-condition-v1", [store.logical_run, "quality"]),
            "quality",
            clock,
            2 if invalid else 0,
            invalid[0] if invalid else str(clock),
        )
    high = store.db.execute(
        "SELECT coalesce(max(seq),?) FROM deliveries WHERE seq>? AND arrival<=?",
        [last, last, clock],
    ).fetchone()[0]
    store.db.execute("UPDATE health_cursor SET high=? WHERE id=1", [high])
    if clock % HOUR:
        return
    source = clock - 3 * HOUR
    if store.config.start <= source < store.config.end:
        expected = store.db.execute(
            "SELECT count(*) FROM expected WHERE start=?", [source]
        ).fetchone()[0]
        received = store.db.execute(
            (
                "SELECT count(*) FROM accepted a JOIN deliveries d ON "
                "d.seq=a.seq WHERE a.start=? AND d.arrival<=?"
            ),
            [source, clock],
        ).fetchone()[0]
        overdue = expected - received
        payload = {
            "source": source,
            "expected": expected,
            "received": received,
            "overdue": overdue,
            "fraction": overdue / expected if expected else None,
        }
        store.db.execute("INSERT OR IGNORE INTO quality VALUES(?,?)", [clock, encoded(payload)])
        key = digest("operational-condition-v1", [store.logical_run, "delivery"])
        alerts.observe(
            store, key, "delivery", clock, threshold("delivery", payload["fraction"]), str(clock)
        )
    jobs = store.db.execute(
        (
            "SELECT j.id,j.state,j.horizon,s.origin FROM jobs j "
            "JOIN snapshots s ON j.snapshot=s.id WHERE s.origin=?"
        ),
        [clock - HOUR],
    ).fetchall()
    for job in jobs:
        outputs = {}
        for row in store.db.execute(
            "SELECT model,payload FROM predictions WHERE job=?", [job["id"]]
        ):
            value = json.loads(row["payload"])
            failed = (
                value.get("prediction_status") == "failed"
                or value.get("failure_code") == "operational_job_exception"
            )
            outputs[row["model"]] = outputs.get(row["model"], False) or failed
        for model, failed in outputs.items():
            alerts.observe(
                store,
                digest("inference-condition-v1", [store.logical_run, model, job["horizon"]]),
                "inference",
                clock,
                2 if failed else 0,
                job["id"],
            )
        meta = store.db.execute("SELECT computation FROM jobs WHERE id=?", [job["id"]]).fetchone()[
            0
        ]
        seconds = json.loads(meta).get("operational_compute_seconds") if meta else None
        alerts.observe(
            store,
            digest("latency-condition-v1", [store.logical_run, job["horizon"]]),
            "inference",
            clock,
            None if seconds is None else 2 if seconds > 60 else 0,
            job["id"],
        )
    alerts.expire(store, clock)


def snapshot(store):
    tables = {r[0] for r in store.db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
    result = {"simulation": True, "mode": "operational_simulation", "read_only": store.read_only}
    if "runtime" in tables:
        row = store.db.execute("SELECT payload FROM runtime WHERE id=1").fetchone()
        result["worker"] = json.loads(row[0]) if row else None
    result["counts"] = {
        name: store.db.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0]
        for name in ("expected", "accepted", "predictions", "outcomes", "snapshots", "jobs")
        if name in tables
    }
    result["deliveries"] = [
        dict(r)
        for r in store.db.execute(
            "SELECT disposition,count(*) AS count FROM deliveries GROUP BY disposition"
        )
    ]
    result["jobs"] = (
        [
            dict(r)
            for r in store.db.execute("SELECT state,count(*) AS count FROM jobs GROUP BY state")
        ]
        if "jobs" in tables
        else []
    )
    result["database_bytes"] = store.path.stat().st_size
    result["wal_bytes"] = (
        store.path.with_name(store.path.name + "-wal").stat().st_size
        if store.path.with_name(store.path.name + "-wal").exists()
        else 0
    )
    result["latest_quality"] = (
        json.loads(
            store.db.execute("SELECT payload FROM quality ORDER BY clock DESC LIMIT 1").fetchone()[
                0
            ]
        )
        if "quality" in tables and store.db.execute("SELECT 1 FROM quality LIMIT 1").fetchone()
        else None
    )
    return result
