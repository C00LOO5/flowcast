"""Measured overnight storage policy; memory and concurrency are unchanged."""

from dataclasses import dataclass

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
    # Conditional authority is recorded in ADR029. Small runs retain the2GiB DB cap.
    return Storage(
        "phase06-overnight-storage-v1",
        7 * GIB if config.end - config.start > 48 * HOUR else 2 * GIB,
        20 * GIB,
        30 * GIB if config.end - config.start > 48 * HOUR else 20 * GIB,
        20 * GIB,
    )


def projection(config):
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
    # R04 heartbeat observed125,907,232 live WAL bytes during bootstrap ingestion.
    # Budget128MiB before applying the unchanged twofold margin.
    wal = 128 * 1024**2
    if config.scenario == "duplicates":
        source *= 1.1
    return {
        "method": "phase06-compact-projection-v2",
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
