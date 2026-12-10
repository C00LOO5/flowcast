"""Local SQLite durability, workspace ownership and immutable delivery evidence."""

import hashlib
import json
import os
import sqlite3
from contextlib import contextmanager, nullcontext
from dataclasses import asdict
from datetime import UTC, datetime
from functools import wraps
from pathlib import Path
from threading import RLock
from uuid import uuid4

from flowcast_app.config import safe_path
from flowcast_app.errors import AppError
from flowcast_app.operations.codec import pack
from flowcast_app.operations.events import DAY, HOUR, Configuration, Observation, digest, encoded

SCHEMA = "phase06-state-v2"
LEGACY_SCHEMA = "phase06-state-v1"


def file_hash(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def connect(path, *, shared=False):
    db = sqlite3.connect(
        path,
        timeout=1,
        isolation_level=None,
        check_same_thread=not shared,
        detect_types=sqlite3.PARSE_DECLTYPES,
    )
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=FULL")
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=1000")
    return db


@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield db
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise


def serialized_index(method):
    @wraps(method)
    def call(self, *args, **kwargs):
        with self.lock:
            return method(self, *args, **kwargs)

    return call


class Workspace:
    """Held OS lock, shared by application hosts and headless hosts; never stolen."""

    def __init__(self, workspace):
        self.lock = RLock()
        self.decision_busy = False
        self.root = safe_path(workspace, "data/operations/phase06")
        self.root.mkdir(parents=True, exist_ok=True)
        self.handle = (self.root / "host.lock").open("a+b")
        self.handle.seek(0, 2)
        if self.handle.tell() == 0:
            self.handle.write(b"0")
            self.handle.flush()
        self.handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(self.handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            self.handle.close()
            raise AppError(409, "workspace_owned", "Another host owns this workspace.") from exc
        self.db = connect(self.root / "index.sqlite", shared=True)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY,ready INTEGER NOT NULL)"
        )
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS active(id INTEGER PRIMARY KEY CHECK(id=1),run TEXT)"
        )
        self.db.execute("INSERT OR IGNORE INTO active VALUES(1,NULL)")

    @serialized_index
    def create(self, config, anchors):
        run = uuid4().hex
        with transaction(self.db):
            if self.db.execute("SELECT count(*) FROM runs").fetchone()[0] >= 64:
                raise ValueError("Run index full; no automatic deletion")
            self.db.execute("INSERT INTO runs VALUES(?,0)", [run])
        path = self.root / run
        path.mkdir(exist_ok=False)
        store = Store(path / "run.sqlite", config, anchors, run)
        self.db.execute("UPDATE runs SET ready=1 WHERE id=?", [run])
        return store

    @serialized_index
    def open(self, run):
        row = self.db.execute("SELECT ready FROM runs WHERE id=?", [run]).fetchone()
        if not row or not row[0]:
            raise ValueError("Unknown/incomplete run reservation")
        path = safe_path(self.root, run + "/run.sqlite")
        store = Store(path)
        if store.info()["state"] not in ("completed", "stopped", "failed", "paused"):
            store.recover()
        return store

    @serialized_index
    def activate(self, run):
        with nullcontext() if self.db.in_transaction else transaction(self.db):
            active = self.db.execute("SELECT run FROM active WHERE id=1").fetchone()[0]
            if active and active != run:
                # Inspect without invoking restart recovery on a live competing worker.
                other = Store(safe_path(self.root, active + "/run.sqlite"))
                terminal = other.info()["state"] in ("completed", "stopped", "failed")
                other.close()
                if not terminal:
                    raise AppError(409, "active_run_conflict", "Another run is reserved.")
            self.db.execute("UPDATE active SET run=? WHERE id=1", [run])

    @serialized_index
    def park(self, run, reason):
        """Release only a finished bounded boundary; never change scientific/run state."""
        from flowcast_app.operations import scopes

        with transaction(self.db):
            active = self.db.execute("SELECT run FROM active WHERE id=1").fetchone()[0]
            if active is None:
                return False
            if active != run:
                raise AppError(409, "active_run_conflict", "Another run owns the reservation.")
            store = Store(safe_path(self.root, run + "/run.sqlite"), verify=False)
            try:
                if store.info()["state"] != "paused":
                    raise ValueError("Only an explicitly paused quiescent run may be parked")
                scope = scopes.load(store)
                if (
                    scope is None
                    or store.info()["clock"] != scope["hard_stop"]
                    or store.info()["phase"] != 3
                    or store.info()["reason"] != "bounded_scope_complete"
                ):
                    raise ValueError("Only a completed bounded-scope boundary may be parked")
                if (
                    store.db.execute("SELECT 1 FROM sqlite_schema WHERE name='jobs'").fetchone()
                    and store.db.execute(
                        "SELECT 1 FROM jobs WHERE state IN ('reserved','computing') LIMIT 1"
                    ).fetchone()
                ):
                    raise ValueError("Unfinished jobs prevent reservation parking")
                self.db.execute(
                    "CREATE TABLE IF NOT EXISTS parking(seq INTEGER PRIMARY KEY,"
                    "run TEXT NOT NULL,actual TEXT NOT NULL,reason TEXT NOT NULL)"
                )
                self.db.execute(
                    "INSERT INTO parking(run,actual,reason) VALUES(?,?,?)",
                    [run, datetime.now(UTC).isoformat(), reason],
                )
                self.db.execute("UPDATE active SET run=NULL WHERE id=1")
                return True
            finally:
                store.close()

    @serialized_index
    def restore(self, backup):
        backup = Path(backup)
        manifest = json.loads(backup.with_suffix(".json").read_text(encoding="utf-8"))
        if manifest["schema"] != SCHEMA:
            raise ValueError("Legacy evidence is read-only; destructive migration is unsupported")
        if file_hash(backup) != manifest["sha256"]:
            raise ValueError("Backup identity mismatch")
        cfg = json.loads(manifest["parent"]["config"])
        cfg["horizons"] = tuple(cfg["horizons"])
        restored = self.create(Configuration(**cfg), json.loads(manifest["parent"]["anchors"]))
        new_run = restored.info()["run"]
        self.db.execute("UPDATE runs SET ready=0 WHERE id=?", [new_run])
        source = sqlite3.connect(backup.as_uri() + "?mode=ro", uri=True)
        try:
            source.backup(restored.db)
        finally:
            source.close()
        restored.validate(full=True)
        with transaction(restored.db):
            restored.db.execute(
                "CREATE TABLE IF NOT EXISTS recovery(parent_run TEXT,backup_hash TEXT)"
            )
            restored.db.execute(
                "INSERT INTO recovery VALUES(?,?)", [manifest["parent"]["run"], manifest["sha256"]]
            )
            restored.db.execute("UPDATE state SET run=? WHERE id=1", [new_run])
            restored.change("paused", "restored_generation")
            restored.refresh_identity()
        self.db.execute("UPDATE runs SET ready=1 WHERE id=?", [new_run])
        with transaction(self.db):
            active = self.db.execute("SELECT run FROM active WHERE id=1").fetchone()[0]
            if active == manifest["parent"]["run"]:
                parent = Store(safe_path(self.root, active + "/run.sqlite"), verify=False)
                try:
                    if parent.info()["state"] == "paused":
                        self.db.execute("UPDATE active SET run=? WHERE id=1", [new_run])
                finally:
                    parent.close()
        return restored

    @serialized_index
    def close(self):
        self.db.close()
        self.handle.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class Store:
    def __init__(self, path, config=None, anchors=None, run=None, *, verify=True):
        self.path = Path(path)
        if config is None and not self.path.is_file():
            raise ValueError("Missing operational database")
        self.read_only = False
        if config is None:
            probe = sqlite3.connect(self.path.resolve().as_uri() + "?mode=ro", uri=True)
            try:
                self.read_only = (
                    probe.execute("SELECT schema FROM state").fetchone()[0] == LEGACY_SCHEMA
                )
            finally:
                probe.close()
        if self.read_only:
            self.db = sqlite3.connect(
                self.path.resolve().as_uri() + "?mode=ro", uri=True, isolation_level=None
            )
            self.db.row_factory = sqlite3.Row
            self.db.execute("PRAGMA query_only=ON")
        else:
            self.db = connect(self.path)
        if config is not None:
            self.db.executescript("""
                CREATE TABLE state(id INTEGER PRIMARY KEY CHECK(id=1),schema TEXT NOT NULL,
                  run TEXT NOT NULL,config TEXT NOT NULL,anchors TEXT NOT NULL,state TEXT
          NOT NULL,
                  reason TEXT,revision INTEGER NOT NULL,
                  clock INTEGER NOT NULL,phase INTEGER NOT NULL);
                CREATE TABLE commands(id TEXT PRIMARY KEY,hash TEXT NOT NULL,result TEXT
          NOT NULL);
                CREATE TABLE expected(source TEXT PRIMARY KEY,start INTEGER NOT NULL,
                  zone INTEGER NOT NULL,
                  checksum TEXT NOT NULL,overdue INTEGER NOT NULL DEFAULT 0,UNIQUE(start,zone));
                CREATE TABLE schedule(id TEXT PRIMARY KEY,arrival INTEGER NOT NULL,
                  payload FCJSON NOT NULL,checksum TEXT NOT NULL,bootstrap INTEGER NOT NULL,
                  processed INTEGER NOT NULL DEFAULT 0);
                CREATE INDEX schedule_arrival ON schedule(processed,arrival,id);
                CREATE TABLE deliveries(seq INTEGER PRIMARY KEY,id TEXT UNIQUE NOT NULL,
                  source TEXT NOT NULL,start INTEGER NOT NULL,zone INTEGER NOT NULL,
                  arrival INTEGER NOT NULL,payload FCJSON NOT NULL,
                  checksum TEXT NOT NULL,disposition TEXT NOT NULL,bootstrap INTEGER NOT NULL,
                  history INTEGER NOT NULL,attempts INTEGER NOT NULL DEFAULT 1);
                CREATE TABLE accepted(source TEXT PRIMARY KEY,seq INTEGER UNIQUE NOT NULL
                  REFERENCES deliveries(seq),start INTEGER NOT NULL,zone INTEGER NOT NULL,
                  UNIQUE(start,zone));
                CREATE INDEX accepted_time ON accepted(start,zone);
                """)
            self.db.execute(
                "INSERT INTO state VALUES(1,?,?,?,?,?,?,?,?,?)",
                [
                    SCHEMA,
                    run,
                    encoded(asdict(config)),
                    encoded(anchors),
                    "initializing",
                    None,
                    0,
                    config.start,
                    0,
                ],
            )
        self.validate(lightweight=not verify)
        # Supports pending/rejected outcome lookup without scanning the warm ledger per key.
        if not self.read_only and verify:
            self.db.execute(
                "CREATE INDEX IF NOT EXISTS deliveries_target ON deliveries(start,zone,arrival)"
            )
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS receipt_counts("
                "name TEXT PRIMARY KEY,value INTEGER NOT NULL)"
            )
        cfg = json.loads(self.info()["config"])
        cfg["horizons"] = tuple(cfg["horizons"])
        self.config = Configuration(**cfg)
        self.refresh_identity()

    def refresh_identity(self):
        self.logical_run = self.info()["run"]
        if self.db.execute("SELECT 1 FROM sqlite_schema WHERE name='recovery'").fetchone():
            row = self.db.execute(
                "SELECT parent_run FROM recovery ORDER BY rowid LIMIT 1"
            ).fetchone()
            if row:
                self.logical_run = row[0]

    def validate(self, full=False, lightweight=False):
        if self.info()["schema"] not in (SCHEMA, LEGACY_SCHEMA):
            raise ValueError("Unsupported operational schema")
        if lightweight:
            return
        if (
            self.db.execute("PRAGMA integrity_check" if full else "PRAGMA quick_check").fetchone()[
                0
            ]
            != "ok"
        ):
            raise ValueError("Database integrity failure; preserve DB and WAL")
        if self.db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Foreign-key failure")
        if self.info()["schema"] not in (SCHEMA, LEGACY_SCHEMA):
            raise ValueError("Unsupported operational schema")

    def info(self):
        return dict(self.db.execute("SELECT * FROM state WHERE id=1").fetchone())

    def change(self, state, reason=None):
        self.db.execute(
            "UPDATE state SET state=?,reason=?,revision=revision+1 WHERE id=1", [state, reason]
        )

    def command_target(self, revision, action):
        """Validate without mutation; command repeats this check under its write transaction."""
        state = self.info()
        if state["revision"] != revision:
            raise AppError(409, "state_conflict", "Stale state revision.")
        allowed = {
            ("paused", "start"): "running",
            ("paused", "resume"): "running",
            ("paused", "step"): "running",
            ("running", "pause"): "pausing",
            ("running", "stop"): "stopping",
            ("paused", "stop"): "stopping",
        }
        target = allowed.get((state["state"], action))
        if not target:
            raise AppError(409, "state_conflict", "Invalid state transition.")
        return target

    def command(self, identity, revision, action, *, speed=None):
        body = digest(
            "command-v1",
            [revision, action] if speed is None else [revision, action, {"speed": speed}],
        )
        with nullcontext() if self.db.in_transaction else transaction(self.db):
            old = self.db.execute("SELECT * FROM commands WHERE id=?", [identity]).fetchone()
            if old:
                if old["hash"] != body:
                    raise AppError(409, "command_conflict", "Command identity reused.")
                return json.loads(old["result"])
            target = self.command_target(revision, action)
            self.change(target, action)
            result = self.info()
            if speed is not None:
                result["requested_speed"] = speed
            self.db.execute("INSERT INTO commands VALUES(?,?,?)", [identity, body, encoded(result)])
            return result

    def recover(self):
        with transaction(self.db):
            old = self.info()["state"]
            target = (
                "failed" if old == "initializing" else "stopped" if old == "stopping" else "paused"
            )
            self.change(target, "recovered")
            if self.db.execute("SELECT 1 FROM sqlite_master WHERE name='jobs'").fetchone():
                self.db.execute(
                    "UPDATE attempts SET ended=?,status='interrupted' WHERE ended IS NULL",
                    [datetime.now(UTC).isoformat()],
                )
                self.db.execute("UPDATE jobs SET state='reserved' WHERE state='computing'")
            if self.db.execute("SELECT 1 FROM sqlite_schema WHERE name='segments'").fetchone():
                self.db.execute(
                    "UPDATE segments SET ended=?,state='interrupted',result=? WHERE ended IS NULL",
                    [
                        datetime.now(UTC).isoformat(),
                        pack(
                            encoded(
                                {
                                    "reason": "recovery_observation",
                                    "actual_completion_unavailable": True,
                                }
                            )
                        ),
                    ],
                )

    def checkpoint(self, clock, phase):
        previous = self.info()
        if (clock, phase) < (previous["clock"], previous["phase"]):
            raise ValueError("Checkpoint cannot move backwards")
        self.db.execute(
            "UPDATE state SET clock=?,phase=?,revision=revision+1 WHERE id=1", [clock, phase]
        )

    def prepare(self, observation, deliveries):
        with nullcontext(self.db) if self.db.in_transaction else transaction(self.db):
            self.db.execute(
                "INSERT INTO expected(source,start,zone,checksum) VALUES(?,?,?,?)",
                [observation.source_id, observation.start, observation.zone, observation.checksum],
            )
            self.db.executemany(
                "INSERT INTO schedule(id,arrival,payload,checksum,bootstrap) VALUES(?,?,?,?,?)",
                [
                    (
                        d.identity,
                        d.arrival,
                        pack(encoded(d.observation.payload)),
                        d.expected_checksum,
                        int(d.bootstrap),
                    )
                    for d in deliveries
                ],
            )

    def ingest(self, delivery):
        """Caller owns transaction, permitting bounded atomic batches and rollback tests."""
        o = delivery.observation
        prior = self.db.execute(
            "SELECT * FROM deliveries WHERE id=?", [delivery.identity]
        ).fetchone()
        if prior:
            if prior["checksum"] != o.checksum or prior["arrival"] != delivery.arrival:
                raise ValueError("Delivery identity payload conflict")
            self.db.execute(
                "UPDATE deliveries SET attempts=attempts+1 WHERE id=?", [delivery.identity]
            )
            return prior["disposition"]
        old = self.db.execute(
            "SELECT d.checksum FROM accepted a JOIN deliveries d ON d.seq=a.seq WHERE a.source=?",
            [o.source_id],
        ).fetchone()
        expected = self.db.execute(
            "SELECT checksum FROM expected WHERE source=?", [o.source_id]
        ).fetchone()
        valid = o.valid() and expected and expected[0] == o.checksum == delivery.expected_checksum
        if old and old[0] != o.checksum:
            disposition = "quarantined_conflict"
        elif not valid or delivery.arrival < o.start + HOUR:
            disposition = "rejected_invalid"
        elif old:
            disposition = "identical_duplicate"
        elif delivery.bootstrap or delivery.arrival <= o.start + HOUR + DAY:
            disposition = "applied"
        elif delivery.arrival <= o.start + HOUR + 7 * DAY:
            disposition = "valid_outcome_only"
        else:
            disposition = "valid_beyond_outcome_deadline"
        history = disposition == "applied"
        category = "bootstrap" if delivery.bootstrap else "operational"
        counters = [category + ":" + disposition]
        if not delivery.bootstrap and delivery.arrival > o.start + HOUR:
            counters.append("operational:delayed")
        if disposition in ("applied", "valid_outcome_only", "valid_beyond_outcome_deadline"):
            if not o.available:
                counters.append(category + ":source_unavailable")
            if o.ambiguous:
                counters.append(category + ":dst_ambiguous")
            if o.available and o.count == 0:
                counters.append(category + ":recorded_zero")
        self.db.executemany(
            "INSERT INTO receipt_counts VALUES(?,1) ON CONFLICT(name) DO UPDATE SET value=value+1",
            [(key,) for key in counters],
        )
        cursor = self.db.execute(
            "INSERT INTO deliveries(id,source,start,zone,arrival,payload,checksum,"
            "disposition,bootstrap,history) VALUES(?,?,?,?,?,?,?,?,?,?)",
            [
                delivery.identity,
                o.source_id,
                o.start,
                o.zone,
                delivery.arrival,
                pack(encoded(o.payload)),
                o.checksum,
                disposition,
                int(delivery.bootstrap),
                int(history),
            ],
        )
        if disposition in ("applied", "valid_outcome_only", "valid_beyond_outcome_deadline"):
            self.db.execute(
                "INSERT INTO accepted VALUES(?,?,?,?)",
                [o.source_id, cursor.lastrowid, o.start, o.zone],
            )
        self.db.execute("UPDATE schedule SET processed=1 WHERE id=?", [delivery.identity])
        return disposition

    def receive(self, clock):
        from flowcast_app.operations.events import Delivery

        while True:
            rows = self.db.execute(
                "SELECT * FROM schedule WHERE processed=0 AND arrival<=? "
                "ORDER BY arrival,id LIMIT 2630",
                [clock],
            ).fetchall()
            if not rows:
                break
            with transaction(self.db):
                for r in rows:
                    self.ingest(
                        Delivery(
                            Observation(**json.loads(r["payload"])),
                            r["arrival"],
                            r["id"],
                            r["checksum"],
                            bool(r["bootstrap"]),
                        )
                    )
        self.db.execute(
            "UPDATE expected SET overdue=1 WHERE start+?<=? AND source NOT IN "
            "(SELECT source FROM accepted)",
            [3 * HOUR, clock],
        )

    def backup(self, destination):
        if self.info()["state"] != "paused":
            raise ValueError("Backup requires paused quiescent state")
        if (
            self.db.execute("SELECT 1 FROM sqlite_master WHERE name='jobs'").fetchone()
            and self.db.execute("SELECT 1 FROM jobs WHERE state='computing' LIMIT 1").fetchone()
        ):
            raise ValueError("Computing job is not quiescent")
        destination = Path(destination)
        with destination.open("xb"):
            pass
        target = sqlite3.connect(destination)
        try:
            self.db.backup(target)
            if target.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Invalid backup")
        finally:
            target.close()
        manifest = {
            "schema": self.info()["schema"],
            "parent": self.info(),
            "sha256": file_hash(destination),
        }
        with destination.with_suffix(".json").open("x", encoding="utf-8") as stream:
            stream.write(encoded(manifest))
        return manifest

    def close(self):
        self.db.close()
