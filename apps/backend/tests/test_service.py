from types import SimpleNamespace

from flowcast_app.registry import FULL
from flowcast_app.service import Services


def test_startup_warms_only_default_and_closes(historical, monkeypatch):
    c, _ = historical
    calls = []
    for cap in (
        "observations-2025",
        "observations-q1-2026",
        "freeze",
        "statistics:" + FULL,
        FULL + "-ML03-h01",
    ):
        c.capabilities[cap] = ["reference"]
    monkeypatch.setattr("flowcast_app.service.Catalog", lambda settings: c)
    registry = SimpleNamespace(
        get=lambda v, k: calls.append((v, k)),
        fitted=lambda v: calls.append((v, "statistics")),
        close=lambda: calls.append("closed"),
    )
    monkeypatch.setattr("flowcast_app.service.Registry", lambda catalog: registry)
    s = Services(c.settings)
    assert s.readiness()["status"] == "ready"
    assert calls == [(FULL, "ML03-h01"), (FULL, "statistics")]
    assert s.forecasts is not None
    s.close()
    assert calls[-1] == "closed"
    s.capabilities = [r for r in s.capabilities if r["id"] != "observations-q1-2026"]
    assert s.readiness()["status"] == "not_ready"


def test_runtime_incompatibility_is_not_ready(historical, monkeypatch):
    c, _ = historical
    monkeypatch.setattr("flowcast_app.service.Catalog", lambda settings: c)

    def invalid(*args):
        raise ValueError("synthetic incompatible version")

    monkeypatch.setattr(
        "flowcast_app.service.Registry",
        lambda catalog: SimpleNamespace(get=invalid, fitted=invalid, close=lambda: None),
    )
    s = Services(c.settings)
    assert s.readiness()["status"] == "not_ready"
    assert any(r["id"] == "runtime_compatibility" for r in s.capabilities)
