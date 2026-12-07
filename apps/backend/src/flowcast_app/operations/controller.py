"""One managed local worker, lightweight readers and authenticated snapshot cursors."""

import base64
import hmac
import json
import secrets
import sqlite3
import threading
from functools import wraps
from time import time

from flowcast_app.config import safe_path
from flowcast_app.errors import AppError
from flowcast_app.operations import alerts
from flowcast_app.operations.control import control
from flowcast_app.operations.events import HOUR, digest, encoded, instant, stamp
from flowcast_app.operations.runner import Runner
from flowcast_app.operations.state import LEGACY_SCHEMA, SCHEMA, Store, transaction


def reader(path):
    db = sqlite3.connect(
        path.resolve().as_uri() + "?mode=ro",
        uri=True,
        detect_types=sqlite3.PARSE_DECLTYPES,
        timeout=1,
    )
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA query_only=ON")
    return db


class Cursors:
    def __init__(self):
        self.key = secrets.token_bytes(32)
        self.live = {}
        self.lock = threading.Lock()

    def freeze(self, query, run, revision, upper, cursor, clock=None):
        query = digest("page-query-v1", [query, run])
        with self.lock:
            self.live = {k: v for k, v in self.live.items() if v["expires"] > time()}
            if cursor:
                try:
                    raw = base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4))
                    body, signature = raw[:-32], raw[-32:]
                    state = json.loads(body)
                    if state["nonce"] not in self.live:
                        raise AppError(409, "cursor_expired", "Cursor expired or host restarted.")
                    if not hmac.compare_digest(signature, hmac.digest(self.key, body, "sha256")):
                        raise ValueError()
                    if state["nonce"] not in self.live or state["expires"] <= time():
                        raise AppError(409, "cursor_expired", "Cursor expired or host restarted.")
                    if state["query"] != query:
                        raise ValueError()
                    return state
                except AppError:
                    raise
                except (ValueError, KeyError, TypeError):
                    raise AppError(422, "invalid_cursor", "Cursor/query mismatch.") from None
            if len(self.live) >= 32:
                raise AppError(429, "cursor_capacity", "Close or let earlier snapshots expire.")
            state = {
                "nonce": secrets.token_hex(16),
                "query": query,
                "revision": revision,
                "upper": upper,
                "last": None,
                "clock": clock,
                "expires": time() + 600,
            }
            self.live[state["nonce"]] = state
            return state

    def token(self, state, last):
        raw = encoded({**state, "last": last}).encode()
        return (
            base64.urlsafe_b64encode(raw + hmac.digest(self.key, raw, "sha256"))
            .decode()
            .rstrip("=")
        )


def bounded_read(method):
    @wraps(method)
    def wrapped(self, *args, **kwargs):
        if not self.metadata.acquire(blocking=False):
            raise AppError(429, "read_capacity", "Operational metadata readers are busy.")
        try:
            return method(self, *args, **kwargs)
        finally:
            self.metadata.release()

    return wrapped


class Controller:
    def __init__(self, services):
        self.services = services
        self.host = services.operations_workspace
        self.lock = threading.RLock()
        self.worker = None
        self.shutdown = threading.Event()
        self.active = None
        self.cursors = Cursors()
        self.closed = False
        self.metadata = threading.BoundedSemaphore(services.settings.read_concurrency)
        with self.host.lock:
            self.host.db.execute(
                "CREATE TABLE IF NOT EXISTS creations(id TEXT PRIMARY "
                "KEY,hash TEXT NOT NULL,run TEXT,error TEXT)"
            )

    def path(self, run):
        if not 1 <= len(run) <= 128 or any(
            c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in run
        ):
            raise AppError(422, "invalid_run", "Invalid run identity.")
        with self.host.lock:
            row = self.host.db.execute("SELECT ready FROM runs WHERE id=?", [run]).fetchone()
        if not row or not row[0]:
            raise AppError(404, "run_not_found", "Unknown/incomplete run.")
        return safe_path(self.host.root, run + "/run.sqlite")

    @bounded_read
    def descriptor(self, run):
        path = self.path(run)
        db = reader(path)
        try:
            row = dict(db.execute("SELECT * FROM state").fetchone())
            if row["schema"] not in (SCHEMA, LEGACY_SCHEMA):
                raise AppError(503, "invalid_schema", "Unsupported operational schema.")
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
            summary = {
                "simulation": True,
                "read_only": row["schema"] == LEGACY_SCHEMA,
                "database_bytes": path.stat().st_size,
                "wal_bytes": path.with_name(path.name + "-wal").stat().st_size
                if path.with_name(path.name + "-wal").exists()
                else 0,
            }
            summary["logical_run_id"] = row["run"]
            if "recovery" in tables:
                parent = db.execute(
                    "SELECT parent_run FROM recovery ORDER BY rowid LIMIT 1"
                ).fetchone()
                if parent:
                    summary["logical_run_id"] = parent[0]
            for name in ("runtime", "quality"):
                if name in tables:
                    query = (
                        "SELECT payload FROM "
                        + name
                        + (" ORDER BY clock DESC LIMIT 1" if name == "quality" else " WHERE id=1")
                    )
                    data = db.execute(query).fetchone()
                    summary[name] = json.loads(data[0]) if data else None
            for name in ("storage_policy", "monitor_protocol"):
                if name in tables:
                    query = "SELECT payload FROM " + name + " WHERE id=1"
                    if name == "storage_policy" and "storage_policy_revisions" in tables:
                        query = (
                            "SELECT payload FROM storage_policy_revisions ORDER BY id DESC LIMIT 1"
                        )
                    metadata = db.execute(query).fetchone()
                    if metadata is None and name == "storage_policy":
                        metadata = db.execute(
                            "SELECT payload FROM storage_policy WHERE id=1"
                        ).fetchone()
                    summary[name] = json.loads(metadata[0]) if metadata else None
            summary["counts"] = {
                name: db.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0]
                for name in ("expected", "accepted", "predictions", "jobs", "outcomes")
                if name in tables
            }
            if "episodes" in tables:
                summary["alerts"] = [
                    dict(r)
                    for r in db.execute(
                        "SELECT state,count(*) AS count FROM episodes GROUP BY state"
                    )
                ]
            if "receipt_counts" in tables:
                summary["receipt_counts"] = dict(
                    db.execute("SELECT name,value FROM receipt_counts")
                )
            if "segments" in tables:
                summary["segments"] = [
                    {
                        "started": r["started"],
                        "ended": r["ended"],
                        "state": r["state"],
                        "speed": r["speed"],
                        "result": json.loads(r["result"]) if r["result"] else None,
                    }
                    for r in db.execute("SELECT * FROM segments ORDER BY rowid DESC LIMIT 3")
                ]
            if "jobs" in tables:
                summary["job_timeline"] = []
                for j in db.execute(
                    "SELECT j.id,j.state,j.horizon,j.computation,s.origin FROM jobs j "
                    "JOIN snapshots s ON j.snapshot=s.id ORDER BY s.origin DESC,j.horizon LIMIT 8"
                ):
                    meta = json.loads(j["computation"]) if j["computation"] else {}
                    summary["job_timeline"].append(
                        {
                            "identity": j["id"],
                            "origin": j["origin"],
                            "horizon": j["horizon"],
                            "state": j["state"],
                            "compute_seconds": meta.get("operational_compute_seconds"),
                            "actual_started": meta.get("computation_started_at_utc"),
                            "actual_ended": meta.get("computation_completed_at_utc"),
                        }
                    )
            return {
                "run_id": run,
                "state": row["state"],
                "reason": row["reason"],
                "state_revision": row["revision"],
                "simulated_now_utc": stamp(row["clock"]),
                "phase": row["phase"],
                "configuration": json.loads(row["config"]),
                "provenance": json.loads(row["anchors"]),
                "summary": summary,
            }
        finally:
            db.close()

    def listing(self, q):
        with self.host.lock:
            ids = [
                r[0]
                for r in self.host.db.execute(
                    "SELECT id FROM runs WHERE ready=1 ORDER BY rowid DESC LIMIT 64"
                )
            ]
        result = [self.descriptor(run) for run in ids]
        result = [r for r in result if q.status is None or r["state"] == q.status][: q.limit]
        for r in result:
            r["summary"] = {
                k: v
                for k, v in r["summary"].items()
                if k in ("read_only", "database_bytes", "counts")
            }
            r["provenance"] = {k: v for k, v in r["provenance"].items() if k == "catalog"}
        return result

    def create(self, body):
        logical = body.model_dump()
        logical.pop("creation_id")
        body_hash = digest("run-creation-v1", logical)
        with self.lock, self.host.lock:
            if self.closed:
                raise AppError(503, "host_stopping", "Host is stopping.")
            previous = self.host.db.execute(
                "SELECT * FROM creations WHERE id=?", [body.creation_id]
            ).fetchone()
            if previous:
                if previous["hash"] != body_hash:
                    raise AppError(409, "command_conflict", "Creation ID reused.")
                if previous["run"]:
                    return self.descriptor(previous["run"])
                raise AppError(
                    503,
                    "creation_incomplete",
                    "Disabled creation reservation; inspect retained evidence.",
                )
            if self.worker and self.worker.is_alive():
                raise AppError(429, "capacity_exceeded", "Simulation is active.")
            if self.host.db.execute("SELECT count(*) FROM creations").fetchone()[0] >= 64:
                raise AppError(
                    409, "run_index_full", "Creation ledger full; no automatic deletion."
                )
            self.host.db.execute(
                "INSERT INTO creations(id,hash) VALUES(?,?)", [body.creation_id, body_hash]
            )
        try:
            runner = Runner(self.services)
            store = runner.create(body.configuration())
            try:
                run = store.info()["run"]
            finally:
                store.close()
                runner.budgets.close()
            with self.host.lock:
                self.host.db.execute(
                    "UPDATE creations SET run=? WHERE id=?", [run, body.creation_id]
                )
            return self.descriptor(run)
        except Exception as exc:
            with self.host.lock:
                self.host.db.execute(
                    "UPDATE creations SET error=? WHERE id=?",
                    [type(exc).__name__, body.creation_id],
                )
            raise

    def command(self, run, body):
        path = self.path(run)
        if body.action in ("pause", "stop"):
            result, _ = control(
                self.services.settings,
                run,
                body.action,
                body.command_id,
                body.expected_state_revision,
                body.speed,
            )
            return result
        with self.lock:
            if self.closed:
                raise AppError(503, "host_stopping", "Host is stopping.")
            store = Store(path)
            try:
                if store.read_only:
                    raise AppError(
                        409, "legacy_read_only", "Accepted legacy evidence is read-only."
                    )
                prior = store.db.execute(
                    "SELECT * FROM commands WHERE id=?", [body.command_id]
                ).fetchone()
                if prior:
                    return store.command(
                        body.command_id, body.expected_state_revision, body.action, speed=body.speed
                    )
                store.command_target(body.expected_state_revision, body.action)
                if self.worker and self.worker.is_alive():
                    raise AppError(409, "active_run_conflict", "A simulation worker is active.")
                runner = Runner(self.services)
                runner.configure_storage(store)
                runner.budgets.check(store, resume=True)
                if (
                    store.db.execute("SELECT 1 FROM sqlite_schema WHERE name='blockers'").fetchone()
                    and store.db.execute("SELECT 1 FROM blockers LIMIT 1").fetchone()
                ):
                    raise AppError(
                        503, "integrity_blocked", "Verified restore required before resume."
                    )
                ready = threading.Event()
                committed = False
                worker = None

                def execute_committed():
                    ready.wait()
                    if committed:
                        self.execute(runner, path, body.speed, body.action == "step")

                try:
                    # Keep both changes rollbackable on rejection or worker-start failure.
                    # The worker must not read/run until both local commits have succeeded.
                    with self.host.lock, transaction(self.host.db), transaction(store.db):
                        if self.host.decision_busy:
                            raise AppError(
                                429, "capacity_exceeded", "A decision computation is active."
                            )
                        result = store.command(
                            body.command_id,
                            body.expected_state_revision,
                            body.action,
                            speed=body.speed,
                        )
                        self.host.activate(run)
                        worker = threading.Thread(
                            target=execute_committed, name="FlowCast simulation", daemon=False
                        )
                        worker.start()
                    self.worker = worker
                    self.active = run
                    committed = True
                finally:
                    ready.set()
                    if not committed and worker is not None and worker.is_alive():
                        worker.join()
            finally:
                store.close()
            return result

    def execute(self, runner, path, speed, step):
        store = Store(path, verify=False)
        try:
            runner.run(store, speed, step, stop=self.shutdown.is_set)
        except (AppError, RuntimeError, ValueError, OSError) as exc:
            if store.info()["state"] not in ("paused", "failed", "stopped", "completed"):
                store.change(
                    "paused"
                    if isinstance(exc, RuntimeError)
                    or isinstance(exc, AppError)
                    and exc.status == 429
                    else "failed",
                    type(exc).__name__,
                )
        except Exception:
            if store.info()["state"] != "failed":
                store.change("failed", "unexpected_worker_error")
        finally:
            store.close()

    @bounded_read
    def page(self, run, q, family):
        path = self.path(run)
        db = reader(path)
        try:
            info = dict(db.execute("SELECT * FROM state").fetchone())
            query = q.model_dump(exclude={"cursor"})
            parameters = []
            if family == "predictions":
                models, horizons = q.selected()
                start, end = instant(q.origin_start_utc), instant(q.origin_end_utc)
                if start % HOUR or end % HOUR or not 0 < end - start <= 744 * HOUR:
                    raise ValueError("Bounded exact-hour span required")
                where = (
                    "origin>=? AND origin<? AND model IN ("
                    + ",".join("?" for _ in models + (["U01"] if q.include_uncertainty else []))
                    + ") AND horizon IN ("
                    + ",".join("?" for _ in horizons)
                    + ")"
                )
                parameters = [
                    start,
                    end,
                    *models,
                    *(["U01"] if q.include_uncertainty else []),
                    *horizons,
                ]
                if q.zone_id is not None:
                    where += " AND zone=?"
                    parameters.append(q.zone_id)
                table = "predictions"
                sort = "origin,horizon,model,zone,kind"
                columns = "rowid AS sequence,id AS identity,payload"
                last_columns = "(origin,horizon,model,zone,kind)"
            elif family == "metrics":
                start, end = instant(q.window_end_start_utc), instant(q.window_end_end_utc)
                if not 0 < end - start <= 744 * HOUR or q.horizon not in (1, 3, 6, 24):
                    raise ValueError("Bounded monitor selection required")
                table = "monitor_evidence"
                sort = "seq"
                columns = "seq AS sequence,identity,payload"
                last_columns = "seq"
                where = (
                    "end>=? AND end<? AND family=? AND sentinel=? AND "
                    "model=? AND horizon=? AND cohort=?"
                )
                parameters = [start, end, q.family, q.sentinel, q.model, q.horizon, q.cohort]
            else:
                table = "transitions"
                sort = "seq"
                columns = "seq AS sequence,cast(episode AS TEXT) AS identity,payload"
                columns += ",action,actual,simulated"
                last_columns = "seq"
                where = "seq>?"
                parameters = [q.after_sequence]
                if q.status:
                    where += " AND json_extract(payload,'$.episode.state')=?"
                    parameters.append(q.status)
                if q.family:
                    where += " AND json_extract(payload,'$.episode.family')=?"
                    parameters.append(q.family)
            exists = db.execute("SELECT 1 FROM sqlite_schema WHERE name=?", [table]).fetchone()
            if not exists:
                return [], {"row_count": 0, "next_cursor": None}
            sequence = "rowid" if table == "predictions" else "seq"
            upper = db.execute(f"SELECT coalesce(max({sequence}),0) FROM {table}").fetchone()[0]
            state = self.cursors.freeze(
                query, run, info["revision"], upper, q.cursor, info["clock"]
            )
            where += f" AND {sequence}<=?"
            parameters.append(state["upper"])
            if family == "metrics" and q.revision == "latest":
                where += (
                    " AND revision=(SELECT max(m.revision) FROM "
                    "monitor_evidence m WHERE "
                    "m.identity=monitor_evidence.identity AND m.seq<=?)"
                )
                parameters.append(state["upper"])
            elif family == "metrics" and q.revision != "all":
                where += " AND seq=?"
                parameters.append(int(q.revision))
            if family == "alerts" and not q.history:
                where += (
                    " AND seq=(SELECT max(t.seq) FROM transitions t WHERE "
                    "t.episode=transitions.episode AND t.seq<=?)"
                )
                parameters.append(state["upper"])
            count = db.execute(
                f"SELECT count(*) FROM {table} WHERE " + where, parameters
            ).fetchone()[0]
            if count > 50000:
                raise AppError(422, "query_population_exceeded", "Select at most50000 rows.")
            if state["last"] is not None:
                where += f" AND {last_columns}>" + (
                    "(" + ",".join("?" for _ in state["last"]) + ")"
                    if isinstance(state["last"], list)
                    else "?"
                )
                parameters.extend(
                    state["last"] if isinstance(state["last"], list) else [state["last"]]
                )
            extra = "," + sort if family == "predictions" else ""
            rows = db.execute(
                f"SELECT {columns}{extra} FROM {table} WHERE "
                + where
                + f" ORDER BY {sort} LIMIT ?",
                parameters + [q.limit + 1],
            ).fetchall()
            more = len(rows) > q.limit
            rows = rows[: q.limit]
            last = (
                [rows[-1][k] for k in sort.split(",")]
                if rows and family == "predictions"
                else rows[-1]["sequence"]
                if rows
                else None
            )
            data = [
                {
                    "sequence": r["sequence"],
                    "identity": r["identity"],
                    "payload": json.loads(r["payload"]),
                }
                for r in rows
            ]
            if family == "alerts":
                for item, row in zip(data, rows, strict=True):
                    item["payload"]["transition"] = {
                        "action": row["action"],
                        "actual_at_utc": row["actual"],
                        "simulated_at_utc": stamp(row["simulated"]),
                    }
            if family == "metrics":
                for item in data:
                    item["payload"]["metrics"] = [
                        r
                        for r in item["payload"].get("metrics", [])
                        if r.get("scoring") == q.scoring and r.get("aggregation") == q.aggregation
                    ]
            if not more and q.cursor is None:
                with self.cursors.lock:
                    self.cursors.live.pop(state["nonce"], None)
            return data, {
                "row_count": len(data),
                "snapshot_id": state["nonce"],
                "next_cursor": self.cursors.token(state, last) if more else None,
                "state_revision": state["revision"],
                "simulated_now_utc": stamp(state["clock"]),
            }
        finally:
            db.close()

    def human(self, run, episode, body, action):
        store = Store(self.path(run), verify=False)
        try:
            if store.read_only:
                raise AppError(409, "legacy_read_only", "Accepted legacy evidence is read-only.")
            return alerts.human(
                store,
                episode,
                body.command_id,
                body.expected_alert_revision,
                action,
                body.note,
                store.info()["clock"],
                instant(body.expires_at_simulated_utc) if action == "suppress" else None,
            )
        finally:
            store.close()

    def close(self):
        with self.lock:
            self.closed = True
            self.shutdown.set()
        if self.worker:
            self.worker.join()
