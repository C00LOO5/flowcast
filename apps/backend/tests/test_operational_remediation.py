"""Independent-review boundaries: real process crashes and rejected control rollback."""

import subprocess
import sys
import threading
from contextlib import closing
from types import SimpleNamespace

import pytest
from flowcast_app.config import Settings
from flowcast_app.errors import AppError
from flowcast_app.operations import alerts, monitoring
from flowcast_app.operations.contracts import RunCommand
from flowcast_app.operations.controller import Controller
from flowcast_app.operations.events import DAY, HOUR, Configuration, instant
from flowcast_app.operations.state import Store, Workspace

END = instant("2026-02-10T00Z")
CRASH = """
import os,sys
from pathlib import Path
from unittest.mock import patch
from flowcast_app.operations import alerts,monitoring
from flowcast_app.operations.events import DAY,instant
from flowcast_app.operations.state import Store
store=Store(Path(sys.argv[1]))
end=instant('2026-02-10T00Z')
cutoff=end+(7*DAY if sys.argv[3]=='final' else 0)
original=alerts.observe
def interrupted(*args,**kwargs):
    if sys.argv[2]=='after-observe': original(*args,**kwargs)
    os._exit(73)
with patch.object(alerts,'observe',interrupted if sys.argv[2]!='after-commit' else original):
    monitoring.persist(store,end,cutoff,'feature','lag_origin_0','ML03',1,'all',
                       {'distance':.4,'level':2,'reason':None},'fixture-reference',True)
os._exit(73)
"""


def create_monitor(path):
    store = Store(path, Configuration(END - 9 * DAY, END + 9 * DAY), {}, "isolated-monitor")
    monitoring.initialize(store)
    return store


def breach(store, end, final=False):
    monitoring.persist(
        store,
        end,
        end + (7 * DAY if final else 0),
        "feature",
        "lag_origin_0",
        "ML03",
        1,
        "all",
        {"distance": 0.4, "level": 2, "reason": None},
        "fixture-reference",
        True,
    )


def logical_alerts(store):
    return {
        "episodes": [
            list(r)
            for r in store.db.execute(
                "SELECT key,family,state,severity,revision,first,last,evidence,parent "
                "FROM episodes ORDER BY id"
            )
        ],
        "conditions": [list(r) for r in store.db.execute("SELECT * FROM conditions ORDER BY key")],
        "transitions": [
            list(r)
            for r in store.db.execute(
                "SELECT episode,action,simulated,payload FROM transitions ORDER BY seq"
            )
        ],
    }


@pytest.mark.parametrize("stage", ["before-observe", "after-observe", "after-commit"])
@pytest.mark.parametrize("final", [False, True])
def test_monitoring_crash_at_independent_boundary_and_repeated_recovery(tmp_path, stage, final):
    with closing(create_monitor(tmp_path / "control.sqlite")) as control:
        breach(control, END, final)
        breach(control, END + DAY, final)
        expected = logical_alerts(control)
    path = tmp_path / "interrupted.sqlite"
    create_monitor(path).close()
    child = subprocess.run(
        [sys.executable, "-B", "-c", CRASH, str(path), stage, "final" if final else "provisional"],
        timeout=45,
        capture_output=True,
        text=True,
    )
    assert child.returncode == 73, child.stderr
    with closing(Store(path)) as recovered:
        committed = stage == "after-commit"
        assert recovered.db.execute("SELECT count(*) FROM monitor_evidence").fetchone()[0] == int(
            committed
        )
        assert recovered.db.execute("SELECT count(*) FROM conditions").fetchone()[0] == int(
            committed
        )
        breach(recovered, END, final)
        first = logical_alerts(recovered)
    # Reopen twice; identical evidence cannot become additional breach observations.
    for _ in range(2):
        with closing(Store(path)) as recovered:
            breach(recovered, END, final)
            assert logical_alerts(recovered) == first
            assert recovered.db.execute("SELECT high FROM conditions").fetchone()[0] == 1
    with closing(Store(path)) as recovered:
        breach(recovered, END + DAY, final)
        assert logical_alerts(recovered) == expected
        assert recovered.db.execute("SELECT state,severity FROM episodes").fetchone()[:] == (
            "open",
            2,
        )


def test_monitoring_exception_rolls_back_evidence_and_applied_alert(tmp_path, monkeypatch):
    with closing(create_monitor(tmp_path / "run.sqlite")) as store:
        original = alerts.observe

        def fail(*args, **kwargs):
            original(*args, **kwargs)
            raise RuntimeError("after alert application, before shared commit")

        monkeypatch.setattr(alerts, "observe", fail)
        with pytest.raises(RuntimeError):
            breach(store, END)
        for table in ("monitor_evidence", "conditions", "episodes", "transitions"):
            assert store.db.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 0
        monkeypatch.setattr(alerts, "observe", original)
        breach(store, END)
        breach(store, END + DAY)
        assert store.db.execute("SELECT state,severity FROM episodes").fetchone()[:] == ("open", 2)


def test_suppression_committed_retry_after_expiry_does_not_reactivate(tmp_path):
    with closing(create_monitor(tmp_path / "run.sqlite")) as store:
        alerts.observe(store, "condition", "feature", END, 2, "one")
        alerts.observe(store, "condition", "feature", END + DAY, 2, "two")
        row = dict(store.db.execute("SELECT * FROM episodes").fetchone())
        acknowledged = alerts.human(
            store, row["id"], "ack", row["revision"], "acknowledge", "Review", END + DAY
        )
        args = (store, row["id"], "suppress", acknowledged["revision"], "suppress", "Inspect")
        expiry = END + DAY + HOUR
        original = alerts.human(*args, END + DAY, expiry)
        alerts.expire(store, expiry)
        before = logical_alerts(store)
        assert alerts.human(*args, expiry + HOUR, expiry) == original
        assert logical_alerts(store) == before
        assert store.db.execute("SELECT suppression,expires FROM episodes").fetchone()[:] == (
            None,
            None,
        )
        with pytest.raises(AppError) as changed:
            alerts.human(*args, expiry + HOUR, expiry + 1)
        assert changed.value.code == "command_conflict"
        with pytest.raises(ValueError):
            alerts.human(
                store,
                row["id"],
                "new-expired",
                original["revision"],
                "suppress",
                "Inspect",
                expiry,
                expiry,
            )
        for day in (2, 3):
            alerts.observe(store, "condition", "feature", END + day * DAY, 0, str(day))
        alerts.observe(store, "condition", "feature", END + 4 * DAY, 2, "recurrence")
        new = dict(store.db.execute("SELECT * FROM episodes ORDER BY id DESC LIMIT 1").fetchone())
        assert new["parent"] == row["id"] and new["acknowledgement"] is None
        assert new["suppression"] is None


@pytest.fixture
def controls(tmp_path, monkeypatch):
    from flowcast_app.operations import controller as module

    host = Workspace(tmp_path)
    ids = []
    for _ in range(2):
        store = host.create(Configuration(END, END + HOUR), {})
        store.change("paused", "initialized")
        ids.append(store.info()["run"])
        store.close()
    started, release = threading.Event(), threading.Event()

    class Runner:
        def __init__(self, _):
            self.budgets = SimpleNamespace(check=lambda *a, **k: None)

        def configure_storage(self, store):
            pass

        def run(self, store, speed, step, stop):
            started.set()
            assert release.wait(5)
            store.change("paused", "fixture boundary")

    monkeypatch.setattr(module, "Runner", Runner)
    c = Controller(
        SimpleNamespace(settings=Settings(workspace=tmp_path), operations_workspace=host)
    )
    yield c, host, ids, started
    release.set()
    c.close()
    host.close()


def start(identity="start", revision=1):
    return RunCommand(command_id=identity, expected_state_revision=revision, action="start")


def test_stale_start_cannot_reserve_and_valid_other_start_remains_admissible(controls):
    c, host, (a, b), started = controls
    with pytest.raises(AppError) as stale:
        c.command(a, start(revision=0))
    assert (stale.value.status, stale.value.code) == (409, "state_conflict")
    assert host.db.execute("SELECT run FROM active").fetchone()[0] is None
    assert c.worker is None and not started.is_set()
    result = c.command(b, start())
    assert started.wait(2)
    assert c.command(b, start()) == result
    with pytest.raises(AppError) as changed:
        c.command(b, start(revision=0))
    assert changed.value.code == "command_conflict"
    with pytest.raises(AppError) as competing:
        c.command(a, start("other"))
    assert competing.value.code == "active_run_conflict"
    assert host.db.execute("SELECT run FROM active").fetchone()[0] == b


def test_legitimate_paused_reservation_is_not_stolen_and_rejection_rolls_back(controls):
    c, host, (a, b), started = controls
    host.activate(a)
    with closing(Store(c.path(b))) as store:
        before = store.info()
    with pytest.raises(AppError) as conflict:
        c.command(b, start())
    assert conflict.value.code == "active_run_conflict"
    assert host.db.execute("SELECT run FROM active").fetchone()[0] == a
    with closing(Store(c.path(b))) as store:
        assert store.info() == before
        assert store.db.execute("SELECT count(*) FROM commands").fetchone()[0] == 0
    assert not started.is_set() and c.worker is None


def test_decision_reservation_blocks_replay_start_without_state_mutation(controls):
    c, host, (_, run), started = controls
    host.decision_busy = True
    with closing(Store(c.path(run))) as store:
        before = store.info()
    with pytest.raises(AppError) as busy:
        c.command(run, start())
    assert (busy.value.status, busy.value.code) == (429, "capacity_exceeded")
    assert host.db.execute("SELECT run FROM active").fetchone()[0] is None
    with closing(Store(c.path(run))) as store:
        assert store.info() == before
        assert store.db.execute("SELECT count(*) FROM commands").fetchone()[0] == 0
    assert not started.is_set() and c.worker is None
    host.decision_busy = False
    c.command(run, start())
    assert started.wait(2)


def test_slow_start_admission_does_not_hold_status_index_lock(controls, monkeypatch):
    from flowcast_app.operations import controller as module

    c, host, (a, _), started = controls
    observed = threading.Event()

    def configure(*_):
        def read_status():
            assert c.descriptor(a)["state"] == "paused"
            observed.set()

        reader = threading.Thread(target=read_status)
        reader.start()
        try:
            assert observed.wait(2), "Resource admission blocked status reads"
        finally:
            reader.join(3)

    monkeypatch.setattr(module.Runner, "configure_storage", configure)
    c.command(a, start())
    assert observed.is_set() and started.wait(2)


@pytest.mark.parametrize("failure", ["activation", "thread", "admission", "invalid_state"])
def test_rejected_or_failed_control_rolls_back_command_state_and_reservation(
    controls, monkeypatch, failure
):
    c, host, (a, b), started = controls
    with closing(Store(c.path(a))) as store:
        if failure == "invalid_state":
            store.change("completed")
        before = store.info()
    original = host.activate
    with monkeypatch.context() as patch:
        if failure == "activation":

            def activate(run):
                original(run)
                raise RuntimeError("after index update")

            patch.setattr(host, "activate", activate)
        elif failure == "thread":
            patch.setattr(
                threading.Thread,
                "start",
                lambda _: (_ for _ in ()).throw(RuntimeError("launch failed")),
            )
        elif failure == "admission":
            from flowcast_app.operations import controller as module

            patch.setattr(
                module.Runner,
                "configure_storage",
                lambda *a: (_ for _ in ()).throw(RuntimeError("admission failed")),
            )
        with pytest.raises((AppError, RuntimeError)):
            c.command(a, start(revision=before["revision"]))
    assert host.db.execute("SELECT run FROM active").fetchone()[0] is None
    with closing(Store(c.path(a))) as store:
        assert store.info() == before
        assert store.db.execute("SELECT count(*) FROM commands").fetchone()[0] == 0
    assert not started.is_set() and c.worker is None
    c.command(b, start("valid-other"))
    assert started.wait(2)
