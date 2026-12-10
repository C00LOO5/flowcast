"""Corrected-protocol overnight controller controls; every native solver is mocked or absent."""

import contextlib
import importlib
import json
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import numpy as np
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
    monkeypatch.setattr(o, "COMPLETION", scratch / "completion")
    monkeypatch.setattr(
        o,
        "RUNTIME_AMENDMENT",
        scratch / "completion/verification-protocol-runtime-amendment.json",
    )
    monkeypatch.setattr(
        o,
        "FINAL_RUNTIME_AMENDMENT",
        scratch / "completion/verification-protocol-runtime-amendment-revision-1.json",
    )
    monkeypatch.setattr(
        o,
        "PROJECTION_AMENDMENT",
        scratch / "completion/verification-protocol-projection-amendment.json",
    )
    monkeypatch.setattr(o, "PARENTS", (scratch / "previous",))
    (scratch / "previous").mkdir()
    (scratch / "completion").mkdir()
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


_P08_ASSESSMENT = (
    Path(__file__).resolve().parents[2]
    / "data/processed/phase07c-p08-recovery-v1/existing-boundary-assessment.json"
)


def _mock_amendment_seals(o, monkeypatch, tmp_path, *, include_budget_amendment=False):
    meta = tmp_path / "amendment-meta"
    meta.mkdir(exist_ok=True)
    head = o.git("rev-parse", "HEAD")
    monkeypatch.setattr(
        o,
        "verify_identities",
        lambda: dict(
            source_commit=head,
            source_sha256={
                "src/flowcast/decision/verification.py": "0" * 64,
                "scripts/run_decision_research.py": "0" * 64,
            },
        ),
    )
    monkeypatch.setattr(o, "verify_overnight_seal", lambda: None)
    monkeypatch.setattr(o, "FINAL", meta)

    cont = meta / "completion-manifest.json"
    cont.write_text("{}")
    monkeypatch.setattr(o, "CONTINUATION_SEAL_PATH", cont)
    monkeypatch.setattr(o, "REVISED_CONTINUATION_SEAL_ID", o.file_digest(cont))

    resump = meta / "resumption-completion-manifest.json"
    resump.write_text("{}")
    monkeypatch.setattr(o, "RESUMPTION_SEAL_PATH", resump)
    monkeypatch.setattr(o, "RESUMPTION_SEAL_ID", o.file_digest(resump))

    disp = meta / "verification-protocol-disposition-amendment.json"
    disp.write_text("{}")
    monkeypatch.setattr(o, "DISPOSITION_AMENDMENT", disp)
    monkeypatch.setattr(o, "DISPOSITION_AMENDMENT_ID", o.file_digest(disp))

    if include_budget_amendment:
        budget = meta / "verification-protocol-budget-amendment-revision-1.json"
        budget.write_text("{}")
        monkeypatch.setattr(o, "AMENDMENT", budget)
        monkeypatch.setattr(o, "BUDGET_AMENDMENT_ID", o.file_digest(budget))
    return meta


def test_amendment_is_published_once_only(overnight, monkeypatch, tmp_path):
    o = overnight
    meta = _mock_amendment_seals(o, monkeypatch, tmp_path)
    (meta / "budget-reconciliation.json").write_text(
        json.dumps(
            dict(
                exact_fit=dict(primary=True, secondary=True, statement="exact fit"),
                cumulative_actual=dict(primary=352, secondary=359, total_milp=711, lp=96),
                fixed_case_population=dict(attempted_with_primary=160),
                untouched_reference_cases=460,
                validation_journal_counts=dict(milp_primary=8, milp_secondary=16),
            )
        )
    )
    monkeypatch.setattr(o, "AMENDMENT", o.EVIDENCE / "verification-protocol-amendment.json")
    _fake_clean_git(o, monkeypatch)
    (o.EVIDENCE / "validation-disposition.json").write_text("{}")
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
        assert published["actual_cumulative_native"] == dict(
            primary=352, secondary=359, total_milp=711, lp=96
        )
        assert published["revised_cumulative_ceilings"] == dict(
            primary=812, secondary=819, total_milp=1631, lp=96
        )
        assert published["remaining_authorization"] == dict(
            primary=460, secondary=460, total_milp=920, lp=0
        )
        assert published["remaining_case_population"]["untouched_reference_cases"] == 460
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
    reconciled = o.Layered(
        "reference", o.EVIDENCE / "child-cache.jsonl", allow_known_duplicates=True
    )
    assert sorted(reconciled.duplicates) == ["parent-key"]
    assert (
        reconciled.duplicates["parent-key"]["child_sha256"]
        != reconciled.duplicates["parent-key"]["parent_sha256"]
    )
    assert reconciled.get("parent-key") == {"status": 1}


def test_layered_cache_resolves_the_validation_root_naming(overnight, monkeypatch, tmp_path):
    o = overnight
    validation_root = tmp_path / "validation-root"
    validation_root.mkdir()
    monkeypatch.setattr(o, "EVIDENCE", validation_root)
    (validation_root / "validation-reference-cache.jsonl").write_text("")
    assert o._cache_file(validation_root, "reference") == (
        validation_root / "validation-reference-cache.jsonl"
    )
    other = tmp_path / "previous"
    other.mkdir()
    assert o._cache_file(other, "reference") == other / "reference-cache.jsonl"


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


@pytest.mark.skipif(
    not _P08_ASSESSMENT.is_file(),
    reason="Retained ignored Phase 07c P08 assessment not present in clean checkout",
)
def test_blocked_p08_case_identity_is_the_assessment_record(overnight):
    o = overnight
    assessment = json.loads(_P08_ASSESSMENT.read_text())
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
    assert o.validation_seconds() == 2.5


def _vector_of(problem, values, allocation):
    served = [min(Fraction(x), Fraction(v)) for x, v in zip(allocation, values, strict=True)]
    deviation = [abs(x - b) for x, b in zip(allocation, problem.reference, strict=True)]
    return np.array([*(float(v) for v in allocation), *(float(s) for s in served), *deviation])


def _guard_shim():
    return SimpleNamespace(sample=lambda: None, breach=None)


@pytest.fixture
def disposition(overnight, monkeypatch, tmp_path):
    o = overnight
    monkeypatch.setattr(o.r, "OUTPUT", tmp_path / "blocker-root")
    (tmp_path / "blocker-root").mkdir()
    return o


def test_artifact_disposition_continues(disposition, monkeypatch, tmp_path):
    o = disposition
    problem = Problem((1, 2, 3), (0, 0, 4), 4, Fraction(1, 10))
    values = (0.5, 0.5, 0.5)
    canonical = optimize(problem, values)
    artifact = _vector_of(problem, values, (0, 0, 4))

    def solver(costs, **kwargs):
        return SimpleNamespace(status=0, message="mock", x=artifact, fun=costs @ artifact)

    monkeypatch.setattr("scipy.optimize.milp", solver)
    journal = o.carried_journal(
        tmp_path / "journal-artifact.jsonl", 0, dict(milp_primary=8, milp_secondary=16, lp=0)
    )
    cache = o.Layered("reference", tmp_path / "cache-artifact.jsonl")
    evidence = o.check_reference(
        problem, values, canonical, "artifact-case", journal, cache, _guard_shim()
    )
    assert evidence[-1]["disposition"] == "numerical_artifact_inconclusive"
    assert not (o.r.OUTPUT / "blocker.json").exists()
    assert journal.counts["milp_primary"] == 1 and journal.counts["milp_secondary"] == 1


def test_timeout_and_witnessed_infeasibility_continue(disposition, monkeypatch, tmp_path):
    o = disposition
    problem = Problem((1, 2), (2, 0), 1, Fraction(1, 10))
    values = (0.25, 1.5)
    canonical = optimize(problem, values)
    vector = _vector_of(problem, values, canonical.allocation)

    def timeout(costs, **kwargs):
        return SimpleNamespace(status=1, message="limit", x=None, fun=None)

    monkeypatch.setattr("scipy.optimize.milp", timeout)
    journal = o.carried_journal(
        tmp_path / "journal-timeout.jsonl", 0, dict(milp_primary=8, milp_secondary=16, lp=0)
    )
    cache = o.Layered("reference", tmp_path / "cache-timeout.jsonl")
    evidence = o.check_reference(
        problem, values, canonical, "timeout-case", journal, cache, _guard_shim()
    )
    assert len(evidence) == 1
    assert evidence[-1]["disposition"] == "native_timeout_unresolved"
    assert journal.counts["milp_primary"] == 1

    def primary_ok_secondary_infeasible(costs, **kwargs):
        if np.any(costs < 0):
            return SimpleNamespace(status=0, message="mock", x=vector, fun=costs @ vector)
        return SimpleNamespace(status=2, x=None, message="infeasible", fun=None)

    monkeypatch.setattr("scipy.optimize.milp", primary_ok_secondary_infeasible)
    journal2 = o.carried_journal(
        tmp_path / "journal-infeasible.jsonl", 0, dict(milp_primary=8, milp_secondary=16, lp=0)
    )
    cache2 = o.Layered("reference", tmp_path / "cache-infeasible.jsonl")
    evidence2 = o.check_reference(
        problem, values, canonical, "infeasible-case", journal2, cache2, _guard_shim()
    )
    assert evidence2[-1]["disposition"] == "native_infeasibility_numerical_failure"
    assert "feasible_witness_note" in evidence2[-1]
    assert journal2.counts["milp_secondary"] == 1


def test_genuine_counterexample_blocks(disposition, monkeypatch, tmp_path):
    o = disposition
    problem = Problem((1, 2), (1, 0), 1, Fraction(1, 10))
    values = (Fraction(1, 2), Fraction(3, 5))
    claimed = assess(problem, values, (0, 1))
    vector = _vector_of(problem, values, (1, 0))

    def solver(costs, **kwargs):
        return SimpleNamespace(status=0, message="mock", x=vector, fun=costs @ vector)

    monkeypatch.setattr("scipy.optimize.milp", solver)
    journal = o.carried_journal(
        tmp_path / "journal-counter.jsonl", 0, dict(milp_primary=8, milp_secondary=16, lp=0)
    )
    cache = o.Layered("reference", tmp_path / "cache-counter.jsonl")
    with pytest.raises(RuntimeError, match="counterexample"):
        o.check_reference(problem, values, claimed, "counter-case", journal, cache, _guard_shim())
    assert (o.r.OUTPUT / "blocker.json").exists()


def test_verified_disposition_continues(disposition, monkeypatch, tmp_path):
    o = disposition
    problem = Problem((1, 2), (1, 1), 2, Fraction(1, 10))
    values = (0.01, 0.01)
    canonical = optimize(problem, values)
    vector = _vector_of(problem, values, canonical.allocation)

    def solver(costs, **kwargs):
        return SimpleNamespace(status=0, message="mock", x=vector, fun=costs @ vector)

    monkeypatch.setattr("scipy.optimize.milp", solver)
    journal = o.carried_journal(
        tmp_path / "journal-verified.jsonl", 0, dict(milp_primary=8, milp_secondary=16, lp=0)
    )
    cache = o.Layered("reference", tmp_path / "cache-verified.jsonl")
    evidence = o.check_reference(
        problem, values, canonical, "verified-case", journal, cache, _guard_shim()
    )
    assert evidence[-1]["disposition"] == "verified"


def test_research_journal_exhaustion_blocks_new_primary(overnight, tmp_path):
    o = overnight
    journal = o.carried_journal(
        tmp_path / "journal-exhausted.jsonl", 0, dict(milp_primary=1, milp_secondary=1, lp=0)
    )
    with journal.call("milp_primary", "case-1"):
        pass
    with pytest.raises(RuntimeError, match="budget exhausted"):
        with journal.call("milp_primary", "case-2"):
            pass


def test_run_guard_delegates_every_member_the_reference_layer_uses(overnight):
    o = overnight
    calls = []

    class Fake:
        started = 1000.0

        def check(self, *args, **kwargs):
            calls.append("check")

        def sample(self):
            calls.append("sample")
            return 42

        breach = None

    fake = Fake()
    view = o.RunGuard(fake, 25)
    assert view.started == 975.0
    assert view.sample() == 42
    assert view.breach is None
    view.check(remaining_bytes=1)
    assert calls == ["sample", "check"]


def test_research_charge_and_limits_derive_from_the_predecessor(overnight, monkeypatch, tmp_path):
    o = overnight
    scratch = tmp_path / "superseded"
    scratch.mkdir()
    monkeypatch.setattr(o, "SUPERSEDED_OUTPUT", scratch)
    journal = o.carried_journal(
        scratch / "workload.jsonl", 100.0, dict(milp_primary=1, milp_secondary=1, lp=0)
    )
    with journal.call("milp_primary", "case-1"):
        pass
    charge, limits, counts = o.research_charge_and_limits(
        dict(
            research_limits=dict(
                milp_primary=454, milp_secondary=461, specialized=14688, baseline=14301
            )
        )
    )
    assert limits == dict(
        milp_primary=453, milp_secondary=461, specialized=14688, baseline=14301, lp=0
    )
    assert counts == dict(milp_primary=1)
    assert charge > 100.0


def test_runtime_amendment_raises_journal_allowance_and_switches_evidence_root(overnight):
    o = overnight
    assert o.runtime_ceiling() == 14400
    assert o.evidence_root() == o.FINAL
    path_default = o.EVIDENCE / "default-journal.jsonl"
    default_journal = o.carried_journal(path_default, 14400.0, dict(milp_primary=4, lp=0))
    assert default_journal.runtime_allowance == 14400
    with pytest.raises(RuntimeError, match="allowance exhausted"):
        with default_journal.call("milp_primary", "over-14400"):
            pass

    o.RUNTIME_AMENDMENT.write_text(
        json.dumps(
            dict(
                revised_cumulative_runtime_ceiling_seconds=15300,
                corrected_source_sha256={"scripts/run_decision_research.py": "abc"},
            )
        )
    )
    assert o.runtime_ceiling() == 15300
    assert o.evidence_root() == o.COMPLETION
    path_amended = o.EVIDENCE / "amended-journal.jsonl"
    amended_journal = o.carried_journal(path_amended, 14400.0, dict(milp_primary=4, lp=0))
    assert amended_journal.runtime_allowance == 15300
    with amended_journal.call("milp_primary", "under-15300"):
        pass
    assert amended_journal.counts["milp_primary"] == 1


def test_verify_amended_sources_includes_runtime_amendment_hashes(overnight):
    o = overnight
    freeze = dict(
        source_sha256={
            "scripts/run_decision_research.py": file_digest(
                Path(o.ROOT) / "scripts/run_decision_research.py"
            )
        }
    )
    budget = dict(corrected_source_sha256={"scripts/run_decision_research.py": "stale-hash"})
    with pytest.raises(ValueError, match="Frozen or amended source changed"):
        o.verify_amended_sources(freeze, budget)
    o.RUNTIME_AMENDMENT.write_text(
        json.dumps(
            dict(
                revised_cumulative_runtime_ceiling_seconds=15300,
                corrected_source_sha256={
                    "scripts/run_decision_research.py": file_digest(
                        Path(o.ROOT) / "scripts/run_decision_research.py"
                    )
                },
            )
        )
    )
    o.verify_amended_sources(freeze, budget)


def test_runtime_amendment_is_published_once_only(overnight, monkeypatch, tmp_path):
    o = overnight
    _fake_clean_git(o, monkeypatch)
    _mock_amendment_seals(o, monkeypatch, tmp_path, include_budget_amendment=True)
    (o.COMPLETION / "runtime-reconciliation.json").write_text(
        json.dumps(
            dict(
                cumulative_actual=dict(primary=666, secondary=673, total_milp=1339, lp=96),
                remaining_invocation_authorization=dict(
                    primary=146, secondary=146, total_milp=292, lp=0
                ),
                remaining_untouched_reference_cases=146,
                exact_fit=dict(primary=True, secondary=True, total=True),
                current_guard_charge_seconds=11413.18253,
                remaining_runtime_allowance=3886.81747,
                projected_remaining_execution=3154.15,
                projected_residual_margin=732.66747,
            )
        )
    )
    o.publish_runtime_amendment()
    assert o.RUNTIME_AMENDMENT.is_file()
    published = json.loads(o.RUNTIME_AMENDMENT.read_text())
    assert published["original_cumulative_runtime_ceiling_seconds"] == 14400
    assert published["revised_cumulative_runtime_ceiling_seconds"] == 15300
    assert published["actual_cumulative_native"] == dict(
        primary=666, secondary=673, total_milp=1339, lp=96
    )
    assert published["remaining_authorization"] == dict(
        primary=146, secondary=146, total_milp=292, lp=0
    )
    assert "scripts/run_decision_research.py" in published["corrected_source_sha256"]
    with pytest.raises(RuntimeError, match="never overwrite"):
        o.publish_runtime_amendment()


def _write_synthetic_projection_fixture(o, monkeypatch, tmp_path):
    final_dir = tmp_path / "final-ev"
    final_dir.mkdir()
    (final_dir / "independent-metrics").mkdir()
    (o.COMPLETION / "independent-metrics").mkdir()
    superseded = tmp_path / "v3"
    superseded.mkdir()
    o.OUTPUT.mkdir(exist_ok=True)
    freeze = tmp_path / "freeze.json"
    freeze.write_text(
        json.dumps(
            dict(
                jobs=[
                    dict(group="D00", partition="p0", targets=["2026-01-01T05:00:00+00:00"] * 10),
                    dict(group="D05", partition="p1", targets=["2026-01-05T05:00:00+00:00"] * 10),
                    dict(group="H01", partition="p2", targets=["2026-01-01T05:00:00+00:00"] * 20),
                ]
            )
        )
    )
    monkeypatch.setattr(o, "FINAL", final_dir)
    monkeypatch.setattr(o, "FREEZE", freeze)
    monkeypatch.setattr(o, "SUPERSEDED_OUTPUT", superseded)

    # Validation journal: 0.1s primary, 0.5s secondary
    val = Ledger(o.EVIDENCE / "validation-workload.jsonl")
    val._append(dict(event="finished", id=1, kind="milp_primary", seconds=0.1, status="completed"))
    val._append(
        dict(event="finished", id=2, kind="milp_secondary", seconds=0.5, status="completed")
    )

    # Predecessor (v3) journal: pure H01 segment with 20 specialized calls
    # (0.02s each) and 7.6s pure IO -> 0.38s/epoch
    v3 = Ledger(superseded / "workload.jsonl")
    v3._append(dict(event="started", id=1, kind="segment", case_id="overnight-16"))
    for idx in range(2, 22):
        v3._append(
            dict(event="finished", id=idx, kind="specialized", seconds=0.02, status="completed")
        )
    v3._append(
        dict(
            event="finished",
            id=1,
            kind="segment",
            case_id="overnight-16",
            seconds=8.0,
            status="completed",
        )
    )

    # Live (v4) journal: D00/p0 published (10 epochs, 0.6s/epoch pure IO)
    # and reconstructed (3.0s/part)
    (o.OUTPUT / "D00/p0").mkdir(parents=True)
    (o.OUTPUT / "D00/p0/partition.json").write_text("{}")
    (final_dir / "independent-metrics/D00-p0.json").write_text("{}")
    v4 = Ledger(o.OUTPUT / "workload.jsonl")
    v4._append(dict(event="carried_forward", freeze_id=o.FREEZE_ID, seconds=100.0))
    v4._append(dict(event="started", id=1, kind="segment", case_id="overnight-25"))
    v4._append(dict(event="finished", id=2, kind="milp_primary", seconds=0.1, status="completed"))
    v4._append(
        dict(
            event="finished",
            id=1,
            kind="segment",
            case_id="overnight-25",
            seconds=6.1,
            status="completed",
        )
    )
    v4._append(
        dict(
            event="finished",
            id=3,
            kind="segment",
            case_id="independent-metric-segment-1",
            seconds=3.0,
            status="completed",
        )
    )


def test_progress_aware_projection_accounts_for_io_h01_and_completed_work(
    overnight, monkeypatch, tmp_path
):
    o = overnight
    _write_synthetic_projection_fixture(o, monkeypatch, tmp_path)

    limits = dict(milp_primary=2, milp_secondary=2, specialized=10, baseline=0)
    bd = o.projection_breakdown(limits, 100.0)
    assert bd["populations"]["published_parts"] == 1
    assert bd["populations"]["unpublished_forecast_epochs"] == 10
    assert bd["populations"]["unpublished_h01_epochs"] == 20
    assert bd["populations"]["reconstructed_parts"] == 1
    assert bd["populations"]["unreconstructed_parts"] == 2
    assert bd["rates"]["forecast_io_per_epoch"] == pytest.approx(0.6)
    assert bd["rates"]["h01_io_per_epoch"] == pytest.approx(0.38)
    assert bd["rates"]["recon_per_part"] == pytest.approx(3.0)
    # Nested: 2*(0.1*2 + 0.5*2 + 1*15 + 0.02*10) = 2*(0.2 + 1.0 + 15.0 + 0.2) = 32.8
    assert bd["components"]["nested_journal_seconds"] == pytest.approx(32.8)
    # Pub IO: 0.6*10 + 0.38*20 = 6.0 + 7.6 = 13.6
    assert bd["components"]["publication_io_seconds"] == pytest.approx(13.6)
    # Recon: 3.0 * 2 = 6.0
    assert bd["components"]["reconstruction_seconds"] == pytest.approx(6.0)
    assert bd["reserve_seconds"] == 600.0
    assert bd["total_future_seconds"] == pytest.approx(1.25 * (32.8 + 13.6 + 6.0 + 600.0))

    # Completing D05/p1 and its reconstruction shrinks future projection without resetting charges
    (o.OUTPUT / "D05/p1").mkdir(parents=True)
    (o.OUTPUT / "D05/p1/partition.json").write_text("{}")
    (o.COMPLETION / "independent-metrics/D05-p1.json").write_text("{}")
    v4_log = Ledger(o.OUTPUT / "workload.jsonl")
    v4_log._append(dict(event="started", id=4, kind="segment", case_id="overnight-26"))
    v4_log._append(
        dict(
            event="finished",
            id=4,
            kind="segment",
            case_id="overnight-26",
            seconds=6.0,
            status="completed",
        )
    )
    v4_log._append(
        dict(
            event="finished",
            id=5,
            kind="segment",
            case_id="completion-metric-segment-2",
            seconds=3.0,
            status="completed",
        )
    )
    bd_after = o.projection_breakdown(
        dict(milp_primary=0, milp_secondary=0, specialized=10, baseline=0), 100.0
    )
    assert bd_after["components"]["publication_io_seconds"] == pytest.approx(7.6)
    assert bd_after["components"]["reconstruction_seconds"] == pytest.approx(3.0)
    assert bd_after["total_future_seconds"] < bd["total_future_seconds"]

    # Zero remaining work produces zero workload-dependent future cost, preserving 600s reserve
    (o.OUTPUT / "H01/p2").mkdir(parents=True)
    (o.OUTPUT / "H01/p2/partition.json").write_text("{}")
    (o.COMPLETION / "independent-metrics/H01-p2.json").write_text("{}")
    bd_zero = o.projection_breakdown(
        dict(milp_primary=0, milp_secondary=0, specialized=0, baseline=0), 100.0
    )
    assert bd_zero["workload_future_seconds"] == 0.0
    assert bd_zero["reserve_seconds"] == 600.0
    assert bd_zero["total_future_seconds"] == pytest.approx(750.0)


def test_projection_increases_on_slower_work_and_blocks_insufficient_allowance(
    overnight, monkeypatch, tmp_path
):
    o = overnight
    _write_synthetic_projection_fixture(o, monkeypatch, tmp_path)
    limits = dict(milp_primary=2, milp_secondary=2, specialized=10, baseline=0)
    base_future, _ = o.measured_projection(limits, 100.0)

    # Unexpectedly expensive secondary solve increases projection
    Ledger(o.EVIDENCE / "validation-workload.jsonl")._append(
        dict(event="finished", id=3, kind="milp_secondary", seconds=8.5, status="completed")
    )
    slow_future, _ = o.measured_projection(limits, 100.0)
    assert slow_future > base_future

    # Restart preserves historical cumulative carry without reset
    amendment = dict(carried_guard_seconds=50.0)
    assert o.cumulative_carry(amendment) > 100.0

    # Insufficient remaining allowance still blocks admission and records evidence
    o.RUNTIME_AMENDMENT.write_text(json.dumps(dict(revised_cumulative_runtime_ceiling_seconds=500)))
    amendment_path = o.FINAL / "amendment.json"
    amendment_path.write_text(
        json.dumps(
            dict(
                research_limits=dict(
                    milp_primary=10, milp_secondary=10, specialized=10, baseline=0
                ),
                corrected_source_sha256={},
                carried_guard_seconds=50.0,
                projection=dict(independent_metric_seconds=100.0),
            )
        )
    )
    monkeypatch.setattr(o, "AMENDMENT", amendment_path)
    (o.EVIDENCE / "validation-results.json").write_text(
        json.dumps(
            dict(
                status="matrix_complete_honest_dispositions",
                gate=dict(counterexamples=0, surprises=0),
            )
        )
    )
    _fake_clean_git(o, monkeypatch)
    monkeypatch.setattr(o, "verify_identities", lambda: dict(source_sha256={}))
    monkeypatch.setattr(o, "verify_runtime_amendment", lambda: None)
    monkeypatch.setattr(o, "ownership", lambda _path: contextlib.nullcontext())
    with pytest.raises(RuntimeError, match="projection does not fit"):
        o.admit()
    assert list(o.COMPLETION.glob("admission-blocked-*.json"))


def test_final_runtime_amendment_raises_ceiling_to_18000(overnight):
    o = overnight
    o.RUNTIME_AMENDMENT.write_text(
        json.dumps(dict(revised_cumulative_runtime_ceiling_seconds=15300))
    )
    assert o.runtime_ceiling() == 15300
    o.FINAL_RUNTIME_AMENDMENT.write_text(
        json.dumps(
            dict(
                revised_cumulative_runtime_ceiling_seconds=18000,
                corrected_source_sha256={"scripts/run_decision_research.py": "ok"},
            )
        )
    )
    assert o.runtime_ceiling() == 18000
    journal = o.carried_journal(o.EVIDENCE / "final-rt.jsonl", 15300.0, dict(milp_primary=2, lp=0))
    assert journal.runtime_allowance == 18000
    with journal.call("milp_primary", "under-18000"):
        pass
    assert journal.counts["milp_primary"] == 1


def test_cleanup_interrupted_partitions_removes_only_incomplete_dirs(overnight):
    o = overnight
    complete = o.OUTPUT / "D05/day-20260105-00"
    incomplete = o.OUTPUT / "D05/day-20260203-00"
    sealed_group = o.OUTPUT / "D00/incomplete-ignored"
    complete.mkdir(parents=True)
    (complete / "partition.json").write_text("{}")
    incomplete.mkdir(parents=True)
    (incomplete / "allocations.parquet").write_bytes(b"partial")
    sealed_group.mkdir(parents=True)
    (o.OUTPUT / "D00/manifest.json").write_text("{}")

    removed = o.cleanup_interrupted_partitions(dict(policies={"D00": [], "D05": []}))
    assert removed == ["D05/day-20260203-00"]
    assert complete.exists()
    assert not incomplete.exists()
    assert sealed_group.exists()
