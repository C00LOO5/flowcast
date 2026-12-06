"""Original-boundary snapshots and thin adapters over accepted frozen inference."""

import json
from time import perf_counter
from uuid import uuid4

import numpy as np
import pandas as pd

from flowcast.forecasting.data import Panel
from flowcast_app.contracts import ForecastRequest
from flowcast_app.forecast import Forecasts, now, point, uncertainty
from flowcast_app.operations.codec import pack
from flowcast_app.operations.events import HOUR, calendar, digest, encoded, stamp
from flowcast_app.operations.state import transaction


def initialize(store):
    store.db.executescript("""
        CREATE TABLE IF NOT EXISTS snapshots(id TEXT PRIMARY KEY,origin INTEGER UNIQUE NOT NULL,
          cutoff INTEGER NOT NULL,digest TEXT NOT NULL,provenance TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,snapshot TEXT NOT NULL
          REFERENCES snapshots(id),horizon INTEGER NOT NULL,state TEXT NOT NULL,
          result_hash TEXT,computation TEXT,UNIQUE(snapshot,horizon));
        CREATE TABLE IF NOT EXISTS attempts(id TEXT PRIMARY KEY,job TEXT NOT NULL
          REFERENCES jobs(id),started TEXT NOT NULL,ended TEXT,status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS predictions(id TEXT PRIMARY KEY,job TEXT NOT NULL
          REFERENCES jobs(id),origin INTEGER NOT NULL,target INTEGER NOT NULL,
          horizon INTEGER NOT NULL,zone INTEGER NOT NULL,model TEXT NOT NULL,kind TEXT NOT NULL,
          payload FCJSON NOT NULL,UNIQUE(origin,horizon,zone,model,kind));
        CREATE INDEX IF NOT EXISTS predictions_target ON predictions(target,zone);
    """)


def project(store, origin, cutoff, geography):
    start = max(store.config.start - 672 * HOUR, origin - 671 * HOUR)
    times = pd.date_range(stamp(start), stamp(origin), freq="h")
    values = np.full((len(times), 263), np.nan)
    coverage = np.zeros(values.shape, dtype=bool)
    ambiguous = np.repeat(
        np.array([calendar(int(t.value // 1000))[1] for t in times])[:, None], 263, axis=1
    )
    rows = store.db.execute(
        "SELECT d.*,e.checksum AS original_checksum FROM accepted a "
        "JOIN deliveries d ON a.seq=d.seq JOIN expected e ON e.source=a.source "
        "WHERE a.start>=? AND a.start<=? AND d.seq<=? AND d.arrival<=? AND d.history=1 "
        "ORDER BY a.start,a.zone",
        [start, origin, cutoff, origin + HOUR],
    )
    for row in rows:
        o = json.loads(row["payload"])
        if (
            digest("payload-v1", o) != row["checksum"]
            or row["checksum"] != row["original_checksum"]
        ):
            raise ValueError("Immutable payload evidence corrupted")
        i, z = (row["start"] - start) // HOUR, row["zone"] - 1
        coverage[i, z] = o["coverage"]
        if o["available"]:
            values[i, z] = o["count"]
    available = coverage & ~ambiguous
    if not np.array_equal(np.isfinite(values), available):
        raise ValueError("Effective count/mask mismatch")
    normalized = {
        "times": [stamp(int(t.value // 1000)) for t in times],
        "values": [[int(v) if np.isfinite(v) else None for v in row] for row in values],
        "coverage": coverage.tolist(),
        "ambiguous": ambiguous.tolist(),
    }
    checksum = digest("operational-effective-panel-v1", normalized)
    panel = Panel(
        times,
        times.tz_convert("America/New_York").tz_localize(None),
        np.arange(1, 264, dtype=np.int32),
        values,
        available,
        coverage,
        ambiguous,
        "baseline",
        {"snapshot_digest": checksum, "ledger_cutoff": cutoff},
        geography,
    )
    return panel, checksum


def seal(store, origin, geography):
    old = store.db.execute("SELECT * FROM snapshots WHERE origin=?", [origin]).fetchone()
    cutoff = (
        old["cutoff"]
        if old
        else store.db.execute("SELECT coalesce(max(seq),0) FROM deliveries").fetchone()[0]
    )
    panel, checksum = project(store, origin, cutoff, geography)
    if old:
        if checksum != old["digest"]:
            raise ValueError("Original snapshot reconstruction mismatch")
        return old["id"], panel
    provenance = {
        "schema": "operational-effective-panel-v1",
        "boundary": origin + HOUR,
        "cutoff": cutoff,
        "anchors": json.loads(store.info()["anchors"]),
        "configuration": store.config.identity,
    }
    identity = digest("snapshot-v1", [origin, cutoff, checksum, provenance])
    with transaction(store.db):
        store.db.execute(
            "INSERT INTO snapshots VALUES(?,?,?,?,?)",
            [identity, origin, cutoff, checksum, encoded(provenance)],
        )
        store.db.executemany(
            "INSERT INTO jobs(id,snapshot,horizon,state) VALUES(?,?,?,'reserved')",
            [(digest("job-v1", [identity, h]), identity, h) for h in store.config.horizons],
        )
    return identity, panel


class History:
    def __init__(self, panel, origin, snapshot):
        self.panel, self.origin, self.snapshot = panel, origin, snapshot

    def history(self, origin, full=False):
        if origin != pd.Timestamp(stamp(self.origin)) or full:
            raise ValueError("Snapshot origin mismatch or unsupported statistical state")
        return self.panel, [self.snapshot]


class FrozenForecasts:
    def __init__(self, services):
        self.services = services
        self.geography = services.observations.geography

    def compute(self, config, origin, horizon, panel, snapshot):
        request = ForecastRequest(
            origin_utc=stamp(origin),
            model_version=config.version,
            model_ids=["ML03", "B05"],
            horizons=[horizon],
            zones={"all": True},
            include_uncertainty=config.uncertainty and horizon == 1,
        )
        service = Forecasts(
            self.services.catalog, self.services.registry, History(panel, origin, snapshot)
        )
        return service.compute(request)


def failed_result(store, job):
    anchors = json.loads(store.info()["anchors"])
    cfg = store.config
    rows = []
    for model in ("ML03", "B05"):
        identity = f"{cfg.version}-{model}-h{job['horizon']:02}"
        for zone in range(1, 264):
            row = point(
                {
                    "zone_id": zone,
                    "origin_utc": stamp(job["origin"]),
                    "horizon_hours": job["horizon"],
                    "native_prediction": None,
                    "prediction": None,
                    "native_prediction_available": False,
                    "prediction_available": False,
                    "fallback_used": False,
                    "prediction_status": "failed",
                    "failure_code": "operational_job_exception",
                },
                model,
                cfg.version,
                anchors.get(identity),
                identity if model == "ML03" else "statistics-" + cfg.version,
            )
            row["metadata_unavailable_reason"] = "operational_job_exception"
            rows.append(row)
    intervals = []
    if cfg.uncertainty and job["horizon"] == 1:
        identities = [f"{cfg.version}-U01-q{q}" for q in (10, 50, 90)]
        for zone in range(1, 264):
            raw = {
                f"{kind}_q{q}": np.nan
                for kind in ("raw", "constrained", "final")
                for q in (10, 50, 90)
            }
            row = uncertainty(
                {
                    **raw,
                    "zone_id": zone,
                    "origin_utc": stamp(job["origin"]),
                    "interval_available": False,
                    "raw_crossing": False,
                    "raw_crossing_magnitude": np.nan,
                },
                cfg.version,
                identities,
                [anchors.get(k) for k in identities],
                identities[0],
            )
            row["failure_code"] = "operational_job_exception"
            intervals.append(row)
    return {"points": rows, "uncertainty": intervals}


def verify_publication(store, job):
    rows = [
        tuple(r)
        for r in store.db.execute(
            "SELECT id,job,origin,target,horizon,zone,model,kind,payload "
            "FROM predictions WHERE job=? ORDER BY CASE model WHEN 'ML03' THEN 0 "
            "WHEN 'B05' THEN 1 ELSE 2 END,zone",
            [job["id"]],
        )
    ]
    if digest("prediction-population-v1", rows) != job["result_hash"]:
        raise ValueError("Published prediction evidence corrupted")


def execute(store, engine, snapshot, panel, fault=lambda stage: None):
    rows = store.db.execute(
        "SELECT j.*,s.origin FROM jobs j JOIN snapshots s ON s.id=j.snapshot "
        "WHERE j.snapshot=? ORDER BY j.horizon",
        [snapshot],
    ).fetchall()
    for job in rows:
        if job["state"] in ("completed", "failed"):
            verify_publication(store, job)
            continue
        attempt = uuid4().hex
        with transaction(store.db):
            store.db.execute(
                "UPDATE attempts SET ended=?,status='interrupted' WHERE job=? AND ended IS NULL",
                [now(), job["id"]],
            )
            store.db.execute(
                "INSERT INTO attempts VALUES(?,?,?,NULL,'computing')", [attempt, job["id"], now()]
            )
            store.db.execute("UPDATE jobs SET state='computing' WHERE id=?", [job["id"]])
        fault("before_compute")
        started = perf_counter()
        computation_started = now()
        failed = False
        try:
            data, meta = engine.compute(
                store.config, job["origin"], job["horizon"], panel, snapshot
            )
        except (RuntimeError, FloatingPointError) as exc:
            failed = True
            data = failed_result(store, job)
            meta = {
                "computation_started_at_utc": computation_started,
                "computation_completed_at_utc": now(),
                "failure_code": "operational_job_exception",
                "exception_type": type(exc).__name__,
                "diagnostic_message": str(exc)[:500],
            }
        meta["operational_compute_seconds"] = perf_counter() - started
        failed = failed or any(r.get("prediction_status") == "failed" for r in data["points"])
        population = []
        for kind, name in [("point", "points"), ("interval", "uncertainty")]:
            for row in data[name]:
                key = [job["origin"], job["horizon"], row["zone_id"], row["model_id"], kind]
                payload = {**row, "snapshot_id": snapshot}
                population.append(
                    (
                        digest("prediction-v1", key),
                        job["id"],
                        job["origin"],
                        job["origin"] + job["horizon"] * HOUR,
                        job["horizon"],
                        row["zone_id"],
                        row["model_id"],
                        kind,
                        encoded(payload),
                    )
                )
        expected = 263 * (2 + int(store.config.uncertainty and job["horizon"] == 1))
        keys = {(z, m, "point") for m in ("ML03", "B05") for z in range(1, 264)}
        if store.config.uncertainty and job["horizon"] == 1:
            keys |= {(z, "U01", "interval") for z in range(1, 264)}
        if len(population) != expected or {(p[5], p[6], p[7]) for p in population} != keys:
            raise ValueError("Incomplete/duplicate job output population")
        fault("before_publish")
        with transaction(store.db):
            store.db.executemany(
                "INSERT INTO predictions VALUES(?,?,?,?,?,?,?,?,?)",
                [(*p[:-1], pack(p[-1])) for p in population],
            )
            fault("inside_publish")
            store.db.execute(
                "UPDATE jobs SET state=?,result_hash=?,computation=? WHERE id=?",
                [
                    "failed" if failed else "completed",
                    digest("prediction-population-v1", population),
                    encoded(meta),
                    job["id"],
                ],
            )
            store.db.execute(
                "UPDATE attempts SET ended=?,status=? WHERE id=?",
                [now(), "failed" if failed else "completed", attempt],
            )
        fault("after_publish")
