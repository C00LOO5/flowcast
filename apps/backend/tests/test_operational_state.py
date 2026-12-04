import json
import sqlite3
from dataclasses import replace

import pytest
from flowcast_app.errors import AppError
from flowcast_app.operations.events import DAY, HOUR, Delivery, digest
from flowcast_app.operations.state import Store, Workspace, transaction
from test_operational_events import config, observation


@pytest.fixture
def store(tmp_path):
    db = Store(tmp_path / "run.sqlite", config(), {"source": "fixed"}, "test")
    yield db
    db.close()


def delivery(o, delay=0, identity=None, bootstrap=False):
    return Delivery(
        o,
        o.start + HOUR + delay,
        identity or digest("delivery", [o.source_id, delay]),
        o.checksum,
        bootstrap,
    )


def test_real_sqlite_durability_rollbacks_commands_and_recovery(store):
    assert store.db.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    assert store.db.execute("PRAGMA synchronous").fetchone()[0] == 2
    assert store.db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    store.change("paused")
    revision = store.info()["revision"]
    result = store.command("start", revision, "start")
    assert store.command("start", revision, "start") == result
    for args in [
        ("start", revision, "stop"),
        ("stale", revision, "pause"),
        ("wrong", result["revision"], "start"),
    ]:
        with pytest.raises(AppError):
            store.command(*args)
    o = observation()
    store.prepare(o, [delivery(o)])
    with pytest.raises(RuntimeError), transaction(store.db):
        store.ingest(delivery(o))
        raise RuntimeError("crash before commit")
    assert store.db.execute("SELECT count(*) FROM deliveries").fetchone()[0] == 0
    store.receive(o.start + HOUR)
    assert store.db.execute("SELECT count(*) FROM accepted").fetchone()[0] == 1
    store.recover()
    assert store.info()["state"] == "paused"
    store.checkpoint(store.config.start + HOUR, 2)
    with pytest.raises(ValueError):
        store.checkpoint(store.config.start, 0)
    store.command("stop", store.info()["revision"], "stop")
    store.recover()
    assert store.info()["state"] == "stopped"


@pytest.mark.parametrize(
    "delay,expected",
    [
        (0, "applied"),
        (DAY, "applied"),
        (DAY + 1, "valid_outcome_only"),
        (7 * DAY, "valid_outcome_only"),
        (7 * DAY + 1, "valid_beyond_outcome_deadline"),
    ],
)
def test_inclusive_history_and_outcome_deadlines(store, delay, expected):
    o = observation()
    d = delivery(o, delay)
    store.prepare(o, [d])
    store.receive(d.arrival)
    assert store.db.execute("SELECT disposition FROM deliveries").fetchone()[0] == expected
    assert store.db.execute("SELECT history FROM deliveries").fetchone()[0] == (
        expected == "applied"
    )


def test_duplicate_conflict_invalid_conservation_and_overdue(store):
    o = observation()
    d = delivery(o)
    store.prepare(o, [d])
    store.receive(d.arrival)
    with transaction(store.db):
        assert store.ingest(d) == "applied"
        assert store.ingest(replace(d, identity="second")) == "identical_duplicate"
        assert (
            store.ingest(replace(d, identity="conflict", observation=replace(o, count=8)))
            == "quarantined_conflict"
        )
    assert (
        store.db.execute("SELECT attempts FROM deliveries WHERE id=?", [d.identity]).fetchone()[0]
        == 2
    )
    with pytest.raises(ValueError), transaction(store.db):
        store.ingest(replace(d, observation=replace(o, count=10)))
    missing = replace(
        observation(zone=1),
        start=o.start + HOUR,
        local=__import__("flowcast_app.operations.events", fromlist=["calendar"]).calendar(
            o.start + HOUR
        )[0],
    )
    invalid = replace(delivery(missing), observation=replace(missing, count=-1))
    store.prepare(missing, [invalid])
    store.receive(missing.start + 3 * HOUR)
    assert (
        store.db.execute(
            "SELECT overdue FROM expected WHERE source=?", [missing.source_id]
        ).fetchone()[0]
        == 1
    )
    counts = dict(
        store.db.execute("SELECT disposition,count(*) FROM deliveries GROUP BY disposition")
    )
    assert counts == {
        "applied": 1,
        "identical_duplicate": 1,
        "quarantined_conflict": 1,
        "rejected_invalid": 1,
    }
    assert sum(counts.values()) == store.db.execute("SELECT count(*) FROM deliveries").fetchone()[0]
    with transaction(store.db):
        assert store.ingest(delivery(missing, 2 * HOUR)) == "applied"
    assert store.db.execute("SELECT count(*) FROM accepted").fetchone()[0] == 2


def test_missing_schema_integrity_and_backup(store, tmp_path):
    with pytest.raises(ValueError):
        Store(tmp_path / "absent.sqlite")
    with pytest.raises(ValueError):
        store.backup(tmp_path / "blocked.sqlite")
    store.change("paused")
    manifest = store.backup(tmp_path / "backup.sqlite")
    assert manifest["parent"]["state"] == "paused"
    with pytest.raises(FileExistsError):
        store.backup(tmp_path / "backup.sqlite")
    restored = Store(tmp_path / "backup.sqlite")
    restored.validate(full=True)
    restored.close()
    assert json.loads((tmp_path / "backup.json").read_text())["sha256"] == manifest["sha256"]
    store.db.execute("UPDATE state SET schema='bad'")
    with pytest.raises(ValueError):
        store.validate()


def test_workspace_lock_index_ownership_and_disabled_reservations(tmp_path):
    with Workspace(tmp_path) as host:
        with pytest.raises(AppError):
            Workspace(tmp_path)
        first = host.create(config(), {})
        second = host.create(config(), {})
        first.change("paused")
        second.change("paused")
        host.activate(first.info()["run"])
        with pytest.raises(AppError):
            host.activate(second.info()["run"])
        first.change("completed")
        host.activate(second.info()["run"])
        run = second.info()["run"]
        second.change("running")
        second.close()
        reopened = host.open(run)
        assert reopened.info()["state"] == "paused"
        reopened.close()
        with pytest.raises(ValueError):
            host.open("unknown")
        for n in range(62):
            host.db.execute("INSERT INTO runs VALUES(?,0)", [str(n)])
        with pytest.raises(ValueError):
            host.create(config(), {})
        first.close()
    with Workspace(tmp_path):
        pass


def test_foreign_key_actual_enforcement(store):
    with pytest.raises(sqlite3.IntegrityError), transaction(store.db):
        store.db.execute("INSERT INTO accepted VALUES('bad',99,0,1)")


def test_incomplete_initialization_and_validated_restore(tmp_path, store):
    store.recover()
    assert store.info()["state"] == "failed"
    store.change("paused")
    backup = tmp_path / "restore.sqlite"
    manifest = store.backup(backup)
    with Workspace(tmp_path / "host") as host:
        restored = host.restore(backup)
        assert restored.info()["state"] == "paused"
        assert restored.info()["run"] != manifest["parent"]["run"]
        assert (
            restored.db.execute("SELECT backup_hash FROM recovery").fetchone()[0]
            == manifest["sha256"]
        )
        restored.close()
        backup.write_bytes(b"corrupt")
        with pytest.raises(ValueError):
            host.restore(backup)


def test_index_is_shared_safely_between_application_worker_threads(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    with Workspace(tmp_path) as host:
        barrier = Barrier(2)

        def contender():
            barrier.wait()
            db = host.create(config(), {})
            db.change("paused")
            run = db.info()["run"]
            db.close()
            try:
                host.activate(run)
                return True
            except AppError as exc:
                assert exc.code == "active_run_conflict"
                return False

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda n: contender(), range(2)))
        assert sorted(results) == [False, True]
