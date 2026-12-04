"""Measured overnight storage policy; memory and concurrency are unchanged."""

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime

from flowcast_app.operations.events import HOUR

GIB = 1024**3


@dataclass(frozen=True)
class Storage:
    identity: str = "phase06-original-storage-v1"
    database: int = 2 * GIB
    aggregate: int = 10 * GIB
    admission_free: int = 10 * GIB
    running_free: int = 10 * GIB


def selected(config):
    # Preserve the owner-approved v4 capacity policy. New measurements must reject
    # admission when necessary, never silently enlarge these accepted ceilings.
    quarter = GIB // 4
    projected = _capacity_basis(config)["twofold_database_bytes"]
    required = (projected * 10 // (9 * quarter) + 1) * quarter
    return Storage(
        "phase06-overnight-storage-v2",
        min(8 * GIB, max(2 * GIB, required)),
        20 * GIB,
        30 * GIB if config.end - config.start > 48 * HOUR else 20 * GIB,
        20 * GIB,
    )


def projection(config):
    estimate = _capacity_basis(config)
    hours = (config.end - config.start) // HOUR
    predictions = hours * 263 * (2 * len(config.horizons) + int(config.uncertainty))
    # R02 at131 origins: all prediction/outcome tables and indexes normalize to
    # 1153.80 bytes/prediction; round up. The old short sample predated outcomes_status
    # and had mostly outside-period outcomes. Keep precision, rows and indexes intact.
    estimate["forecast_bytes"] = 1156 * predictions
    # Five measured revisions allocate5,341,184 bytes; retain a rounded-up rate.
    estimate["evaluation_bytes"] = int(
        1_070_000 * 2 * (hours / 24 + 1) * estimate["additional_fault_revisions_multiplier"]
    )
    estimate["method"] = "phase06-compact-projection-v5"
    estimate["twofold_database_bytes"] = 2 * sum(
        estimate[k]
        for k in (
            "source_bytes",
            "forecast_bytes",
            "job_bytes",
            "evaluation_bytes",
            "monitoring_allowance_bytes",
            "wal_allowance_bytes",
        )
    )
    return estimate


def _capacity_basis(config):
    """Historical v4 allocation basis for accepted caps, not admission evidence."""
    hours = (config.end - config.start) // HOUR
    source_rows = (672 + hours) * 263
    predictions = hours * 263 * (2 * len(config.horizons) + int(config.uncertainty))
    # Measured 674h/4734-row compact workload, including all table/index bytes.
    source = 324132864 * source_rows / 177262
    forecast = 4874240 * predictions / 4734
    jobs = 65536 * hours / 2
    days = hours / 24
    revisions = 2 * (days + 1)
    multiplier = 4 if config.scenario != "none" else 1
    windows = 6901760 * revisions / 7 * multiplier
    monitoring = max(64 * 1024**2, 768 * 1024**2 * hours / 672) * multiplier
    # The672h bootstrap is shared by small and large runs. The R04 point sample
    # was not a peak: use the measured R02 high water403,121,432, rounded to448MiB.
    wal = 448 * 1024**2
    if config.scenario == "duplicates":
        source *= 1.1
    return {
        "method": "phase06-compact-projection-v4",
        "source_bytes": int(source),
        "forecast_bytes": int(forecast),
        "job_bytes": int(jobs),
        "evaluation_bytes": int(windows),
        "monitoring_allowance_bytes": int(monitoring),
        "wal_allowance_bytes": wal,
        "twofold_database_bytes": int(2 * (source + forecast + jobs + windows + monitoring + wal)),
        "export_and_logs_allowance_bytes": 33 * 1024**2,
        "additional_fault_revisions_multiplier": multiplier,
    }


def revise(store, budgets):
    """Explicit operator-only, append-only conditional storage readmission."""
    if store.read_only or store.info()["state"] != "paused":
        raise ValueError("Storage readmission requires a quiescent mutable paused run")
    policy, estimate = selected(store.config), projection(store.config)
    if estimate["twofold_database_bytes"] >= 0.9 * policy.database:
        raise RuntimeError("Revised projection exceeds owner-authorized storage ceiling")
    budgets.storage = policy
    budgets.check(
        projected=estimate["twofold_database_bytes"]
        + 2 * estimate["export_and_logs_allowance_bytes"],
        resume=True,
        admission=True,
    )
    budgets.check(store, resume=True)
    store.db.execute(
        "CREATE TABLE IF NOT EXISTS storage_policy_revisions("
        "id INTEGER PRIMARY KEY,payload TEXT NOT NULL)"
    )
    parent = store.db.execute(
        "SELECT coalesce(max(id),0) FROM storage_policy_revisions"
    ).fetchone()[0]
    record = {
        "actual_at_utc": datetime.now(UTC).isoformat(),
        "parent_revision": parent,
        "reason": "Explicit measured storage readmission; unchanged2x margin and approved ceilings",
        "limits": asdict(policy),
        "projection": estimate,
    }
    store.db.execute(
        "INSERT INTO storage_policy_revisions(payload) VALUES(?)",
        [json.dumps(record, sort_keys=True, allow_nan=False)],
    )
    return record


def persisted(db):
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
    if "storage_policy_revisions" in tables:
        row = db.execute(
            "SELECT payload FROM storage_policy_revisions ORDER BY id DESC LIMIT 1"
        ).fetchone()
        if row:
            return Storage(**json.loads(row[0])["limits"])
    if "storage_policy" in tables:
        row = db.execute("SELECT payload FROM storage_policy WHERE id=1").fetchone()
        if row:
            return Storage(**json.loads(row[0])["limits"])
    return Storage()
