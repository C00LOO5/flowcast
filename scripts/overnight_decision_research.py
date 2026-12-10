"""Corrected-protocol overnight controller: amendment, validation, admission, segments.

The unattainable equality lock is superseded by the one-sided primary-preservation
row implemented in flowcast.decision.verification. This controller publishes the
immutable protocol amendment before any native invocation, executes the approved
sixteen-case validation matrix with cached-primary reuse, admits and resumes the
frozen M07.9 workload into a fresh layered output root, and supervises bounded
sequential segments with corrected full-process-tree sampling.
"""

import argparse
import json
import math
import os
import shutil
import subprocess
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from time import perf_counter, sleep
from types import SimpleNamespace

import run_decision_research as r

from flowcast.decision.artifacts import Publication, write_json
from flowcast.decision.contracts import Problem, identity
from flowcast.decision.optimization import assess, optimize
from flowcast.decision.resources import Ledger, monitored, ownership, size
from flowcast.decision.verification import certify_floor, submitted_cost
from flowcast.preprocessing.storage import file_digest

STARTED = perf_counter()
ROOT = r.ROOT
FREEZE = r.FREEZE
HOUR = r.HOUR
FREEZE_ID = "cb02ef3157336f5e63aefbdcf3d03af345814ef899fbec95c25c5eacafa6fa82"
SEAL_ID = "34dc3f46b46dde415c9fbe213c2e4f57af292d3cc10e97f2dd1948577cecfc87"
CONTINUATION_SEAL_ID = "ab3636aa27cfe04d42a3ac528c52072d330740f9ff3198d59fa1a69a3ce72e06"
WITHHELD_SEAL_ID = "d08e96a362b3e8c2a548e04649866f0398e9a260c57a590c1a119f6b8887aab9"
TIMEOUT_AMENDMENT_ID = "e2cb3efdea2e71e13f99ae3415f292cef1d5a78fc32c90457fbd7078241542c0"
HISTORICAL_LP = 96
HISTORICAL_PRIMARY = 338
HISTORICAL_SECONDARY = 339
EVIDENCE = ROOT / "data/processed/phase07c-overnight-v1"
FINAL = ROOT / "data/processed/phase07c-final-execution-v1"
TD25 = ROOT / "data/processed/phase07c-td25-protocol-v1"
P08_RECOVERY = ROOT / "data/processed/phase07c-p08-recovery-v1"
CONTINUATION = ROOT / "data/processed/phase07c-continuation-v1"
PREVIOUS = ROOT / "data/processed/phase07-final-v2"
OUTPUT = ROOT / "data/processed/phase07-final-v4"
SUPERSEDED_OUTPUT = ROOT / "data/processed/phase07-final-v3"
OVERNIGHT_SEAL_ID = "531a7bc067d73ff9525cdde2b5d35a05d63170719e898f70a97353dc5046481f"
PROTOCOL_AMENDMENT_V1 = EVIDENCE / "verification-protocol-amendment.json"
PROTOCOL_AMENDMENT_REVISION_1 = EVIDENCE / "verification-protocol-amendment-revision-1.json"
AMENDMENT = FINAL / "verification-protocol-disposition-amendment.json"
BLOCKED_CASE = "3dbc130d4b967b948e94877a3f6d4c8b22b63071e48a295679ae8022c2a7bb9e"

HISTORICAL_VALIDATION = [
    ("blocked_p08", BLOCKED_CASE, "P08", "2026-02-08T05:00:00+00:00"),
    (
        "below_floor_recovered_p06",
        "44868b935849386187d550d37886533884713ad4609adeca874744c42895fe6d",
        "P06",
        "2026-01-10T05:00:00+00:00",
    ),
    (
        "below_floor_smallest_gap",
        "4fdde9d8bb07eea26df6d962821c426e9cbb4717f72b83f17d301d344d198809",
        "P06",
        "2026-01-03T05:00:00+00:00",
    ),
    (
        "below_floor_largest_gap",
        "68069fc08ecfcbe3dd54a00dfe4b563caf3def137dde7e4002db8de67ce0e622",
        "P07",
        "2026-01-05T05:00:00+00:00",
    ),
    (
        "above_floor_case_a",
        "2d7cf6a3cdf8460558705a21fbe1b645f15d27b7f801ff8854addcb610b13466",
        "P05",
        "2026-01-01T05:00:00+00:00",
    ),
    (
        "above_floor_case_b",
        "0571c546468985a698e49c4404fd1aa083fa0eddba2c3dab10099197c69b0666",
        "P05",
        "2026-01-05T05:00:00+00:00",
    ),
    (
        "certificate_inconclusive_a",
        "54ffb976bc4fc859c4abb145318352f80d8876e7ef92ce70c4c9f5696a20a2e1",
        "P05",
        "2026-01-02T05:00:00+00:00",
    ),
    (
        "certificate_inconclusive_b",
        "d6277d57fa984288f882922ae92fc15199ed982f56eb7af06ee79899f9155ef1",
        "P07",
        "2026-01-10T05:00:00+00:00",
    ),
]

SYNTHETIC_VALIDATION = [
    (
        "tiny_gain_unprofitable",
        ((1, 2), (1, 1), 2),
        (0.5, 0.5 + 2**-52),
        "certified",
        "verified",
    ),
    (
        "tiny_gain_profitable_boundary",
        ((1, 2), (2, 0), 1),
        (0.5, 0.5 + 2**-51),
        "certified",
        "verified",
    ),
    (
        "tie_alternative_a",
        ((1, 2, 3), (2, 2, 0), 4),
        (0.5, 0.5, 0.5),
        "certified",
        "verified",
    ),
    (
        "tie_alternative_b",
        ((1, 2, 3), (2, 0, 2), 4),
        (0.5, 0.5, 0.5),
        "certified",
        "verified",
    ),
    (
        "zero_adjustment",
        ((1, 2), (1, 1), 2),
        (0.01, 0.01),
        "certified",
        "verified",
    ),
    (
        "binding_budget_inconclusive",
        ((1, 2), (2, 0), 1),
        (0.25, 1.5),
        "inconclusive",
        "verified",
    ),
    (
        "ulp_boundary_certified",
        ((1, 2), (2, 0), 1),
        (0.5, 0.5 + 2**-52),
        "certified",
        "verified",
    ),
    (
        "artifact_guard",
        ((1, 2), (2, 4), 4),
        (2.10000001, 0.6),
        "certified",
        "verified_or_artifact",
    ),
]

ARTIFACT_GUARD_POINT = (2, 4)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify_identities():
    freeze = json.loads(FREEZE.read_text())
    if file_digest(FREEZE) != FREEZE_ID:
        raise ValueError("Original activated execution freeze changed")
    original = ROOT / "data/processed/phase07c-verification-v1/completion-manifest.json"
    if file_digest(original) != SEAL_ID:
        raise ValueError("Original Checkpoint C manifest changed")
    continuation = CONTINUATION / "completion-manifest.json"
    if file_digest(continuation) != CONTINUATION_SEAL_ID:
        raise ValueError("Continuation manifest changed")
    withheld = P08_RECOVERY / "completion-manifest.json"
    if file_digest(withheld) != WITHHELD_SEAL_ID:
        raise ValueError("Withheld-recovery seal changed")
    if file_digest(CONTINUATION / "execution-amendment.json") != TIMEOUT_AMENDMENT_ID:
        raise ValueError("Previous timeout amendment changed")
    return freeze


def verify_amended_sources(freeze, amendment):
    superseded = amendment["corrected_source_sha256"]
    for name, digest in freeze["source_sha256"].items():
        if file_digest(ROOT / name) != superseded.get(name, digest):
            raise ValueError("Frozen or amended source changed: " + name)


def projection():
    rows = r.Ledger(PREVIOUS / "workload.jsonl").records()

    def samples(kind):
        return sorted(
            x["seconds"] for x in rows if x.get("kind") == kind and x["event"] == "finished"
        )

    def p95(kind):
        values = samples(kind)
        return values[math.ceil(0.95 * len(values)) - 1]

    resource = json.loads((CONTINUATION / "resources-research-004.json").read_text())
    native = sum(samples("milp_primary")) + sum(samples("milp_secondary"))
    nonnative = (resource["segment_seconds"] - native) / 1516 * 33864
    primary = p95("milp_primary") * 462
    secondary = p95("milp_secondary") * 470
    tail_cases = math.ceil(0.05 * 470)
    tail = tail_cases * (15 - p95("milp_secondary"))
    metric_seconds = (
        json.loads((CONTINUATION / "resources-metrics-001.json").read_text())["segment_seconds"]
        / 1512
        * 33868
    )
    specialized_mean = sum(samples("specialized")) / len(samples("specialized"))
    baseline_mean = sum(samples("baseline")) / len(samples("baseline"))
    nested = primary + secondary + tail + specialized_mean * 14688 + baseline_mean * 14301
    remaining = (nonnative + primary + secondary + tail + metric_seconds + nested + 600) * 1.25
    remaining_bytes = math.ceil(size(PREVIOUS) / 1516 * 33864) + 64 * 1024**2
    return dict(
        schema="phase07-corrected-protocol-projection-v1",
        remaining_guard_seconds_with_25pct_margin=remaining,
        nonnative_outer_seconds=nonnative,
        primary_p95_seconds=p95("milp_primary"),
        secondary_p95_seconds=p95("milp_secondary"),
        remaining_primary_seconds=primary,
        remaining_secondary_seconds=secondary,
        secondary_tail_cases=tail_cases,
        additional_secondary_tail_seconds=tail,
        independent_metric_seconds=metric_seconds,
        nested_charge_seconds=nested,
        specialized_measured_mean_seconds=specialized_mean,
        baseline_measured_mean_seconds=baseline_mean,
        publication_restart_analysis_reserve_seconds=600,
        remaining_bytes_with_64MiB_evidence=remaining_bytes,
        measured_continuation_bytes=size(PREVIOUS),
        completed_cached_vectors=1516,
        remaining_allocation_vectors=33864,
        estimates_not_guarantees=True,
        limitation=(
            "Nine-day D00 timing/growth may not represent sensitivities or H01; "
            "continuous unchanged guards and no retries after15s timeout apply."
        ),
    )


def verify_overnight_seal():
    if file_digest(EVIDENCE / "completion-manifest.json") != OVERNIGHT_SEAL_ID:
        raise ValueError("Overnight evidence seal changed")


def publish_amendment():
    if git("status", "--porcelain"):
        raise RuntimeError("Publish the corrected source commit first")
    if AMENDMENT.exists():
        raise RuntimeError("Amendment already published; never overwrite a sealed amendment")
    freeze = verify_identities()
    verify_overnight_seal()
    head = git("rev-parse", "HEAD")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", freeze["source_commit"], "HEAD"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    changed = [
        name
        for name in freeze["source_sha256"]
        if file_digest(ROOT / name) != freeze["source_sha256"][name]
    ]
    corrected = {name: file_digest(ROOT / name) for name in sorted(changed)}
    guard_charge = 2351.3142129
    result = dict(
        schema="phase07-corrected-verification-disposition-amendment-v1",
        status="published_activation_requires_validation_matrix_completion",
        published_utc=datetime.now(UTC).isoformat(),
        source_commit=head,
        controller_sha256=file_digest(Path(__file__)),
        controller_binding=(
            "Execution binds to the committed clean checkout of the whole tree, "
            "which includes this controller; controller_sha256 is publication "
            "provenance, not a recurring gate."
        ),
        original_freeze_sha256=FREEZE_ID,
        original_checkpoint_c_manifest_sha256=SEAL_ID,
        original_checkpoint_c_members=232,
        previous_continuation_manifest_sha256=CONTINUATION_SEAL_ID,
        previous_continuation_members=305,
        previous_timeout_amendment_sha256=TIMEOUT_AMENDMENT_ID,
        withheld_recovery_manifest_sha256=WITHHELD_SEAL_ID,
        overnight_evidence_manifest_sha256=OVERNIGHT_SEAL_ID,
        overnight_disposition_sha256=file_digest(EVIDENCE / "validation-disposition.json"),
        protocol_amendment_first_publication_sha256=file_digest(PROTOCOL_AMENDMENT_V1),
        protocol_amendment_revision_sha256=file_digest(PROTOCOL_AMENDMENT_REVISION_1),
        td25_reports=[
            file_digest(ROOT / "docs/research/046-phase07-td25-reference-protocol-correction.md"),
            file_digest(
                ROOT / "docs/research/047-phase07-corrected-protocol-validation-disposition.md"
            ),
        ],
        unchanged_mathematical_formulation=True,
        unchanged_numerical_tolerances=True,
        unchanged_solver_time_limits=dict(primary_seconds=2, secondary_seconds=15),
        unchanged_presolve=True,
        revised_reference_dispositions=dict(
            verified_agreement=(
                "Continue; record the exact evidence actually established and "
                "distinguish numerical agreement, exact objective equality, "
                "adjustment equality, allocation identity and certificate status."
            ),
            numerical_artifact=(
                "An independently established exactly primary-suboptimal return "
                "without genuine contradiction is recorded as numerical-artifact "
                "inconclusive with preserved native status, allocation and exact "
                "reconstruction; no retry; continue subsequent cases; never "
                "classified as verified exact agreement."
            ),
            certificate_inconclusive=(
                "A failed sufficient supporting-price certificate is recorded as "
                "inconclusive, never as suboptimality; other established evidence "
                "is preserved; execution continues unless a genuine contradiction "
                "or another mandatory acceptance failure appears."
            ),
            native_timeout=(
                "Recorded as unresolved numerical reference evidence; invocation "
                "counted; no retry; no timeout increase; incumbent never treated "
                "as verified optimality; continue subsequent cases."
            ),
            native_infeasibility=(
                "With an independently established feasible witness for the "
                "actual submitted constraints, native infeasibility is a numerical "
                "reference failure: preserve matrix, witness and residual "
                "evidence; no retry; continue. A mathematically infeasible "
                "submitted model is a new constraint-construction defect and "
                "stops the affected execution."
            ),
            adjustment_mismatch=(
                "Independently reconstructed mismatches attributable to "
                "numerical artifacts or unestablished exact conclusions are "
                "inconclusive; verified minimum adjustment is never claimed; "
                "genuine primary-optimal lower-adjustment counterexamples stop."
            ),
            genuine_contradiction=(
                "Mandatory hard stop: independently feasible allocations with "
                "strictly better canonical primary objective, primary-optimal "
                "allocations with smaller actual adjustment, invalid specialized "
                "allocations, incorrect conservation or objective reconstruction, "
                "or failures of the accepted proof assumptions. Preserve all "
                "evidence; do not modify scientific semantics."
            ),
        ),
        historical_evidence_preservation=(
            "Reports 046 and 047, all original statuses, exact reconstructions "
            "and the 160-boundary qualifications are preserved unchanged; the "
            "P05 artifact case is not rewritten as verified; the optional "
            "95-case historical upgrade remains unauthorized."
        ),
        cache_and_restart_semantics=(
            "Layered read-only parents from both prior output roots with an "
            "append-only child; corrected secondaries under reference-native-v2, "
            "primaries reused under reference-native-v1; fsynced journals; "
            "interrupted unclosed attempts require disposition; completed "
            "invocations are never repeated."
        ),
        validation_limits=dict(milp_primary=14, milp_secondary=16, lp=0),
        validation_journal_consumed=dict(milp_primary=6, milp_secondary=7),
        research_limits=dict(
            milp_primary=454,
            milp_secondary=461,
            specialized=14688,
            baseline=14301,
            lp=0,
        ),
        approved_cumulative_ceilings=dict(primary=806, secondary=816, total_milp=1622, lp=96),
        actual_cumulative_native=dict(primary=344, secondary=346, total_milp=690, lp=96),
        remaining_authorization=dict(primary=462, secondary=470, total_milp=932, lp=0),
        mandatory_workload_reconciliation=dict(
            validation_remaining=dict(primary=8, secondary=9),
            research_remaining=dict(primary=460, secondary=460),
            total_needed=dict(primary=468, secondary=469, total_milp=937),
            shortfall=dict(
                primary=6,
                total=5,
                statement=(
                    "The complete remaining mandatory workload exceeds the "
                    "remaining primary authorization by exactly the six "
                    "permanently counted defect-consumed primary invocations. "
                    "The shortfall is reported before any further native "
                    "execution; the budget is not increased; execution proceeds "
                    "only to the maximum authorized extent and the final "
                    "research publication will record any unexecuted cases as "
                    "an explicitly incomplete disposition at primary exhaustion."
                ),
            ),
        ),
        p08_recovery_disposition=(
            "The corrected-protocol P08 recovery is accepted evidence and is "
            "not repeated; the case counts as recovered and verified."
        ),
        carried_guard_seconds=guard_charge,
        projection=projection(),
        methodology_unchanged=True,
        scenario_and_evaluation_matrix_unchanged=True,
        owner_authorization=(
            "Owner accepts the overnight report, the TD25 correction, the P08 "
            "recovery and the honest artifact classification, and amends the "
            "validation gate prospectively: correctly classified numerical "
            "artifacts, inconclusive certificates, native timeouts and "
            "witnessed numerical infeasibility are non-blocking dispositions; "
            "genuine contradictions and implementation defects remain hard stops."
        ),
        corrected_source_sha256=corrected,
    )
    write_json(AMENDMENT, result)
    print(
        json.dumps(
            dict(
                amendment_sha256=file_digest(AMENDMENT),
                corrected_source_commit=head,
                corrected_source_files=sorted(corrected),
                projected_cumulative_guard_seconds=guard_charge
                + result["projection"]["remaining_guard_seconds_with_25pct_margin"],
            )
        )
    )


PARENTS = (
    ROOT / "data/processed/phase07-final-v1",
    ROOT / "data/processed/phase07-final-v2",
    SUPERSEDED_OUTPUT,
    ROOT / "data/processed/phase07c-overnight-v1",
)


class RunGuard:
    """Time-shifted view of the live guard for run_job, with full delegation.

    run_job checks its own time budget through ``started`` and calls
    ``check``; the reference layer additionally samples memory and reads the
    live breach, so every guard member must delegate to the real worker guard.
    """

    def __init__(self, guard, offset):
        self._guard = guard
        self.started = guard.started - offset

    def check(self, *args, **kwargs):
        return self._guard.check(*args, **kwargs)

    def sample(self):
        return self._guard.sample()

    @property
    def breach(self):
        return self._guard.breach


def _cache_file(parent, kind):
    """Resolve a parent cache file, honoring the validation root's naming.

    The overnight validation evidence root stores its reference cache as
    validation-reference-cache.jsonl; resolving the generic name there would
    silently load an empty parent and repeat completed invocations.
    """
    if parent == EVIDENCE:
        return parent / f"validation-{kind}-cache.jsonl"
    return parent / (kind + "-cache.jsonl")


class Layered:
    """Read-only layered parents with an append-only child cache.

    Both prior output roots are parents: the original Checkpoint C root holds
    the earliest allocations, reference primaries and evaluations, while the
    continuation root holds its successors. Missing either parent would force
    needless fresh native invocations for historical cases. Known duplicate
    keys occur only in the validation child cache through the six disclosed
    defect-consumed primary invocations; they are reconciled and recorded
    rather than silently accepted.
    """

    def __init__(self, kind, child_path, *, allow_known_duplicates=False):
        self.parents = [r.Cache(_cache_file(parent, kind)) for parent in PARENTS]
        self.child = r.Cache(child_path)
        self.duplicates = {}
        for parent in self.parents:
            shared = parent.values.keys() & self.child.values.keys()
            if shared and not allow_known_duplicates:
                raise ValueError("Recovery case duplicated across generations")
            for key in shared:
                self.duplicates[key] = dict(
                    child_sha256=self.child.values[key]["sha256"],
                    parent_sha256=parent.values[key]["sha256"],
                    note="disclosed repeat invocation reconciled across roots",
                )
        self.values = self.child.values
        for parent in self.parents:
            self.values = {**parent.values, **self.values}

    def get(self, key):
        if key in self.child.values:
            return self.child.get(key)
        for parent in self.parents:
            if key in parent.values:
                return parent.get(key)
        raise KeyError(key)

    def put(self, key, value):
        if key in self.values:
            raise ValueError("Completed recovery work cannot be overwritten")
        self.child.put(key, value)
        self.values[key] = self.child.values[key]


def check_reference(problem, values, canonical, key, journal, cache, guard):
    """Revised owner dispositions: only genuine contradictions block execution.

    Numerical artifacts, inconclusive certificates, native timeouts, witnessed
    numerical infeasibility and adjustment mismatches are recorded honestly and
    execution continues. A genuine exact counterexample of the specialized
    algorithm hard-stops with preserved evidence.
    """
    import numpy as np
    from scipy.optimize import milp

    def solve(costs, **kwargs):
        stage = "milp_primary" if np.any(costs < 0) else "milp_secondary"
        domain = "reference-native-v1" if stage == "milp_primary" else "reference-native-v2"
        case = identity(domain, [key, stage, kwargs["options"]])
        if case in cache.values:
            raw = cache.get(case)
            return SimpleNamespace(
                status=raw["status"],
                message=raw["message"],
                fun=float.fromhex(raw["fun"]) if raw["fun"] is not None else None,
                x=np.array([float.fromhex(v) for v in raw["x"]]) if raw["x"] is not None else None,
            )
        guard.sample()
        if guard.breach:
            raise RuntimeError(guard.breach)
        expected = 2.0 if stage == "milp_primary" else 15.0
        if kwargs["options"]["time_limit"] != expected:
            raise ValueError("Unapproved native time limit")
        with journal.call(stage, case) as record:
            result = milp(costs, **kwargs)
            record["case_id"] = case
            record["solver_status"] = int(result.status)
            raw = {
                "status": int(result.status),
                "message": str(result.message),
                "fun": float(result.fun).hex()
                if getattr(result, "fun", None) is not None
                else None,
                "x": [float(v).hex() for v in result.x]
                if getattr(result, "x", None) is not None
                else None,
                "options": kwargs["options"],
                "mip_gap": float(result.mip_gap).hex()
                if getattr(result, "mip_gap", None) is not None
                else None,
                "mip_node_count": int(result.mip_node_count)
                if getattr(result, "mip_node_count", None) is not None
                else None,
            }
            cache.put(case, raw)
            if result.status != 0:
                record["status"] = "solver_nonoptimal"
            return result

    checks = r.reference(problem, values, canonical, solver=solve)
    evidence = [asdict(v) for v in checks]
    if any(v.classification == "counterexample" for v in checks):
        r.block(
            "Genuine reference counterexample; stop and preserve evidence",
            case_id=key,
            reference=evidence,
        )
    primary = checks[0]
    secondary = checks[1] if len(checks) > 1 else None
    if secondary is not None:
        if secondary.classification == "verified" and primary.classification == "verified":
            disposition = "verified"
        elif secondary.classification == "verified":
            disposition = "verified_secondary_primary_qualified"
        elif secondary.classification == "numerical_artifact":
            disposition = "numerical_artifact_inconclusive"
        elif secondary.classification == "adjustment_mismatch":
            disposition = "adjustment_mismatch_inconclusive"
        elif secondary.status == 1:
            disposition = "native_timeout_unresolved"
        elif secondary.status == 2:
            disposition = "native_infeasibility_numerical_failure"
        else:
            disposition = "native_failure_unresolved"
    elif primary.status == 1:
        disposition = "native_timeout_unresolved"
    elif primary.status == 2:
        disposition = "native_infeasibility_numerical_failure"
    else:
        disposition = "native_failure_unresolved"
    for row in evidence:
        row["disposition"] = disposition
    if disposition == "native_infeasibility_numerical_failure":
        for row in evidence:
            row["feasible_witness_note"] = (
                "The canonical allocation exactly satisfies the actual submitted "
                "one-sided primary-preservation row, so native infeasibility is a "
                "numerical reference failure, not a mathematical one."
            )
    return evidence


def carried_journal(path, carry, limits):
    if not path.exists():
        Ledger(path)._append(
            dict(
                event="carried_forward",
                freeze_id=FREEZE_ID,
                seconds=carry,
                historical_primary=HISTORICAL_PRIMARY,
                historical_secondary=HISTORICAL_SECONDARY,
                historical_lp=HISTORICAL_LP,
            )
        )
    return r.Journal(path, FREEZE_ID, carry, limits)


def find_historical_cases(case_ids, caches):
    found = {}
    for cache in caches:
        for key in cache.values:
            decision = r.restore_decision(cache.get(key))
            case = identity(
                "final-reference-v1",
                [
                    FREEZE_ID,
                    "D00",
                    decision.policy,
                    decision.epoch.target.isoformat(),
                    decision.reference_id,
                    decision.input_id,
                    decision.id,
                ],
            )
            if case in case_ids and case not in found:
                found[case] = decision
                if len(found) == len(case_ids):
                    return found
    return found


def validate():
    amendment = json.loads(AMENDMENT.read_text())
    if git("status", "--porcelain"):
        raise RuntimeError("Validation requires a clean committed checkout")
    if not git("grep", file_digest(AMENDMENT), "HEAD", "--", "docs/"):
        raise RuntimeError("Commit amendment identity before native validation")
    verify_identities()
    results_path = EVIDENCE / "validation-results.json"
    if results_path.exists():
        raise RuntimeError("Validation results already exist; never rerun completed validation")
    r.OUTPUT = FINAL
    historical_expected = {
        "blocked_p08": ("verified",),
        "below_floor_recovered_p06": ("verified",),
        "below_floor_smallest_gap": ("verified",),
        "below_floor_largest_gap": ("verified",),
        "above_floor_case_a": ("verified",),
        "above_floor_case_b": ("verified",),
        "certificate_inconclusive_a": ("numerical_artifact_inconclusive",),
        "certificate_inconclusive_b": (
            "verified",
            "verified_secondary_primary_qualified",
            "numerical_artifact_inconclusive",
            "adjustment_mismatch_inconclusive",
        ),
    }
    allocation_caches = [
        r.Cache(parent / "allocation-cache.jsonl")
        for parent in (ROOT / "data/processed/phase07-final-v1", PREVIOUS)
    ]
    attempt = len(list(EVIDENCE.glob("resources-validation-[0-9]*.json"))) + 1
    with (
        ownership(ROOT / "data/operations/phase06/host.lock"),
        monitored(ROOT, EVIDENCE / f"resources-validation-{attempt:02d}.json") as guard,
    ):
        journal = carried_journal(
            EVIDENCE / "validation-workload.jsonl",
            amendment["carried_guard_seconds"],
            amendment["validation_limits"],
        )
        cache = Layered(
            "reference",
            EVIDENCE / "validation-reference-cache.jsonl",
            allow_known_duplicates=True,
        )
        guard.check(admission=True, remaining_bytes=64 * 1024**2)
        rows = []
        gate = dict(cases=0, counterexamples=0, surprises=0, dispositions={})
        _, inputs, outcomes = r.sources()
        historical = find_historical_cases(
            {case_id for _, case_id, _, _ in HISTORICAL_VALIDATION}, allocation_caches
        )
        with r.connection(ROOT / "data/tmp/phase07/overnight-validation") as con:
            for kind, case_id, policy, target in HISTORICAL_VALIDATION:
                decision = historical.get(case_id)
                if decision is None:
                    raise ValueError("Historical validation case unavailable: " + case_id)
                if decision.policy != policy or decision.epoch.target.isoformat() != target:
                    raise ValueError("Historical case metadata mismatch: " + case_id)
                reference = r.saved_reference(inputs["statistics"], r.FULL, "D00")
                forecast = r.read_forecasts(
                    con, decision.epoch, inputs["ml"], inputs["statistical"], inputs["uncertainty"]
                )[r.SOURCES[decision.policy]]
                if forecast.id != decision.input_id or reference.id != decision.reference_id:
                    raise ValueError("Historical case input/reference changed: " + case_id)
                evidence = check_reference(
                    reference.problem,
                    forecast.complete(),
                    decision.solution,
                    case_id,
                    journal,
                    cache,
                    guard,
                )
                disposition = evidence[-1]["disposition"]
                gate["cases"] += 1
                gate["dispositions"][disposition] = gate["dispositions"].get(disposition, 0) + 1
                if disposition == "counterexample":
                    gate["counterexamples"] += 1
                if disposition not in historical_expected[kind]:
                    gate["surprises"] += 1
                rows.append(
                    dict(
                        kind=kind,
                        case_id=case_id,
                        policy=policy,
                        target=target,
                        primary_reused=True,
                        expected_dispositions=list(historical_expected[kind]),
                        disposition=disposition,
                        evidence=evidence,
                    )
                )
            for name, (
                zones,
                ref,
                budget,
            ), values, expected_certificate, expected in SYNTHETIC_VALIDATION:
                problem = Problem(zones, ref, budget, Fraction(1, 10))
                canonical = optimize(problem, values)
                certificate = certify_floor(problem, values, canonical.allocation)
                if ("certified" if certificate["certified"] else "inconclusive") != (
                    expected_certificate
                ):
                    raise ValueError("Synthetic certificate expectation failed: " + name)
                case_id = identity("protocol-validation-v1", [name])
                expected_dispositions = (
                    ("verified", "numerical_artifact_inconclusive")
                    if expected == "verified_or_artifact"
                    else ("verified",)
                )
                record = dict(
                    kind="synthetic_" + name,
                    case_id=case_id,
                    certificate=expected_certificate,
                    expected_dispositions=list(expected_dispositions),
                    exact_floor=[
                        str(certificate["floor"].numerator),
                        str(certificate["floor"].denominator),
                    ],
                )
                if name == "artifact_guard":
                    artifact = assess(problem, values, ARTIFACT_GUARD_POINT)
                    record["designed_artifact"] = dict(
                        allocation=ARTIFACT_GUARD_POINT,
                        adjustment=artifact.adjustment,
                        exact_cost_gap_to_floor=[
                            str(
                                (
                                    submitted_cost(problem, values, ARTIFACT_GUARD_POINT)
                                    - certificate["floor"]
                                ).numerator
                            ),
                            str(
                                (
                                    submitted_cost(problem, values, ARTIFACT_GUARD_POINT)
                                    - certificate["floor"]
                                ).denominator
                            ),
                        ],
                        note=(
                            "A tolerance-admitted return of this point must classify as a "
                            "numerical artifact; a canonical return verifies. Both are honest."
                        ),
                    )
                evidence = check_reference(
                    problem, values, canonical, case_id, journal, cache, guard
                )
                disposition = evidence[-1]["disposition"]
                gate["cases"] += 1
                gate["dispositions"][disposition] = gate["dispositions"].get(disposition, 0) + 1
                if disposition == "counterexample":
                    gate["counterexamples"] += 1
                if disposition not in expected_dispositions:
                    gate["surprises"] += 1
                record["disposition"] = disposition
                record["evidence"] = evidence
                rows.append(record)
        passed = (
            gate["cases"] == 16
            and gate["counterexamples"] == 0
            and gate["surprises"] == 0
            and rows[0]["disposition"] == "verified"
        )
        write_json(
            results_path,
            dict(
                schema="phase07-corrected-protocol-validation-matrix-v2",
                status="matrix_complete_honest_dispositions" if passed else "failed",
                revised_gate=(
                    "Correctly classified numerical artifacts and inconclusive "
                    "certificates are non-blocking honest dispositions; genuine "
                    "counterexamples and classifier surprises block."
                ),
                gate=gate,
                amendment_sha256=file_digest(AMENDMENT),
                journal=dict(
                    path=str(EVIDENCE / "validation-workload.jsonl"),
                    charged_seconds=journal.charged,
                    counts=dict(journal.counts),
                ),
                p08_recovery=(
                    "recovered_verified"
                    if rows[0]["disposition"] == "verified"
                    else rows[0]["disposition"]
                ),
                disclosed_duplicate_cache_keys=sorted(cache.duplicates),
                cases=rows,
            ),
        )
        guard.check()
        status = "matrix_complete_honest_dispositions" if passed else "failed"
        print(json.dumps(dict(status=status, gate=gate)))


def configure(amendment):
    r.OUTPUT = OUTPUT
    r.EVIDENCE = EVIDENCE
    r.check_reference = check_reference
    original_configuration = r.group_configuration

    def configuration(group, freeze, freeze_id):
        return {
            **original_configuration(group, freeze, freeze_id),
            "verification_protocol_amendment_sha256": file_digest(AMENDMENT),
            "execution_controller_commit": amendment["source_commit"],
            "secondary_seconds": 15,
            "primary_seconds": 2,
        }

    r.group_configuration = configuration


def research_charge_and_limits(amendment):
    """Carry and per-kind limits derived from the superseded predecessor run.

    The predecessor output root was published with unresolved reference rows
    through a guard-delegation defect; its scientific allocations, evaluations
    and journals remain valid cached evidence. The successor root carries its
    full guard charge and receives only the per-kind invocations it still
    owes, so no authorization is reset and no completed call can repeat.
    """
    journal_path = SUPERSEDED_OUTPUT / "workload.jsonl"
    records = Ledger(journal_path).records() if journal_path.exists() else []
    charge = sum(record.get("seconds", 0) for record in records)
    counts = Counter(record["kind"] for record in records if record["event"] == "started")
    limits = {
        kind: max(amendment["research_limits"][kind] - counts.get(kind, 0), 0)
        if kind in amendment["research_limits"]
        else 0
        for kind in ("milp_primary", "milp_secondary", "specialized", "baseline")
    }
    limits["lp"] = 0
    return charge, limits, dict(counts)


def initialize(freeze, amendment, carry, limits=None):
    OUTPUT.mkdir(exist_ok=True)
    marker_path = OUTPUT / "inheritance.json"
    if not marker_path.exists():
        for group in freeze["policies"]:
            if (OUTPUT / group).exists():
                raise RuntimeError("Interrupted inheritance requires explicit disposition")
        inherited = {}
        for group in freeze["policies"]:
            source = PREVIOUS / group
            if not source.exists():
                continue
            Publication(OUTPUT / group, r.group_configuration(group, freeze, FREEZE_ID))
            for marker in sorted(source.glob("*/partition.json")):
                Publication._verify_partition(marker.parent)
                shutil.copytree(marker.parent, OUTPUT / group / marker.parent.name)
                inherited[marker.parent.name] = file_digest(marker)
        write_json(
            marker_path,
            dict(
                original_seal_sha256=SEAL_ID,
                continuation_manifest_sha256=CONTINUATION_SEAL_ID,
                amendment_sha256=file_digest(AMENDMENT),
                inherited_partitions=inherited,
                partitions_reexecuted=0,
                cached_vectors_reused=6384,
            ),
        )
    journal = carried_journal(
        OUTPUT / "workload.jsonl", carry, limits or amendment["research_limits"]
    )
    if not any(row["event"] == "corrected_protocol_boundary" for row in journal.records()):
        journal.append(
            dict(
                event="corrected_protocol_boundary",
                cumulative_primary=HISTORICAL_PRIMARY,
                cumulative_secondary=HISTORICAL_SECONDARY,
                historical_lp=HISTORICAL_LP,
                predecessor_ledger_sha256=file_digest(PREVIOUS / "workload.jsonl"),
                amendment_sha256=file_digest(AMENDMENT),
                validation_charged_seconds=validation_seconds(),
                superseded_predecessor_root=SUPERSEDED_OUTPUT.relative_to(ROOT).as_posix()
                if SUPERSEDED_OUTPUT.exists()
                else None,
            )
        )
    return journal


def validation_seconds():
    records = Ledger(EVIDENCE / "validation-workload.jsonl").records()
    return sum(
        record.get("seconds", 0) for record in records if record["event"] != "carried_forward"
    )


def measured_remaining_bytes():
    """Fresh measured remaining-publication growth from the newest output root.

    The per-vector basis is the newest root's own new content divided by its
    published vectors, applied to the actual remaining vector population,
    plus the accepted evidence reserve. This replaces the amendment's stale
    mixed-basis estimate at admission, exactly as the assignment requires:
    recalculate using actual retained measurements.
    """
    inherited = json.loads((PREVIOUS / "inheritance.json").read_text())["partition_hashes"]
    inherited_bytes = sum(size(PREVIOUS / "D00" / name) for name in inherited)
    per_vector = (size(PREVIOUS) - inherited_bytes) / 6384
    return math.ceil(per_vector * 28996) + 64 * 1024**2


def measured_projection(limits, metric_seconds):
    """Fresh measured remaining-guard projection from live journal means.

    Uses actual per-kind mean durations from the research and validation
    journals applied to the still-owed invocation counts, plus explicit
    fifteen-second secondary tail exposure, the independent metric allowance
    and a twenty-five percent margin. Limits and allowances are unchanged;
    only the stale mixed-denominator estimate is replaced, as the assignment
    requires at admission.
    """

    def mean(records, kind):
        values = [
            record["seconds"]
            for record in records
            if record.get("kind") == kind
            and record["event"] == "finished"
            and record.get("status") != "failed"
        ]
        return sum(values) / len(values) if values else None

    validation = Ledger(EVIDENCE / "validation-workload.jsonl").records()
    research_path = OUTPUT / "workload.jsonl"
    research = Ledger(research_path).records() if research_path.exists() else []
    predecessor_path = SUPERSEDED_OUTPUT / "workload.jsonl"
    if predecessor_path.exists():
        research = research + Ledger(predecessor_path).records()
    means = dict(
        specialized=mean(research, "specialized"),
        baseline=mean(research, "baseline"),
        milp_primary=mean(validation, "milp_primary"),
        milp_secondary=mean(validation, "milp_secondary"),
    )
    native = (means["milp_primary"] or 0.35) * limits["milp_primary"] + (
        means["milp_secondary"] or 1.2
    ) * limits["milp_secondary"]
    tail = math.ceil(0.05 * max(limits["milp_secondary"], 0)) * 15
    nested = (
        native
        + tail
        + (means["specialized"] or 0.26) * limits["specialized"]
        + (means["baseline"] or 0.11) * limits["baseline"]
    )
    metric_remaining = metric_seconds * 28996 / 33868
    future = 1.25 * (nested + metric_remaining + 600)
    return future, means


def admit():
    amendment = json.loads(AMENDMENT.read_text())
    validation = json.loads((EVIDENCE / "validation-results.json").read_text())
    if validation["status"] != "matrix_complete_honest_dispositions":
        raise RuntimeError(
            "Corrected-protocol validation matrix did not complete; research is not admitted"
        )
    if validation["gate"]["counterexamples"] or validation["gate"]["surprises"]:
        raise RuntimeError("Validation reported blocking outcomes; research is not admitted")
    freeze = verify_identities()
    verify_amended_sources(freeze, amendment)
    if git("status", "--porcelain"):
        raise RuntimeError("Admission requires a clean committed checkout")
    predecessor_charge, research_limits, predecessor_counts = research_charge_and_limits(amendment)
    carry = amendment["carried_guard_seconds"] + validation_seconds() + predecessor_charge + 5
    with ownership(ROOT / "data/operations/phase06/host.lock"):
        projected, means = measured_projection(
            research_limits,
            amendment["projection"]["independent_metric_seconds"],
        )
        if carry + projected >= 14400:
            raise RuntimeError("Corrected cumulative runtime projection does not fit")
        retained = sum(size(path) for path in (ROOT / "data/processed").glob("phase07*"))
        remaining_bytes = measured_remaining_bytes()
        conservative = retained + 2 * remaining_bytes
        if conservative >= 1024**3:
            raise RuntimeError("Separate retained storage admission failed")
        if conservative + 1024**3 >= 0.9 * 3 * 1024**3:
            raise RuntimeError("Aggregate storage admission failed")
        configure(amendment)
        initialize(freeze, amendment, carry, research_limits)
        write_json(
            FINAL / "admission-v4.json",
            dict(
                schema="phase07-corrected-protocol-admission-v3",
                status="admitted",
                carried_guard_seconds=carry,
                projected_cumulative_guard_seconds=carry + projected,
                measured_projection_means=means,
                conservative_retained_bytes=conservative,
                retained_bytes_now=retained,
                measured_remaining_bytes=remaining_bytes,
                stale_amendment_estimate_bytes=amendment["projection"][
                    "remaining_bytes_with_64MiB_evidence"
                ],
                projection_correction=(
                    "The amendment's storage estimate mixed the newest root's full "
                    "size with the original vector denominator. Admission uses the "
                    "assignment-required fresh measured basis; guards and caps are "
                    "unchanged."
                ),
                superseded_predecessor=dict(
                    output_root=SUPERSEDED_OUTPUT.relative_to(ROOT).as_posix(),
                    guard_charge_seconds=predecessor_charge,
                    consumed_counts=predecessor_counts,
                    reason=(
                        "The predecessor research run published its new partitions "
                        "with unresolved reference rows through a guard-delegation "
                        "defect; no native solver call was consumed and every "
                        "scientific allocation and evaluation remains valid cached "
                        "evidence. The successor root republishes from those caches "
                        "with corrected reference verification; the predecessor "
                        "publication is retained as negative evidence."
                    ),
                ),
                validation_charged_seconds=validation_seconds(),
                validation_dispositions=validation["gate"]["dispositions"],
                supervisor_verification=dict(
                    clean_checkout_pause_gate=(
                        "active per segment admission; dirty trees pause the launcher"
                    ),
                    corrected_sampling=(
                        "owned full process tree; shared pages conservatively summed"
                    ),
                    first_worker_pending=True,
                    historical_limitation=(
                        "The earlier external shim-sampling limitation remains a disclosed "
                        "historical record; it is not erased by this verification."
                    ),
                ),
                training_ledger="55/55",
            ),
        )
        print(
            json.dumps(
                dict(
                    status="admitted",
                    carried_guard_seconds=carry,
                    projected_cumulative=carry + projected,
                    conservative_retained_bytes=conservative,
                )
            )
        )


def segment(number):
    amendment = json.loads(AMENDMENT.read_text())
    if git("status", "--porcelain"):
        raise RuntimeError("Corrected-protocol research requires a clean committed checkout")
    if not git("grep", file_digest(AMENDMENT), "HEAD", "--", "docs/"):
        raise RuntimeError("Commit amendment identity before execution")
    if (OUTPUT / "blocker.json").exists():
        raise RuntimeError("Retained blocker prohibits further work")
    with (
        ownership(ROOT / "data/operations/phase06/host.lock"),
        monitored(ROOT, FINAL / f"resources-research-{number:03}.json") as guard,
    ):
        freeze = verify_identities()
        configure(amendment)
        guard.check(
            admission=True,
            remaining_bytes=amendment["projection"]["remaining_bytes_with_64MiB_evidence"],
        )
        predecessor_charge, research_limits, _ = research_charge_and_limits(amendment)
        carry = amendment["carried_guard_seconds"] + validation_seconds() + predecessor_charge + 5
        journal = initialize(freeze, amendment, carry, research_limits)
        with journal.call("segment", f"overnight-{number}"):
            journal.append(dict(event="worker_startup", seconds=perf_counter() - STARTED))
            journal.append(
                dict(
                    event="worker_overhead_reserve",
                    seconds=1,
                    reason="interpreter/stdlib startup and guard-close reserve",
                )
            )
            try:
                verify_amended_sources(freeze, amendment)
                for artifact in freeze["artifacts"].values():
                    if file_digest(ROOT / artifact["path"]) != artifact["sha256"]:
                        raise ValueError("Frozen scientific artifact changed")
                for name, digest in freeze["dependency_lock_sha256"].items():
                    if file_digest(ROOT / name) != digest:
                        raise ValueError("Frozen dependency lock changed")
                caches = {
                    kind: Layered(
                        kind,
                        OUTPUT / (kind + "-cache.jsonl"),
                        allow_known_duplicates=(kind == "reference"),
                    )
                    for kind in ("allocation", "reference", "evaluation")
                }
                _, inputs, outcomes = r.sources()
                cases = {tuple(case) for case in freeze["reference_cases"]}
                with r.connection(ROOT / "data/tmp/phase07/overnight") as con:
                    for job in freeze["jobs"]:
                        if perf_counter() - guard.started > 210:
                            break
                        if not r.run_job(
                            job,
                            freeze,
                            FREEZE_ID,
                            inputs,
                            outcomes,
                            con,
                            journal,
                            caches,
                            RunGuard(guard, 25),
                            cases,
                        ):
                            break
                for group in freeze["policies"]:
                    path = OUTPUT / group
                    jobs = [j for j in freeze["jobs"] if j["group"] == group]
                    if (
                        path.exists()
                        and not (path / "manifest.json").exists()
                        and all((path / j["partition"] / "partition.json").exists() for j in jobs)
                    ):
                        if perf_counter() - guard.started > 210:
                            break
                        Publication(
                            path, r.group_configuration(group, freeze, FREEZE_ID), resume=True
                        ).complete()
                guard.check()
            except BaseException as exc:
                if not (OUTPUT / "blocker.json").exists():
                    write_json(
                        OUTPUT / "blocker.json",
                        dict(reason=str(exc)[:1000], kind=type(exc).__name__),
                    )
                raise
        counts = dict(journal.counts)
        print(
            json.dumps(
                dict(
                    segment=number,
                    complete=all(
                        (OUTPUT / group / "manifest.json").exists() for group in freeze["policies"]
                    ),
                    new_counts=counts,
                    charged_seconds=journal.charged,
                )
            )
        )


def launch(start_number):
    amendment = json.loads(AMENDMENT.read_text())
    p = amendment["projection"]
    measured_base = measured_remaining_bytes()
    _, derived_limits, _ = research_charge_and_limits(amendment)
    began = perf_counter()
    jobs = []

    def status():
        path = OUTPUT / "workload.jsonl"
        records = Ledger(path).records() if path.exists() else []
        counts = Counter(v["kind"] for v in records if v["event"] == "started")
        charge = sum(v.get("seconds", 0) for v in records)
        remaining = {
            k: derived_limits[k] - counts[k]
            for k in ("specialized", "baseline", "milp_primary", "milp_secondary")
        }
        future, means = measured_projection(remaining, p["independent_metric_seconds"])
        projection_basis = dict(
            means=means,
            note=(
                "Fresh measured per-kind means from the live research and "
                "validation journals replace the amendment's stale p95 "
                "mixed-denominator basis; limits are unchanged."
            ),
        )
        bytes_remaining = math.ceil(
            (measured_base - 64 * 1024**2)
            * (remaining["specialized"] + remaining["baseline"])
            / 29000
            + 64 * 1024**2
        )
        retained = sum(size(d) for d in (ROOT / "data/processed").glob("phase07*"))
        temporary = sum(size(d) for d in (ROOT / "data/tmp").glob("phase07*"))
        from flowcast.forecasting.ml_resources import system_memory

        available = system_memory()
        return dict(
            counts=dict(counts),
            charged_seconds=charge,
            remaining=remaining,
            projected_cumulative_guard_seconds=charge + future,
            projection_basis=projection_basis,
            retained_bytes=retained,
            temporary_bytes=temporary,
            conservative_retained_bytes=retained + 2 * bytes_remaining,
            available_bytes=available,
            status_porcelain=git("status", "--porcelain"),
            completed_groups=[
                g
                for g in ("D00", "D01", "D02", "D03", "D04", "D05", "D06", "D07", "S01", "H01")
                if (OUTPUT / g / "manifest.json").exists()
            ],
            published_parts=len(list(OUTPUT.glob("*/*/partition.json"))),
        )

    for number in range(start_number, start_number + 100):
        if (OUTPUT / "blocker.json").exists():
            break
        current = status()
        if len(current["completed_groups"]) == 10:
            break
        if current["status_porcelain"]:
            with (FINAL / f"launcher-clean-checkout-pause-{number:03}.json").open(
                "x", encoding="utf-8"
            ) as stream:
                json.dump(dict(segment=number, paused=True, **current), stream, indent=2)
            print(json.dumps(dict(segment=number, paused="clean_checkout_gate")))
            break
        if (
            current["projected_cumulative_guard_seconds"] >= 14400
            or current["conservative_retained_bytes"] >= 1024**3
            or current["conservative_retained_bytes"] + 1024**3 >= 0.9 * 3 * 1024**3
            or current["temporary_bytes"] > 1024**3
            or shutil.disk_usage(ROOT).free < 30 * 1024**3
            or current["available_bytes"] < 3 * 1024**3
        ):
            with (FINAL / f"launcher-admission-block-{number:03}.json").open(
                "x", encoding="utf-8"
            ) as stream:
                json.dump(current, stream, indent=2)
            print(json.dumps(dict(segment=number, blocked="resource_admission")))
            break
        with (FINAL / "launcher-admissions.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(dict(segment=number, **current)) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        path = FINAL / f"research-segment-{number:03}.log"
        env = {
            **os.environ,
            "OMP_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
        }
        import psutil

        from flowcast.forecasting.ml_resources import system_memory

        worker_start = perf_counter()
        breach = None
        minimum = system_memory()
        peak = 0
        with path.open("xb") as log:
            child = subprocess.Popen(
                [
                    str(ROOT / "apps/backend/.venv/Scripts/python.exe"),
                    "-B",
                    "scripts/overnight_decision_research.py",
                    "--segment",
                    str(number),
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                env=env,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            owned = psutil.Process(child.pid)
            while child.poll() is None:
                minimum = min(minimum, system_memory())
                try:
                    tree = [owned, *owned.children(recursive=True)]
                    peak = max(
                        peak, sum(proc.memory_info().rss for proc in tree if proc.is_running())
                    )
                except psutil.Error:
                    pass
                if (
                    minimum < 3 * 1024**3
                    or peak > 6 * 1024**3
                    or perf_counter() - worker_start > 300
                ):
                    breach = "external_worker_resource_guard"
                    for descendant in reversed(owned.children(recursive=True)):
                        if descendant.is_running():
                            descendant.terminate()
                    child.terminate()
                    break
                sleep(0.1)
            code = child.wait(timeout=15)
        record = dict(
            segment=number,
            pid=child.pid,
            exit_code=code,
            wall_seconds=perf_counter() - worker_start,
            minimum_available=minimum,
            sampled_worker_tree_peak_rss=peak,
            sampling_scope=(
                "owned redirector and native descendants; shared pages conservatively summed"
            ),
            breach=breach,
        )
        with (FINAL / f"launcher-worker-{number:03}.json").open("x", encoding="utf-8") as stream:
            json.dump(record, stream, indent=2)
        jobs.append(record)
        print(json.dumps(record), flush=True)
        if code or breach:
            break
    final = status()
    final["launcher_wall_seconds"] = perf_counter() - began
    final["workers"] = jobs
    final["blocker_exists"] = (OUTPUT / "blocker.json").exists()
    with (FINAL / f"launcher-final-{start_number:03}.json").open("x", encoding="utf-8") as (stream):
        json.dump(final, stream, indent=2)
    print(json.dumps(final), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--amendment", action="store_true")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--admit", action="store_true")
    parser.add_argument("--segment", type=int)
    parser.add_argument("--launch", type=int)
    args = parser.parse_args()
    EVIDENCE.mkdir(exist_ok=True)
    FINAL.mkdir(exist_ok=True)
    if args.amendment:
        publish_amendment()
    elif args.validate:
        validate()
    elif args.admit:
        admit()
    elif args.segment is not None:
        segment(args.segment)
    elif args.launch is not None:
        launch(args.launch)
    else:
        parser.error("Choose --amendment, --validate, --admit, --segment N or --launch N")


if __name__ == "__main__":
    main()
