from dataclasses import replace

from flowcast_app.operations import forecasting, health
from flowcast_app.operations.events import DAY, HOUR, encoded, instant, stamp
from flowcast_app.operations.limits import projection, selected
from flowcast_app.operations.state import Store
from test_operational_events import config, observation
from test_operational_state import delivery


def test_actual_heartbeat_boundary_and_paused_worker_are_distinct(tmp_path):
    db = Store(tmp_path / "run.sqlite", config(), {}, "health")
    health.initialize(db)
    db.change("running")
    wall = instant("2026-12-04T00Z")
    db.db.execute("INSERT INTO runtime VALUES(1,?)", [encoded({"actual_at_utc": stamp(wall)})])
    health.check_heartbeat(db, wall + 30_000_000)
    assert db.db.execute("SELECT count(*) FROM episodes").fetchone()[0] == 0
    health.check_heartbeat(db, wall + 31_000_000)
    row = db.db.execute("SELECT * FROM episodes").fetchone()
    assert (
        row["state"] == "open"
        and row["family"] == "heartbeat"
        and row["first"] == db.info()["clock"]
    )
    db.change("paused")
    health.check_heartbeat(db, wall + 100_000_000)
    assert db.db.execute("SELECT state FROM episodes").fetchone()[0] == "open"
    db.change("running")
    db.db.execute(
        "UPDATE runtime SET payload=?", [encoded({"actual_at_utc": stamp(wall + 100_000_000)})]
    )
    health.check_heartbeat(db, wall + 101_000_000)
    health.check_heartbeat(db, wall + 102_000_000)
    assert db.db.execute("SELECT state FROM episodes").fetchone()[0] == "resolved"
    snapshot = health.snapshot(db)
    assert snapshot["simulation"] and snapshot["worker"]["actual_at_utc"]
    db.close()


def test_invalid_delivery_alert_is_immediate_at_nonhour_boundary(tmp_path):
    db = Store(tmp_path / "run.sqlite", config(), {}, "health")
    health.initialize(db)
    forecasting.initialize(db)
    o = observation()
    invalid = replace(
        delivery(o), arrival=o.start + HOUR + 60_000_000, observation=replace(o, count=-1)
    )
    db.prepare(o, [invalid])
    db.receive(invalid.arrival)
    db.checkpoint(invalid.arrival, 0)
    health.boundary(db, invalid.arrival)
    row = db.db.execute("SELECT * FROM episodes WHERE family='quality'").fetchone()
    assert row["state"] == "open" and row["first"] == invalid.arrival
    health.boundary(db, invalid.arrival)
    assert db.db.execute("SELECT count(*) FROM episodes").fetchone()[0] == 1
    assert (
        dict(db.db.execute("SELECT name,value FROM receipt_counts"))["operational:rejected_invalid"]
        == 1
    )
    db.close()


def test_storage_projection_preserves_approved_caps_and_twofold_margin():
    monthly = replace(
        config(), start=instant("2026-02-01T05Z"), end=instant("2026-03-01T05Z"), seed=6003
    )
    p = projection(monthly)
    policy = selected(monthly)
    assert p["twofold_database_bytes"] > 2 * 1024**3
    assert p["twofold_database_bytes"] >= 0.9 * policy.database
    assert p["method"] == "phase06-compact-projection-v5"
    assert p["forecast_bytes"] == 1156 * 672 * 263 * 9
    assert p["evaluation_bytes"] == 1_070_000 * 58
    assert p["twofold_database_bytes"] == 2 * sum(
        p[k]
        for k in (
            "source_bytes",
            "forecast_bytes",
            "job_bytes",
            "evaluation_bytes",
            "monitoring_allowance_bytes",
            "wal_allowance_bytes",
        )
    )
    assert projection(config())["twofold_database_bytes"] < 0.9 * selected(config()).database
    assert policy.aggregate < 24 * 1024**3 and policy.admission_free == 30 * 1024**3
    assert policy.database == 31 * 1024**3 // 4
    assert p["wal_allowance_bytes"] == 448 * 1024**2
    assert p["twofold_database_bytes"] >= 0.9 * (policy.database - 1024**3 // 4)
    assert selected(config()).database == 13 * 1024**3 // 4
    small = replace(monthly, end=monthly.start + 2 * DAY)
    assert selected(small).database == 9 * 1024**3 // 4
    assert selected(replace(small, end=small.start + HOUR)).database == 2 * 1024**3
    assert (
        projection(replace(config(), scenario="duplicates"))["twofold_database_bytes"]
        > projection(config())["twofold_database_bytes"]
    )
