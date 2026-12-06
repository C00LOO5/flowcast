import json
from dataclasses import asdict, replace
from types import SimpleNamespace

import numpy as np
import pytest
from flowcast_app.errors import AppError
from flowcast_app.operations import evaluation, forecasting, health, monitoring, resources, scopes
from flowcast_app.operations.events import DAY, HOUR, Configuration, encoded, instant
from flowcast_app.operations.limits import Storage
from flowcast_app.operations.resources import GIB, Budgets
from flowcast_app.operations.state import Workspace
from test_operational_runner import runner


def primary():
    return Configuration(instant("2026-02-01T05Z"), instant("2026-03-01T05Z"), seed=6003)


def prepared(host):
    r = runner(host)
    db = host.create(primary(), r.anchors(primary()))
    forecasting.initialize(db)
    evaluation.initialize(db)
    health.initialize(db)
    db.change("paused")
    return r, db


def test_scope_changes_admission_not_original_config_or_policy(tmp_path, monkeypatch):
    monkeypatch.setattr(resources, "process_rss", lambda pid: GIB)
    monkeypatch.setattr(resources, "system_memory", lambda: 4 * GIB)
    monkeypatch.setattr(resources.shutil, "disk_usage", lambda p: SimpleNamespace(free=40 * GIB))
    with Workspace(tmp_path) as host:
        r, db = prepared(host)
        policy = encoded({"limits": asdict(Storage("approved", 31 * GIB // 4, 20 * GIB))})
        db.db.execute("CREATE TABLE storage_policy(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)")
        db.db.execute("INSERT INTO storage_policy VALUES(1,?)", [policy])
        config = db.info()["config"]
        r.budgets = Budgets(host.root, tmp_path / "spill", tmp_path)
        with pytest.raises(RuntimeError, match="storage readmission"):
            r.configure_storage(db)
        scope = scopes.install(db)
        assert scopes.install(db) == scope and scope["maximum_origins"] == 355
        estimate = scopes.estimate(db)
        assert estimate["component_projection_bytes"] == 5_953_720_124
        assert estimate["full_birth_projection_bytes"] == 7_688_503_892
        assert estimate["twofold_database_bytes"] < 0.9 * (31 * GIB // 4)
        assert estimate["source_bytes"] == 646_342_090
        r.configure_storage(db)
        assert r.budgets.storage.database == 31 * GIB // 4
        assert db.info()["config"] == config
        assert db.db.execute("SELECT payload FROM storage_policy").fetchone()[0] == policy
        assert scopes.load(db) == scope
        with monkeypatch.context() as pressure:
            pressure.setattr(resources, "size", lambda p: 19 * GIB if p == host.root else 0)
            with pytest.raises(RuntimeError, match="storage admission"):
                r.configure_storage(db)
        db.db.execute("UPDATE bounded_execution_v1 SET checksum='corrupt'")
        with pytest.raises(ValueError, match="integrity"):
            r.configure_storage(db)
        db.close()


def test_hard_boundary_finalizes_due_window_without_skipping_original_job(tmp_path):
    with Workspace(tmp_path) as host:
        r, db = prepared(host)
        scopes.install(db)
        end = scopes.FINAL_END
        evaluation.window(db, end - 7 * DAY, end, scopes.HARD_STOP - 1, np.ones(263))
        assert db.db.execute("SELECT final FROM windows").fetchone()[0] == 0
        monitoring.initialize(db)
        calls = []

        def persist(end, cutoff):
            monitoring.persist(
                db,
                end,
                cutoff,
                "feature",
                "fixture",
                "ML03",
                1,
                "all",
                {"level": None, "reason": "insufficient_support"},
                "fixture-reference",
                False,
            )

        persist(end, scopes.HARD_STOP - 1)
        persist(end + DAY, scopes.HARD_STOP - 1)

        class Monitor:
            def evaluate(self, store, window_end, cutoff, primary):
                calls.append((window_end, cutoff, primary))
                persist(window_end, cutoff)

        r.monitor = Monitor()
        db.checkpoint(scopes.HARD_STOP, 0)
        original_config = db.info()["config"]
        result = r.run(db)
        assert result["state"] == "paused"
        assert db.info()["clock"] == scopes.HARD_STOP and db.info()["phase"] == 3
        assert db.info()["reason"] == "bounded_scope_complete"
        assert db.info()["config"] == original_config
        assert db.db.execute("SELECT count(*) FROM jobs").fetchone()[0] == 0
        assert db.db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 0
        assert db.db.execute("SELECT max(final) FROM windows").fetchone()[0] == 1
        assert db.db.execute("SELECT max(cutoff) FROM windows").fetchone()[0] == scopes.HARD_STOP
        assert calls == [(end, scopes.HARD_STOP, False)]
        assert (
            db.db.execute("SELECT max(final) FROM monitor_evidence WHERE end=?", [end]).fetchone()[
                0
            ]
            == 1
        )
        assert (
            db.db.execute(
                "SELECT max(final) FROM monitor_evidence WHERE end=?", [end + DAY]
            ).fetchone()[0]
            == 0
        )
        # Every ordinary runner path reloads the persistent contract on restart.
        identity = db.info()["run"]
        db.close()
        db = host.open(identity)
        assert r.run(db)["state"] == "paused"
        assert (
            db.info()["phase"] == 3
            and db.db.execute("SELECT count(*) FROM jobs").fetchone()[0] == 0
        )
        db.checkpoint(scopes.HARD_STOP + HOUR, 0)
        with pytest.raises(ValueError, match="exceeds"):
            r.run(db)
        db.close()


def test_scope_rejects_missing_records_mismatched_config_and_past_phase(tmp_path):
    with Workspace(tmp_path) as host:
        r, db = prepared(host)
        assert scopes.load(db) is None
        db.change("running")
        with pytest.raises(ValueError, match="quiescent"):
            scopes.install(db)
        db.change("paused")
        db.checkpoint(scopes.HARD_STOP, 7)
        with pytest.raises(ValueError, match="retrospective"):
            scopes.install(db)
        db.close()
        r, db = prepared(host)
        db.checkpoint(scopes.HARD_STOP - HOUR, 3)
        scopes.install(db)
        db.db.execute("DELETE FROM bounded_execution_v1")
        with pytest.raises(ValueError, match="Missing"):
            scopes.load(db)
        db.close()
        bad = host.create(replace(primary(), seed=6004), {})
        bad.change("paused")
        with pytest.raises(ValueError, match="configuration"):
            scopes.install(bad)
        bad.close()


def test_parking_releases_only_quiescent_reservation_with_durable_audit(tmp_path):
    with Workspace(tmp_path) as host:
        r, db = prepared(host)
        run = db.info()["run"]
        host.activate(run)
        db.change("running")
        with pytest.raises(ValueError, match="quiescent"):
            host.park(run, "test")
        db.change("paused")
        with pytest.raises(ValueError, match="bounded-scope"):
            host.park(run, "cannot release an ordinary paused reservation")
        scopes.install(db)
        db.checkpoint(scopes.HARD_STOP, 3)
        db.change("paused", "bounded_scope_complete")
        before = dict(db.info())
        with pytest.raises(AppError) as error:
            host.park("other", "test")
        assert error.value.code == "active_run_conflict"
        db.db.execute("INSERT INTO snapshots VALUES('s',0,0,'digest','{}')")
        db.db.execute("INSERT INTO jobs VALUES('j','s',1,'computing',NULL,NULL)")
        with pytest.raises(ValueError, match="Unfinished"):
            host.park(run, "test")
        db.db.execute("UPDATE jobs SET state='completed'")
        assert host.park(run, "protocol030 derived evidence sealed")
        assert not host.park(run, "idempotent empty reservation")
        assert host.db.execute("SELECT run FROM active").fetchone()[0] is None
        assert host.db.execute("SELECT count(*) FROM parking").fetchone()[0] == 1
        assert dict(db.info()) == before
        assert json.loads(db.info()["config"])["end"] == primary().end
        db.close()
