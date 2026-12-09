"""Corrected-protocol overnight controller controls; every native solver is mocked or absent."""

import importlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from flowcast.decision.contracts import Problem
from flowcast.decision.optimization import assess, optimize
from flowcast.decision.resources import Ledger
from flowcast.decision.verification import certify_floor, submitted_cost
from flowcast.preprocessing.storage import file_digest


@pytest.fixture
def overnight(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
    o = importlib.import_module("overnight_decision_research")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(o, "EVIDENCE", scratch)
    monkeypatch.setattr(o, "OUTPUT", scratch / "final")
    monkeypatch.setattr(o, "PREVIOUS", scratch / "previous")
    monkeypatch.setattr(o, "PARENTS", (scratch / "previous",))
    (scratch / "previous").mkdir()
    return o


def _fake_clean_git(o, monkeypatch):
    real_git = o.git

    def wrapper(*args):
        if args[:2] == ("status", "--porcelain"):
            return ""
        return real_git(*args)

    monkeypatch.setattr(o, "git", wrapper)


def _fake_dirty_git(monkeypatch):
    def wrapper(*args):
        if args[:2] == ("status", "--porcelain"):
            return " M tracked"
        return ""

    monkeypatch.setattr("overnight_decision_research.git", wrapper)


def test_segment_and_validate_require_clean_committed_checkout(overnight, monkeypatch):
    o = overnight
    monkeypatch.setattr(o, "AMENDMENT", o.EVIDENCE / "verification-protocol-amendment.json")
    amendment = dict(controller_sha256=file_digest(Path(o.__file__)))
    (o.EVIDENCE / "verification-protocol-amendment.json").write_text(json.dumps(amendment))
    _fake_dirty_git(monkeypatch)
    with pytest.raises(RuntimeError, match="clean committed checkout"):
        o.segment(1)
    with pytest.raises(RuntimeError, match="clean committed checkout"):
        o.validate()


def test_amendment_is_published_once_only(overnight, monkeypatch):
    o = overnight
    monkeypatch.setattr(o, "AMENDMENT", o.EVIDENCE / "verification-protocol-amendment.json")
    _fake_clean_git(o, monkeypatch)
    monkeypatch.setattr(
        o,
        "projection",
        lambda: dict(
            remaining_guard_seconds_with_25pct_margin=1,
            remaining_bytes_with_64MiB_evidence=1,
        ),
    )
    amendment_path = o.EVIDENCE / "verification-protocol-amendment.json"
    try:
        o.publish_amendment()
        assert amendment_path.is_file()
        published = json.loads(amendment_path.read_text())
        assert published["historical_consumed"] == dict(
            primary=338, secondary=339, total_milp=677, lp=96
        )
        assert published["approved_cumulative_ceilings"]["total_milp"] == 1622
        assert "src/flowcast/decision/verification.py" in published["corrected_source_sha256"]
        with pytest.raises(RuntimeError, match="never overwrite"):
            o.publish_amendment()
    finally:
        monkeypatch.setattr(o, "AMENDMENT", amendment_path)


def test_carried_journal_records_true_cumulative_history(overnight):
    o = overnight
    path = o.EVIDENCE / "workload.jsonl"
    limits = dict(milp_primary=460, milp_secondary=461, lp=0)
    journal = o.carried_journal(path, 2344.0256946, limits)
    records = Ledger(path).records()
    assert records[0]["event"] == "carried_forward"
    assert records[0]["historical_primary"] == 338
    assert records[0]["historical_secondary"] == 339
    assert records[0]["historical_lp"] == 96
    assert journal.charged == 2344.0256946
    reopened = o.carried_journal(path, 2344.0256946, limits)
    assert reopened.charged == 2344.0256946


def test_layered_cache_keeps_parents_read_only_and_children_append_only(overnight):
    o = overnight
    parent_path = o.PREVIOUS / "reference-cache.jsonl"
    parent = o.r.Cache(parent_path)
    parent.put("parent-key", {"status": 0})
    layered = o.Layered("reference", o.EVIDENCE / "child-cache.jsonl")
    assert "parent-key" in layered.values
    assert layered.get("parent-key") == {"status": 0}
    layered.put("child-key", {"status": 2})
    assert layered.get("child-key") == {"status": 2}
    with pytest.raises(ValueError, match="cannot be overwritten"):
        layered.put("parent-key", {"status": 9})
    reopened = o.Layered("reference", o.EVIDENCE / "child-cache.jsonl")
    with pytest.raises(ValueError, match="cannot be overwritten"):
        reopened.put("child-key", {"status": 9})
    child_direct = o.r.Cache(o.EVIDENCE / "child-cache.jsonl")
    child_direct.put("parent-key", {"status": 1})
    with pytest.raises(ValueError, match="duplicated across generations"):
        o.Layered("reference", o.EVIDENCE / "child-cache.jsonl")


def test_synthetic_validation_fixtures_match_their_exact_expectations(overnight):
    o = overnight
    for name, (
        zones,
        reference,
        budget,
    ), values, expected_certificate, _expected in o.SYNTHETIC_VALIDATION:
        problem = Problem(zones, reference, budget, Fraction(1, 10))
        canonical = optimize(problem, values)
        certificate = certify_floor(problem, values, canonical.allocation)
        status = "certified" if certificate["certified"] else "inconclusive"
        assert status == expected_certificate, name
        assert certificate["floor"] == submitted_cost(problem, values, canonical.allocation)
        if name == "artifact_guard":
            artifact = assess(problem, values, o.ARTIFACT_GUARD_POINT)
            gap = submitted_cost(problem, values, o.ARTIFACT_GUARD_POINT) - certificate["floor"]
            assert 0 < gap <= Fraction(1, 10**7)
            assert artifact.adjustment < canonical.adjustment
            assert artifact.objective < canonical.objective


def test_blocked_p08_case_identity_is_the_assessment_record(overnight):
    o = overnight
    assessment = json.loads(
        (
            Path(o.ROOT)
            / "data/processed/phase07c-p08-recovery-v1/existing-boundary-assessment.json"
        ).read_text()
    )
    rows = {row["case_id"]: row for row in assessment["rows"]}
    assert o.BLOCKED_CASE in rows
    assert rows[o.BLOCKED_CASE]["certificate"]["lock_below_floor"]
    floor_minus_lock = [int(v) for v in rows[o.BLOCKED_CASE]["certificate"]["floor_minus_lock"]]
    assert floor_minus_lock == [443, 2**52]
    identities = {case_id for _, case_id, _, _ in o.HISTORICAL_VALIDATION}
    assert identities <= set(rows)
    assert len(o.HISTORICAL_VALIDATION) == 8 and len(o.SYNTHETIC_VALIDATION) == 8


def test_validation_seconds_reads_only_finished_charge(overnight):
    o = overnight
    path = o.EVIDENCE / "validation-workload.jsonl"
    Ledger(path)._append({"event": "carried_forward", "freeze_id": o.FREEZE_ID, "seconds": 5})
    Ledger(path)._append({"event": "started", "id": 1, "kind": "milp_secondary", "case_id": "x"})
    Ledger(path)._append(
        {"event": "finished", "id": 1, "kind": "milp_secondary", "case_id": "x", "seconds": 2.5}
    )
    assert o.validation_seconds() == 7.5
