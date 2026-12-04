"""Prospective protocol030 continuation; immutable birth configuration stays authoritative."""

import json

from flowcast_app.operations.events import DAY, HOUR, digest, encoded, instant
from flowcast_app.operations.limits import projection
from flowcast_app.operations.state import transaction

VERSION = "phase06-bounded-continuation-v1"
PROTOCOL = "phase06-resource-constrained-v1"
PRIMARY_END = instant("2026-02-15T05Z")
HARD_STOP = instant("2026-02-16T00Z")
FINAL_END = instant("2026-02-09T00Z")


def definition(store):
    cfg = store.config
    if (
        cfg.start != instant("2026-02-01T05Z")
        or cfg.end != instant("2026-03-01T05Z")
        or cfg.version != "full-2025"
        or cfg.horizons != (1, 3, 6, 24)
        or not cfg.uncertainty
        or cfg.seed != 6003
        or cfg.scenario != "none"
    ):
        raise ValueError("Protocol030 primary configuration mismatch")
    return {
        "version": VERSION,
        "protocol": PROTOCOL,
        "original_configuration": cfg.identity,
        "logical_run": store.logical_run,
        "primary_end": PRIMARY_END,
        "hard_stop": HARD_STOP,
        "final_window_end": FINAL_END,
        "maximum_origins": (HARD_STOP - cfg.start) // HOUR,
    }


def load(store):
    if not store.db.execute(
        "SELECT 1 FROM sqlite_schema WHERE name='bounded_execution_v1'"
    ).fetchone():
        return None
    row = store.db.execute(
        "SELECT payload,checksum FROM bounded_execution_v1 WHERE id=1"
    ).fetchone()
    if not row:
        raise ValueError("Missing bounded execution contract")
    body = json.loads(row[0])
    if body != definition(store) or digest(VERSION, body) != row[1]:
        raise ValueError("Bounded execution contract integrity mismatch")
    info = store.info()
    if info["clock"] > HARD_STOP or (info["clock"] == HARD_STOP and info["phase"] > 3):
        raise ValueError("Bounded execution checkpoint exceeds admitted scope")
    return body


def install(store):
    if store.read_only or store.info()["state"] != "paused":
        raise ValueError("Bounded contract requires a validated quiescent paused run")
    body = definition(store)
    if store.info()["clock"] > HARD_STOP or (
        store.info()["clock"] == HARD_STOP and store.info()["phase"] > 3
    ):
        raise ValueError("Cannot install a retrospective execution cutoff")
    old = load(store)
    if old is not None:
        return old
    if store.db.execute("SELECT 1 FROM jobs WHERE state='computing' LIMIT 1").fetchone():
        raise ValueError("Unfinished computation requires normal recovery first")
    with transaction(store.db):
        store.db.execute(
            "CREATE TABLE bounded_execution_v1(id INTEGER PRIMARY KEY CHECK(id=1),"
            "payload TEXT NOT NULL,checksum TEXT NOT NULL)"
        )
        store.db.execute(
            "INSERT INTO bounded_execution_v1 VALUES(1,?,?)", [encoded(body), digest(VERSION, body)]
        )
    return body


def estimate(store):
    scope = load(store)
    if scope is None:
        return projection(store.config)
    result = projection(store.config)
    original = result["twofold_database_bytes"]
    original_forecast = result["forecast_bytes"]
    maximum = scope["maximum_origins"] * 263 * 9
    published = store.db.execute("SELECT count(*) FROM predictions").fetchone()[0]
    if published > maximum:
        raise ValueError("Published population exceeds admitted continuation")
    result["forecast_bytes"] = maximum * 1156
    result["twofold_database_bytes"] -= 2 * (original_forecast - result["forecast_bytes"])
    # Also account for actual retained allocation and all unspent allowances. This
    # check never pretends that the already prepared full source inventory is shorter.
    prepared = store.db.execute("SELECT count(*) FROM expected").fetchone()[0]
    accepted = store.db.execute("SELECT count(*) FROM accepted").fetchone()[0]
    observed = 2 * (
        store.path.stat().st_size
        + (maximum - published) * 1156
        + max(0, prepared - accepted) * 2048
        + result["monitoring_allowance_bytes"]
        + result["evaluation_bytes"]
        + result["wal_allowance_bytes"]
    )
    result["method"] = VERSION
    result["full_birth_projection_bytes"] = original
    result["component_projection_bytes"] = result["twofold_database_bytes"]
    result["observed_allocation_projection_bytes"] = observed
    result["twofold_database_bytes"] = max(result["twofold_database_bytes"], observed)
    result["scope_identity"] = digest(VERSION, scope)
    result["maximum_origins"] = scope["maximum_origins"]
    return result


def finalize(runner, store, scope, scales):
    """Finish only due existing windows; leave the unissued original boundary at phase3."""
    from flowcast_app.operations import evaluation

    current = store.info()["clock"]
    if current != scope["hard_stop"] or store.info()["phase"] != 3:
        raise ValueError("Invalid bounded finalization boundary")
    for row in store.db.execute(
        "SELECT DISTINCT start,end FROM windows WHERE final=0 AND end+?<=?",
        [7 * DAY, current],
    ).fetchall():
        with runner.services.resources.admit(heavy=True):
            evaluation.window(store, row["start"], row["end"], current, scales)
    if getattr(runner, "monitor", None):
        ends = store.db.execute(
            "SELECT DISTINCT end FROM monitor_evidence WHERE final=0 AND end+?<=?",
            [7 * DAY, current],
        ).fetchall()
        for row in ends:
            with runner.services.resources.admit(heavy=True):
                runner.monitor.evaluate(store, row[0], current, primary=False)
    runner.budgets.check(store)
    store.change("paused", "bounded_scope_complete")
