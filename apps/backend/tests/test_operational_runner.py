import json
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from flowcast_app.config import Settings
from flowcast_app.operations.events import HOUR
from flowcast_app.operations.resources import GIB, Budgets, log_boundary, size
from flowcast_app.operations.runner import Runner
from flowcast_app.operations.state import Workspace
from flowcast_app.resources import Resources
from test_operational_events import config, observation
from test_operational_forecasting import Engine


class Source:
    def rows(self, start, end):
        for t in range(start, end, HOUR):
            yield observation(
                __import__("flowcast_app.operations.events", fromlist=["stamp"]).stamp(t), zone=1
            )


class Budget:
    def __init__(self):
        self.started = False

    def start(self):
        self.started = True

    def check(self, *args, **kwargs):
        pass

    def close(self):
        return {"fixture": True}


def runner(host):
    value = object.__new__(Runner)
    value.host = host
    value.sources = Source()
    value.engine = Engine()
    value.services = SimpleNamespace(resources=Resources(Settings(workspace=host.root)))
    value.budgets = Budget()
    value.anchors = lambda cfg: {"fixture": cfg.identity}
    value.scales = lambda version: np.ones(263)
    return value


def test_shared_runner_step_restart_drain_and_publication(tmp_path):
    with Workspace(tmp_path) as host:
        r = runner(host)
        cfg = replace(config(horizons=(1,), uncertainty=False), end=config().start + HOUR)
        db = r.create(cfg)
        assert db.info()["state"] == "paused"
        first = r.run(db, step=True)
        assert first["state"] == "paused"
        assert db.db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 526
        run = db.info()["run"]
        db.close()
        db = host.open(run)
        assert r.run(db)["state"] == "completed"
        assert db.db.execute("SELECT count(*) FROM jobs").fetchone()[0] == 1
        assert db.db.execute("SELECT count(*) FROM windows WHERE final=1").fetchone()[0] >= 1
        assert db.db.execute("SELECT count(*) FROM outcomes WHERE available=1").fetchone()[0] == 2
        with pytest.raises(ValueError):
            r.run(db)
        db.close()


def test_runner_integrity_pause_admission_and_incomplete_creation(tmp_path):
    with Workspace(tmp_path) as host:
        r = runner(host)
        with pytest.raises(RuntimeError):
            r.create(replace(config(), end=config().start + 31 * 24 * HOUR))
        cfg = replace(config(horizons=(1,), uncertainty=False), end=config().start + HOUR)
        db = r.create(cfg)
        r.anchors = lambda cfg: {"changed": True}
        with pytest.raises(ValueError):
            r.run(db)
        r.anchors = lambda cfg: {"fixture": cfg.identity}

        def fault(stage):
            if stage == "before_ingestion":
                raise RuntimeError("injected resource pause")

        with pytest.raises(RuntimeError):
            r.run(db, fault=fault)
        assert db.info()["state"] == "paused"

        def bad(stage):
            if stage == "before_ingestion":
                raise ValueError("corrupt")

        with pytest.raises(ValueError):
            r.run(db, fault=bad)
        assert db.info()["state"] == "failed"
        db.close()


def test_off_hour_arrival_and_missing_next_hour_do_not_skip_forecast(tmp_path):
    with Workspace(tmp_path) as host:
        r = runner(host)
        cfg = replace(config(horizons=(1,), uncertainty=False), end=config().start + 3 * HOUR)
        db = r.create(cfg)
        row = db.db.execute("SELECT * FROM schedule WHERE arrival=?", [cfg.start + HOUR]).fetchone()
        db.db.execute(
            "INSERT INTO schedule VALUES(?,?,?,?,?,0)",
            ["offhour", cfg.start + HOUR + 60_000_000, row["payload"], row["checksum"], 0],
        )
        db.db.execute(
            "UPDATE schedule SET arrival=? WHERE arrival=?",
            [cfg.start + 4 * HOUR, cfg.start + 2 * HOUR],
        )
        r.run(db)
        origins = [row[0] for row in db.db.execute("SELECT origin FROM snapshots ORDER BY origin")]
        assert origins == [cfg.start - HOUR, cfg.start, cfg.start + HOUR]
        db.close()


def test_budgets_measure_pause_limits_and_logs(tmp_path, monkeypatch):
    from flowcast_app.operations import resources

    monkeypatch.setattr(resources, "process_rss", lambda pid: 1 * GIB)
    monkeypatch.setattr(resources, "system_memory", lambda: 4 * GIB)
    monkeypatch.setattr(resources.shutil, "disk_usage", lambda p: SimpleNamespace(free=20 * GIB))
    b = Budgets(tmp_path, tmp_path / "spill")
    b.start()
    b.start()
    b.check(resume=True)
    assert b.close()["samples"] >= 1
    monkeypatch.setattr(resources, "process_rss", lambda pid: 7 * GIB)
    with pytest.raises(RuntimeError):
        b.check()
    monkeypatch.setattr(resources, "process_rss", lambda pid: 1 * GIB)
    b = Budgets(tmp_path, tmp_path / "spill")
    monkeypatch.setattr(resources.shutil, "disk_usage", lambda p: SimpleNamespace(free=GIB))
    with pytest.raises(RuntimeError):
        b.check()
    monkeypatch.setattr(resources.shutil, "disk_usage", lambda p: SimpleNamespace(free=20 * GIB))
    with pytest.raises(RuntimeError):
        b.check(projected=10 * GIB)
    path = tmp_path / "run.sqlite"
    path.write_text("x")
    db = SimpleNamespace(path=path)
    wal = tmp_path / "run.sqlite-wal"
    wal.write_bytes(b"wal fixture")
    with pytest.raises(RuntimeError):
        b.check(db, projected=2 * GIB)
    measured = b.close()
    assert measured["sampled_peak_database_bytes"] == 1
    assert measured["sampled_peak_wal_bytes"] == len(b"wal fixture")
    assert measured["sampled_peak_database_wal_bytes"] == 1 + len(b"wal fixture")
    log_boundary(db, {"phase": 1})
    assert size(tmp_path) > 0 and size(tmp_path / "absent") == 0
    log = tmp_path / "operation-00.jsonl"
    with log.open("r+b") as f:
        f.truncate(10 * 1024**2)
    log_boundary(db, {"phase": 2})
    assert (tmp_path / "operation-01.jsonl").exists()


def test_projection_rejection_starts_no_sampler_and_resume_restarts_sampler(tmp_path, monkeypatch):
    from flowcast_app.operations import resources

    monkeypatch.setattr(resources, "process_rss", lambda pid: GIB)
    monkeypatch.setattr(resources, "system_memory", lambda: 4 * GIB)
    monkeypatch.setattr(resources.shutil, "disk_usage", lambda p: SimpleNamespace(free=20 * GIB))
    with Workspace(tmp_path) as host:
        r = runner(host)
        r.budgets = Budgets(host.root, tmp_path / "spill", tmp_path)
        with pytest.raises(RuntimeError):
            r.create(replace(config(), end=config().start + 31 * 24 * HOUR))
        assert r.budgets.thread is None
        r.budgets.start()
        r.budgets.close()
        r.budgets.start()
        assert r.budgets.thread.is_alive()
        r.budgets.close()


def test_incomplete_initialization_retains_failure_identity_and_sampler(tmp_path):
    with Workspace(tmp_path) as host:
        r = runner(host)
        cfg = replace(config(horizons=(1,), uncertainty=False), end=config().start + HOUR)
        prepare = r._prepare

        def fail_after_commit(store, batch):
            prepare(store, batch)
            raise RuntimeError("synthetic sampler breach during preparation")

        r._prepare = fail_after_commit
        with pytest.raises(RuntimeError, match="sampler breach"):
            r.create(cfg)
        evidence = r.failed_creation
        assert evidence["prepared_rows"] == 673 and not evidence["resumable"]
        assert evidence["resources"] == {"fixture": True}
        db = host.open(evidence["run"])
        assert db.info()["state"] == "failed" and db.info()["reason"] == "initialization_incomplete"
        assert json.loads((db.path.parent / "initialization-failure.json").read_text()) == evidence
        assert db.db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 0
        db.close()


def test_cooperative_segment_stop_is_durable_without_issuing_predictions(tmp_path):
    with Workspace(tmp_path) as host:
        r = runner(host)
        cfg = replace(config(horizons=(1,), uncertainty=False), end=config().start + HOUR)
        db = r.create(cfg)
        result = r.run(db, stop=lambda: True)
        assert result["state"] == "paused" and db.info()["reason"] == "host_shutdown"
        assert db.db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 0
        segment = db.db.execute("SELECT state,ended,result FROM segments").fetchone()
        assert segment["state"] == "paused" and segment["ended"]
        assert json.loads(segment["result"])["state"] == "paused"
        db.close()


def test_storage_readmission_is_append_only_and_resume_uses_latest_policy(tmp_path, monkeypatch):
    from dataclasses import asdict

    from flowcast_app.operations import resources
    from flowcast_app.operations.events import encoded
    from flowcast_app.operations.limits import Storage, revise

    monkeypatch.setattr(resources, "process_rss", lambda pid: GIB)
    monkeypatch.setattr(resources, "system_memory", lambda: 4 * GIB)
    monkeypatch.setattr(resources.shutil, "disk_usage", lambda p: SimpleNamespace(free=40 * GIB))
    cfg = config()
    with Workspace(tmp_path) as host:
        r = runner(host)
        db = host.create(cfg, r.anchors(cfg))
        r.budgets = Budgets(host.root, tmp_path / "spill", tmp_path)
        prior = encoded(
            {"limits": asdict(Storage("synthetic_previous", 2 * GIB, 20 * GIB, 30 * GIB, 20 * GIB))}
        )
        db.db.execute("CREATE TABLE storage_policy(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)")
        db.db.execute("INSERT INTO storage_policy VALUES(1,?)", [prior])
        with pytest.raises(ValueError):
            revise(db, r.budgets)
        db.change("paused")
        with pytest.raises(RuntimeError, match="explicit storage readmission"):
            r.run(db, stop=lambda: True)
        assert db.info()["state"] == "paused"
        first = revise(db, r.budgets)
        second = revise(db, r.budgets)
        assert first["parent_revision"] == 0 and second["parent_revision"] == 1
        assert db.db.execute("SELECT payload FROM storage_policy").fetchone()[0] == prior
        assert db.db.execute("SELECT count(*) FROM storage_policy_revisions").fetchone()[0] == 2
        assert r.run(db, stop=lambda: True)["state"] == "paused"
        assert r.budgets.storage.database == 13 * GIB // 4
        backup = (host.root / "readmission.sqlite").resolve()
        r.budgets.storage = Storage()
        r.backup(db, backup)
        assert r.budgets.storage.database == 13 * GIB // 4
        from flowcast_app.operations.state import Store

        saved = Store(backup)
        assert (
            json.loads(
                saved.db.execute(
                    "SELECT payload FROM storage_policy_revisions ORDER BY id DESC LIMIT 1"
                ).fetchone()[0]
            )
            == second
        )
        saved.close()
        db.close()


def test_revised_monthly_projection_cannot_raise_cap_or_mutate_readmission(tmp_path):
    from dataclasses import asdict

    from flowcast_app.operations import forecasting
    from flowcast_app.operations.events import encoded, instant
    from flowcast_app.operations.limits import revise, selected

    cfg = replace(
        config(), start=instant("2026-02-01T05Z"), end=instant("2026-03-01T05Z"), seed=6003
    )
    with Workspace(tmp_path) as host:
        r = runner(host)
        db = host.create(cfg, r.anchors(cfg))
        forecasting.initialize(db)
        db.change("paused")
        r.budgets = Budgets(host.root, tmp_path / "spill", tmp_path)
        approved = selected(cfg)
        assert approved.database == 31 * GIB // 4
        prior = encoded({"limits": asdict(approved)})
        db.db.execute("CREATE TABLE storage_policy(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)")
        db.db.execute("INSERT INTO storage_policy VALUES(1,?)", [prior])
        revision = db.info()["revision"]
        with pytest.raises(RuntimeError, match="explicit storage readmission"):
            r.run(db, stop=lambda: True)
        with pytest.raises(RuntimeError, match="owner-authorized storage ceiling"):
            revise(db, r.budgets)
        assert db.info()["state"] == "paused" and db.info()["revision"] == revision
        assert db.db.execute("SELECT payload FROM storage_policy").fetchone()[0] == prior
        assert not db.db.execute(
            "SELECT name FROM sqlite_schema WHERE name='storage_policy_revisions'"
        ).fetchone()
        assert db.db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 0
        db.close()
