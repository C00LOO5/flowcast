import json
from types import SimpleNamespace

import pytest

from flowcast.decision.resources import GIB, Guard, Ledger, monitored, ownership, size


def test_workspace_lock_and_size(tmp_path):
    path = tmp_path / "host.lock"
    path.write_bytes(b"0")
    with ownership(path), pytest.raises(OSError), ownership(path):
        pass
    assert path.read_bytes() == b"0" and size(path) == 1
    assert size(tmp_path) == 1


def test_ledger_failures_and_exhaustion(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl")
    assert ledger.records() == []
    with ledger.call("specialized"):
        pass
    with pytest.raises(ValueError), ledger.call("reference"):
        raise ValueError("retained failed call")
    assert len(ledger.records()) == 4
    assert ledger.records()[-1]["status"] == "failed"
    with pytest.raises(RuntimeError), ledger.call("reference", limit=1):
        pass
    ledger._append({"event": "finished", "seconds": 14400})
    with pytest.raises(RuntimeError), ledger.call("no-admission"):
        pass


def test_guard_admission_breach_and_measurement(context, tmp_path, monkeypatch):
    monkeypatch.setattr("flowcast.decision.resources.system_memory", lambda: 5 * GIB)
    monkeypatch.setattr("flowcast.decision.resources.process_rss", lambda _: 100000)
    monkeypatch.setattr("flowcast.decision.resources.size", lambda _: 0)
    monkeypatch.setattr(
        "flowcast.decision.resources.shutil.disk_usage",
        lambda _: SimpleNamespace(free=40 * GIB),
    )
    with monitored(tmp_path, tmp_path / "resources.json") as guard:
        assert guard.check() == {"retained_bytes": 0, "temporary_bytes": 0}
    assert json.loads((tmp_path / "resources.json").read_text())["breach"] is None
    guard = Guard(tmp_path)
    monkeypatch.setattr("flowcast.decision.resources.system_memory", lambda: 2 * GIB)
    with pytest.raises(RuntimeError):
        guard.check()
    assert guard.close()["breach"] == "memory_guard"
    with pytest.raises(RuntimeError):
        Guard(tmp_path)
    monkeypatch.setattr("flowcast.decision.resources.system_memory", lambda: 5 * GIB)
    monkeypatch.setattr("flowcast.decision.resources.process_rss", lambda _: 5 * GIB)
    with pytest.raises(RuntimeError):
        Guard(tmp_path)
    monkeypatch.setattr("flowcast.decision.resources.process_rss", lambda _: 100000)
    guard = Guard(tmp_path)
    with pytest.raises(RuntimeError):
        guard.check(remaining_bytes=3 * GIB)
    assert guard.close()["breach"] == "storage_guard"
    guard = Guard(tmp_path)
    guard.started -= 301
    with pytest.raises(RuntimeError):
        guard.check()
    guard.close()
