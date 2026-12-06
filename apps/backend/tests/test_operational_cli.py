from types import SimpleNamespace

import pytest
from flowcast_app.operations.__main__ import main


@pytest.mark.parametrize("command", ["run", "resume", "step", "backup", "restore"])
def test_headless_routes_to_shared_runner_and_closes(tmp_path, monkeypatch, command, capsys):
    from flowcast_app.operations import __main__ as cli

    calls = []

    class Store:
        path = tmp_path / "run.sqlite"

        def info(self):
            return {"run": "run", "revision": 1, "state": "paused", "clock": 0}

        def close(self):
            calls.append("store_close")

        def command(self, *args):
            calls.append(args[-1])
            return {"state": "paused"}

        def recover(self):
            calls.append("recover")

        def backup(self, path):
            calls.append("backup")
            return {"backup": str(path)}

    store = Store()
    host = SimpleNamespace(open=lambda run: store, restore=lambda path: store)

    class Runner:
        measurements = {"fixture": True}

        def __init__(self, services):
            self.host = host

        def create(self, cfg):
            assert cfg.end - cfg.start == 7 * 24 * 3600_000_000
            calls.append("create")
            return store

        def backup(self, db, path):
            return db.backup(path)

        def restore(self, path):
            return store

        def run(self, store, speed, step):
            calls.append((speed, step))
            return {"state": "paused"}

    monkeypatch.setattr(cli, "Runner", Runner)
    monkeypatch.setattr(
        cli,
        "Services",
        lambda settings: SimpleNamespace(close=lambda: calls.append("services_close")),
    )
    args = [
        command,
        "--workspace",
        str(tmp_path),
        "--run-id",
        "run",
        "--destination",
        str(tmp_path / "backup.sqlite"),
    ]
    assert main(args) == 0
    assert '"run_id": "run"' in capsys.readouterr().out
    assert calls[-2:] == ["store_close", "services_close"]
    if command == "step":
        assert (0, True) in calls


@pytest.mark.parametrize(
    "command,args", [("status", []), ("restore", []), ("backup", ["--run-id", "run"])]
)
def test_missing_headless_identifiers_rejected_and_services_closed(
    tmp_path, monkeypatch, command, args
):
    from flowcast_app.operations import __main__ as cli

    closed = []
    store = SimpleNamespace(close=lambda: closed.append("store"))
    host = SimpleNamespace(open=lambda run: store)
    monkeypatch.setattr(
        cli, "Services", lambda settings: SimpleNamespace(close=lambda: closed.append("services"))
    )
    monkeypatch.setattr(cli, "Runner", lambda services: SimpleNamespace(host=host))
    with pytest.raises(SystemExit):
        main([command, *args])
    assert closed == (
        []
        if command == "status"
        else ["store", "services"]
        if command == "backup"
        else ["services"]
    )


def test_control_clients_work_under_host_ownership_without_loading_services(
    tmp_path, monkeypatch, capsys
):
    from flowcast_app.config import Settings
    from flowcast_app.operations import __main__ as cli
    from flowcast_app.operations.control import control
    from flowcast_app.operations.state import Workspace
    from test_operational_events import config

    monkeypatch.setattr(cli, "Services", lambda settings: pytest.fail("Second inference host"))
    settings = Settings(workspace=tmp_path)
    with Workspace(tmp_path) as host:
        store = host.create(config(), {"source": "fixture"})
        run = store.info()["run"]
        store.change("paused")
        store.command("start", store.info()["revision"], "start")
        args = ["--workspace", str(tmp_path), "--run-id", run]
        assert main(["status", *args]) == 0
        assert '"state": "running"' in capsys.readouterr().out
        assert main(["pause", *args, "--command-id", "pause-once"]) == 0
        first = capsys.readouterr().out
        assert '"state": "pausing"' in first
        revision = store.info()["revision"]
        assert main(["pause", *args, "--command-id", "pause-once"]) == 0
        assert store.info()["revision"] == revision
        store.recover()
        assert main(["stop", *args, "--command-id", "stop-once"]) == 0
        assert store.info()["state"] == "stopped"
        with pytest.raises(ValueError):
            control(settings, "../escape", "status")
        with pytest.raises(ValueError):
            control(settings, "unknown", "status")
        with pytest.raises(ValueError):
            control(settings, run, "resume", "invalid")
        store.close()
