"""Frozen schedule, durable budgets and recovery; no real reference solver calls."""

import importlib.util
import json
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from flowcast.decision.artifacts import restore_decision
from flowcast.decision.contracts import identity
from flowcast.decision.policies import allocate

spec = importlib.util.spec_from_file_location(
    "research_runner", Path(__file__).resolve().parents[2] / "scripts/run_decision_research.py"
)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def test_frozen_calendar_and_physical_population():
    jobs, cases = runner.calendar_plan()
    assert len(cases) == len(set(cases)) == 620
    counts = {}
    for job in jobs:
        counts[job["group"]] = counts.get(job["group"], 0) + len(job["targets"])
    assert counts == {
        "D00": 2159,
        **{f"D{i:02}": 503 for i in range(1, 8)},
        "S01": 503,
        "H01": 2159,
    }
    assert (counts["D00"] * 7 + 7 * 503 * 5 + 503 + 2159) * 263 == 9304940
    assert sum(c[0] == "D00" for c in cases) == 460
    assert sum(c[0] == "H01" for c in cases) == 115
    assert len({c[2] for c in cases if c[0] == "D00"}) == 115


def test_lossless_cache_resume_and_corruption(context, tmp_path):
    ref, epoch, forecasts, _ = context
    decision = allocate(ref, epoch, forecasts, ("P06",))[0]["P06"]
    path = tmp_path / "cache.jsonl"
    cache = runner.Cache(path)
    cache.put("case", asdict(decision))
    assert restore_decision(runner.Cache(path).get("case")) == decision
    with pytest.raises(ValueError, match="overwritten"):
        cache.put("case", {})
    record = json.loads(path.read_text())
    record["sha256"] = "0" * 64
    path.write_text(json.dumps(record) + "\n")
    with pytest.raises(ValueError, match="identity"):
        runner.Cache(path)


def test_budget_failed_interrupted_and_no_automatic_repetition(tmp_path):
    path = tmp_path / "journal.jsonl"
    journal = runner.Journal(path, "freeze", 10, {"milp_primary": 2})
    with pytest.raises(RuntimeError, match="injected"):
        with journal.call("milp_primary", "failed"):
            assert runner.Journal(path, "freeze", 10, {}).counts["milp_primary"] == 1
            raise RuntimeError("injected")
    recovered = runner.Journal(path, "freeze", 10, {"milp_primary": 2})
    assert recovered.charged > 10
    with pytest.raises(RuntimeError, match="repetition"):
        with recovered.call("milp_primary", "failed"):
            pytest.fail("must not execute")
    recovered.append(dict(event="started", id=2, kind="milp_primary", case_id="interrupted"))
    recovered = runner.Journal(path, "freeze", 10, {"milp_primary": 2})
    with pytest.raises(RuntimeError, match="exhausted"):
        with recovered.call("milp_primary", "new"):
            pytest.fail("must not execute")
    with pytest.raises(RuntimeError, match="No LP"):
        with recovered.call("lp", "never"):
            pytest.fail("must not execute")
    with pytest.raises(ValueError, match="another freeze"):
        runner.Journal(path, "different", 0, {})
    assert len([r for r in recovered.records() if r["event"] == "started"]) == 2


def test_reference_cache_no_solver_and_timeout_blocks(context, tmp_path, monkeypatch):
    ref, epoch, forecasts, _ = context
    decision = allocate(ref, epoch, forecasts, ("P06",))[0]["P06"]
    journal = runner.Journal(tmp_path / "journal", "freeze", 0, {"milp_primary": 1})
    cache = runner.Cache(tmp_path / "cache")
    monkeypatch.setattr(runner, "OUTPUT", tmp_path)
    calls = []

    def solver(cost, **kwargs):
        calls.append(kwargs["options"]["time_limit"])
        return SimpleNamespace(status=1, message="mock timeout", x=None, fun=None)

    monkeypatch.setattr("scipy.optimize.milp", solver)
    guard = SimpleNamespace(sample=lambda: None, breach=None)
    for _ in range(2):
        with pytest.raises(RuntimeError, match="incomplete"):
            runner.check_reference(
                ref.problem,
                forecasts["ML03"].values,
                decision.solution,
                "fixed",
                journal,
                cache,
                guard,
            )
    assert calls == [2]  # The second validation uses the retained failed response.
    assert journal.counts["milp_primary"] == 1
    assert (tmp_path / "blocker.json").exists()
    assert all(r.get("solver_status") != 0 for r in journal.records())
    assert identity("reference-native-v1", ["fixed", "milp_primary", {"time_limit": 2}])
