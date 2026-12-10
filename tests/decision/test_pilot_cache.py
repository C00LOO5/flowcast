import json

import pytest

import scripts.verify_decision_checkpoint as pilot
from flowcast.decision.optimization import optimize
from flowcast.decision.resources import Ledger


def test_lp_cache_never_reexecutes_completed_case(context, tmp_path, monkeypatch):
    reference, _, forecasts, _ = context
    forecast = forecasts["ML03"]
    canonical = optimize(reference.problem, forecast.complete())
    monkeypatch.setattr(pilot, "EVIDENCE", tmp_path)
    calls = []

    def fake(*args):
        calls.append(True)
        return {"status": 0, "upper_bound": float(canonical.objective), "bound_agreement": True}

    monkeypatch.setattr(pilot, "lp_bound", fake)
    ledger = Ledger(tmp_path / "ledger.jsonl")
    first = pilot.retained_lp(reference.problem, forecast, canonical, ledger)
    assert pilot.retained_lp(reference.problem, forecast, canonical, ledger) == first
    assert len(calls) == 1 and len(ledger.records()) == 2
    path = tmp_path / "lp-reference-cache.jsonl"
    cached = json.loads(path.read_text())
    cached["bound"]["bound_agreement"] = False
    path.write_text(json.dumps(cached) + "\n")
    with pytest.raises(AssertionError):
        pilot.retained_lp(reference.problem, forecast, canonical, ledger)
