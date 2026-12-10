"""Targeted continuation controls; every native solver is mocked."""

import importlib
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from flowcast.decision.artifacts import Publication
from flowcast.decision.contracts import identity
from flowcast.decision.policies import allocate
from flowcast.decision.verification import _matrix
from flowcast.preprocessing.storage import file_digest


@pytest.fixture
def continuation(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
    c = importlib.import_module("continue_decision_research")
    parent, child = tmp_path / "previous", tmp_path / "new"
    parent.mkdir()
    child.mkdir()
    monkeypatch.setattr(c, "PREVIOUS", parent)
    monkeypatch.setattr(c, "OUTPUT", child)
    monkeypatch.setattr(c.r, "OUTPUT", child)
    return c


def seed_case(c, context, key):
    ref, epoch, forecasts, _ = context
    d = allocate(ref, epoch, forecasts, ("P06",))[0]["P06"]
    values = forecasts["ML03"].values
    n = len(values)
    vector = np.array(
        [
            *d.solution.allocation,
            *[min(x, v) for x, v in zip(d.solution.allocation, values, strict=True)],
            *[
                abs(x - b)
                for x, b in zip(d.solution.allocation, ref.problem.reference, strict=True)
            ],
        ],
        dtype=float,
    )
    costs, _, _, _ = _matrix(ref.problem, values)
    cache = c.r.Cache(c.PREVIOUS / "reference-cache.jsonl")
    # The retained primary stays reusable under its original domain. The seeded
    # equality-era secondary response (v1 domain, 15s) must NOT be reused: the
    # corrected protocol looks secondaries up under a new cache domain.
    for kind, seconds, status in [("milp_primary", 2.0, 0), ("milp_secondary", 15.0, 0)]:
        native = identity(
            "reference-native-v1",
            [key, kind, dict(presolve=True, time_limit=seconds, mip_rel_gap=0.0)],
        )
        cache.put(
            native,
            dict(
                status=status,
                message="retained",
                fun=float(costs @ vector).hex() if status == 0 else None,
                x=[float(v).hex() for v in vector] if status == 0 else None,
            ),
        )
    assert vector.shape == (3 * n,)
    return ref, values, d, vector


@pytest.mark.parametrize("status", [0, 1])
def test_retry_reuses_primary_only_secondary15_and_no_repetition(
    continuation, context, monkeypatch, status
):
    c = continuation
    ref, values, d, vector = seed_case(c, context, c.FAILED_CASE)
    original = file_digest(c.PREVIOUS / "reference-cache.jsonl")
    calls = []

    def solver(costs, **kwargs):
        calls.append(kwargs)
        assert kwargs["options"] == dict(presolve=True, time_limit=15.0, mip_rel_gap=0.0)
        assert len(kwargs["constraints"]) == 3
        assert np.array_equal(costs, np.r_[np.zeros(526), np.ones(263) / 2])
        return SimpleNamespace(
            status=status,
            message="mock",
            x=vector if status == 0 else None,
            fun=float(costs @ vector) if status == 0 else None,
        )

    monkeypatch.setattr("scipy.optimize.milp", solver)
    cache = c.Cache("reference")
    journal = c.r.Journal(
        c.OUTPUT / "journal", c.FREEZE_ID, 1152.591702, dict(milp_primary=0, milp_secondary=1, lp=0)
    )
    guard = SimpleNamespace(check=lambda: None)
    for _ in range(2):
        if status:
            with pytest.raises(RuntimeError, match="15s"):
                c.check_reference(
                    ref.problem, values, d.solution, c.FAILED_CASE, journal, cache, guard
                )
        else:
            checks = c.check_reference(
                ref.problem, values, d.solution, c.FAILED_CASE, journal, cache, guard
            )
            assert all(
                v["solver_optimal"] and v["exact_objective_equal"] and v["minimum_adjustment_equal"]
                for v in checks
            )
    assert len(calls) == 1 and journal.counts["milp_primary"] == 0
    assert journal.counts["milp_secondary"] == 1
    assert file_digest(c.PREVIOUS / "reference-cache.jsonl") == original
    assert (c.OUTPUT / "blocker.json").exists() == bool(status)


def test_primary_keeps_two_seconds(continuation, context, monkeypatch):
    c = continuation
    ref, epoch, forecasts, _ = context
    d = allocate(ref, epoch, forecasts, ("P06",))[0]["P06"]
    calls = []

    def timeout(costs, **kwargs):
        calls.append(kwargs["options"])
        return SimpleNamespace(status=1, message="mock", x=None, fun=None)

    monkeypatch.setattr("scipy.optimize.milp", timeout)
    journal = c.r.Journal(c.OUTPUT / "journal", c.FREEZE_ID, 0, dict(milp_primary=1))
    with pytest.raises(RuntimeError, match="verification failed"):
        c.check_reference(
            ref.problem,
            forecasts["ML03"].values,
            d.solution,
            "untouched",
            journal,
            c.Cache("reference"),
            SimpleNamespace(check=lambda: None),
        )
    assert calls == [dict(presolve=True, time_limit=2.0, mip_rel_gap=0.0)]
    assert journal.counts["milp_secondary"] == 0


def test_missing_failed_primary_never_reruns(continuation, context, monkeypatch):
    c = continuation
    ref, epoch, forecasts, _ = context
    d = allocate(ref, epoch, forecasts, ("P06",))[0]["P06"]
    monkeypatch.setattr("scipy.optimize.milp", lambda *a, **k: pytest.fail("no native call"))
    journal = c.r.Journal(c.OUTPUT / "journal", c.FREEZE_ID, 0, {})
    with pytest.raises(RuntimeError, match="verification failed"):
        c.check_reference(
            ref.problem,
            forecasts["ML03"].values,
            d.solution,
            c.FAILED_CASE,
            journal,
            c.Cache("reference"),
            SimpleNamespace(check=lambda: None),
        )
    assert not journal.counts


def test_layered_cache_preserves_parent_and_rejects_duplicate(continuation):
    c = continuation
    parent = c.r.Cache(c.PREVIOUS / "allocation-cache.jsonl")
    parent.put("old", dict(value=["1", "3"]))
    digest = file_digest(parent.path)
    cache = c.Cache("allocation")
    assert cache.get("old") == dict(value=["1", "3"])
    cache.put("new", dict(value=None))
    assert c.Cache("allocation").get("new") == dict(value=None)
    with pytest.raises(ValueError, match="overwritten"):
        cache.put("old", {})
    assert file_digest(parent.path) == digest
    c.r.Cache(c.OUTPUT / "allocation-cache.jsonl").put("old", {})
    with pytest.raises(ValueError, match="duplicated"):
        c.Cache("allocation")


def test_inherit_partition_without_new_allocation(continuation, context, monkeypatch):
    c = continuation
    ref, epoch, forecasts, _ = context
    decisions = tuple(allocate(ref, epoch, forecasts)[0].values())
    parent = Publication(c.PREVIOUS / "D00", dict(synthetic=True))
    parent.partition("old", decisions, {}, {})
    marker = parent.path / "old/partition.json"
    digest = file_digest(marker)
    monkeypatch.setattr(c.r, "group_configuration", lambda *a: dict(amended=True))
    amendment = c.OUTPUT / "amendment.json"
    amendment.write_text("{}")
    monkeypatch.setattr(c, "AMENDMENT", amendment)
    (c.PREVIOUS / "workload.jsonl").write_text("")
    settings = dict(carried_guard_seconds=10, new_limits=dict(milp_secondary=584, milp_primary=583))
    j = c.initialize({}, settings)
    c.initialize({}, settings)
    assert file_digest(c.OUTPUT / "D00/old/partition.json") == digest
    assert file_digest(marker) == digest and not j.counts
    assert len([r for r in j.records() if r["event"] == "continuation_boundary"]) == 1
    assert asdict(decisions[0])["policy"] == "P01"
