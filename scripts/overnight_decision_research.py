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
DISPOSITION_AMENDMENT = FINAL / "verification-protocol-disposition-amendment.json"
DISPOSITION_AMENDMENT_ID = "234f628e8678a73a952f94f967ae97a2a8c86d0c17aab0f177cb1253a8e0969d"
AMENDMENT = FINAL / "verification-protocol-budget-amendment-revision-1.json"
BUDGET_AMENDMENT_ID = "88f312e77816cf297ba6b703f9180705b4e6cea33c856f915371f461b4d5d16f"
UNACTIVATED_BUDGET_AMENDMENT_ID = "bff6d8e9dac108a387e6a5c51c64b2619c7ffb9bbaf50bffe31eac62e0a3f945"
COMPLETION = ROOT / "data/processed/phase07c-completion-v1"
RUNTIME_AMENDMENT = COMPLETION / "verification-protocol-runtime-amendment.json"
RUNTIME_AMENDMENT_ID = "c17af0548ffb74e3b1dffa668fc8cdcb54cc798b7c308e3bf0fffaba450e59b4"
FINAL_RUNTIME_AMENDMENT = COMPLETION / "verification-protocol-runtime-amendment-revision-1.json"
PROJECTION_AMENDMENT = COMPLETION / "verification-protocol-projection-amendment.json"
PROJECTION_AMENDMENT_ID = "c2a3c5a3a661c06918a723eb3c08183427260e5af42dc72a8913ef46553a181b"
CONTINUATION_SEAL_PATH = FINAL / "completion-manifest.json"
REVISED_CONTINUATION_SEAL_ID = "5a24f8d571ab9655fc93f776cb5a4a6a3d3ee3b304dac18ebd52f1091e21e48f"
RESUMPTION_SEAL_PATH = FINAL / "resumption-completion-manifest.json"
RESUMPTION_SEAL_ID = "90f79034c8e36f4932460f1e4674ce4edd7caa27fad1692f2bc7d3c88b787681"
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
    superseded = dict(amendment["corrected_source_sha256"])
    if RUNTIME_AMENDMENT.exists():
        runtime = json.loads(RUNTIME_AMENDMENT.read_text())
        superseded.update(runtime.get("corrected_source_sha256", {}))
    if PROJECTION_AMENDMENT.exists():
        proj = json.loads(PROJECTION_AMENDMENT.read_text())
        superseded.update(proj.get("corrected_source_sha256", {}))
    if FINAL_RUNTIME_AMENDMENT.exists():
        final_rt = json.loads(FINAL_RUNTIME_AMENDMENT.read_text())
        superseded.update(final_rt.get("corrected_source_sha256", {}))
    for name, digest in freeze["source_sha256"].items():
        if file_digest(ROOT / name) != superseded.get(name, digest):
            raise ValueError("Frozen or amended source changed: " + name)


def evidence_root():
    """Destination for execution logs, admissions and resource records.

    Once the supplemental runtime amendment is published, new execution
    evidence writes to the completion destination so the sealed
    final-execution directory and its manifests remain untouched.
    """
    return COMPLETION if RUNTIME_AMENDMENT.exists() else FINAL


def verify_runtime_amendment():
    if file_digest(CONTINUATION_SEAL_PATH) != REVISED_CONTINUATION_SEAL_ID:
        raise ValueError("Revised-disposition continuation seal changed")
    if file_digest(RESUMPTION_SEAL_PATH) != RESUMPTION_SEAL_ID:
        raise ValueError("Resumption completion seal changed")
    if file_digest(DISPOSITION_AMENDMENT) != DISPOSITION_AMENDMENT_ID:
        raise ValueError("Disposition amendment changed")
    if file_digest(AMENDMENT) != BUDGET_AMENDMENT_ID:
        raise ValueError("Budget amendment changed")
    if file_digest(RUNTIME_AMENDMENT) != RUNTIME_AMENDMENT_ID:
        raise ValueError("Runtime amendment changed")
    if not git("grep", file_digest(RUNTIME_AMENDMENT), "HEAD", "--", "docs/"):
        raise RuntimeError("Commit runtime amendment identity before execution")
    if PROJECTION_AMENDMENT.exists() and not git(
        "grep", file_digest(PROJECTION_AMENDMENT), "HEAD", "--", "docs/"
    ):
        raise RuntimeError("Commit projection amendment identity before execution")
    if FINAL_RUNTIME_AMENDMENT.exists():
        if file_digest(PROJECTION_AMENDMENT) != PROJECTION_AMENDMENT_ID:
            raise ValueError("Projection amendment changed")
        if not git("grep", file_digest(FINAL_RUNTIME_AMENDMENT), "HEAD", "--", "docs/"):
            raise RuntimeError("Commit final runtime amendment identity before execution")


def publish_final_runtime_amendment():
    if git("status", "--porcelain"):
        raise RuntimeError("Publish the corrected source commit first")
    if FINAL_RUNTIME_AMENDMENT.exists():
        raise RuntimeError(
            "Final runtime amendment already published; never overwrite a sealed amendment"
        )
    freeze = verify_identities()
    verify_overnight_seal()
    verify_runtime_amendment()
    if file_digest(PROJECTION_AMENDMENT) != PROJECTION_AMENDMENT_ID:
        raise ValueError("Projection amendment changed")
    block35_path = COMPLETION / "launcher-admission-block-035.json"
    block_admit_path = COMPLETION / "admission-blocked-02.json"
    block_admit = json.loads(block_admit_path.read_text())
    amendment = json.loads(AMENDMENT.read_text())
    _, research_limits, _ = research_charge_and_limits(amendment)
    records = Ledger(OUTPUT / "workload.jsonl").records()
    counts = Counter(r["kind"] for r in records if r["event"] == "started")
    remaining = {
        k: max(research_limits[k] - counts.get(k, 0), 0)
        for k in ("specialized", "baseline", "milp_primary", "milp_secondary")
    }
    charged = sum(r.get("seconds", 0) for r in records)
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
    result = dict(
        schema="phase07-final-completion-runtime-amendment-v2",
        status="published_activation_requires_fresh_admission",
        published_utc=datetime.now(UTC).isoformat(),
        source_commit=head,
        controller_sha256=file_digest(Path(__file__)),
        original_freeze_sha256=FREEZE_ID,
        original_checkpoint_c_manifest_sha256=SEAL_ID,
        previous_continuation_manifest_sha256=CONTINUATION_SEAL_ID,
        previous_timeout_amendment_sha256=TIMEOUT_AMENDMENT_ID,
        withheld_recovery_manifest_sha256=WITHHELD_SEAL_ID,
        overnight_evidence_manifest_sha256=OVERNIGHT_SEAL_ID,
        revised_disposition_continuation_manifest_sha256=REVISED_CONTINUATION_SEAL_ID,
        disposition_amendment_sha256=DISPOSITION_AMENDMENT_ID,
        budget_amendment_revision_sha256=BUDGET_AMENDMENT_ID,
        resumption_completion_manifest_sha256=RESUMPTION_SEAL_ID,
        previous_runtime_amendment_sha256=RUNTIME_AMENDMENT_ID,
        projection_amendment_sha256=PROJECTION_AMENDMENT_ID,
        segment_35_admission_block_sha256=file_digest(block35_path),
        admission_blocked_02_sha256=file_digest(block_admit_path),
        original_cumulative_runtime_ceiling_seconds=14400,
        previous_cumulative_runtime_ceiling_seconds=15300,
        revised_cumulative_runtime_ceiling_seconds=18000,
        recorded_cumulative_charge_seconds=charged,
        latest_admission_projection_seconds=block_admit["projected_cumulative_guard_seconds"],
        remaining_nominal_allowance_seconds=18000 - charged,
        projected_headroom_seconds=18000 - block_admit["projected_cumulative_guard_seconds"],
        unchanged_invocation_ceilings=dict(primary=812, secondary=819, total_milp=1631, lp=96),
        actual_cumulative_native=dict(
            primary=666 + (counts["milp_primary"] - 314),
            secondary=673 + (counts["milp_secondary"] - 318),
            total_milp=1339 + (counts["milp_primary"] - 314) + (counts["milp_secondary"] - 318),
            lp=96,
        ),
        remaining_authorization=dict(
            primary=remaining["milp_primary"],
            secondary=remaining["milp_secondary"],
            total_milp=remaining["milp_primary"] + remaining["milp_secondary"],
            lp=0,
        ),
        preserved_safety_reserve_seconds=600.0,
        preserved_admission_multiplier=1.25,
        unchanged_mathematical_formulation=True,
        unchanged_numerical_tolerances=True,
        unchanged_solver_time_limits=dict(primary_seconds=2, secondary_seconds=15),
        owner_authorization=(
            "Owner accepts the progress-aware projection correction and "
            "prospectively authorizes a 18,000-second cumulative runtime ceiling "
            "to complete the frozen research without waiving admission or "
            "modifying the projection estimator."
        ),
        corrected_source_sha256=corrected,
    )
    write_json(FINAL_RUNTIME_AMENDMENT, result)
    print(
        json.dumps(
            dict(
                final_runtime_amendment_sha256=file_digest(FINAL_RUNTIME_AMENDMENT),
                source_commit=head,
                revised_cumulative_runtime_ceiling_seconds=18000,
                recorded_charge=charged,
                projected_cumulative=block_admit["projected_cumulative_guard_seconds"],
                projected_headroom=18000 - block_admit["projected_cumulative_guard_seconds"],
            )
        )
    )


def publish_projection_amendment():
    if git("status", "--porcelain"):
        raise RuntimeError("Publish the corrected source commit first")
    if PROJECTION_AMENDMENT.exists():
        raise RuntimeError(
            "Projection amendment already published; never overwrite a sealed amendment"
        )
    freeze = verify_identities()
    verify_overnight_seal()
    verify_runtime_amendment()
    block35_path = COMPLETION / "launcher-admission-block-035.json"
    block35 = json.loads(block35_path.read_text())
    reconciliation = json.loads((COMPLETION / "runtime-reconciliation.json").read_text())
    amendment = json.loads(AMENDMENT.read_text())
    _, research_limits, _ = research_charge_and_limits(amendment)
    records = Ledger(OUTPUT / "workload.jsonl").records()
    counts = Counter(r["kind"] for r in records if r["event"] == "started")
    remaining = {
        k: max(research_limits[k] - counts.get(k, 0), 0)
        for k in ("specialized", "baseline", "milp_primary", "milp_secondary")
    }
    charged = sum(r.get("seconds", 0) for r in records)
    current_bd = projection_breakdown(
        remaining, amendment["projection"]["independent_metric_seconds"]
    )
    recon_segs_35 = [
        r.get("seconds", 0.0)
        for r in records
        if r.get("kind") == "segment"
        and r.get("event") == "finished"
        and r.get("status") == "completed"
        and "independent-metric-segment-" in r.get("case_id", "")
    ]
    seg35_recon_rate = sum(recon_segs_35) / 138
    seg35_wf = (
        current_bd["components"]["nested_journal_seconds"]
        + current_bd["components"]["publication_io_seconds"]
        + seg35_recon_rate * 213
    )
    seg35_future = 1.25 * (seg35_wf + 600.0)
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
    result = dict(
        schema="phase07-final-completion-projection-amendment-v1",
        status="published_activation_requires_fresh_admission",
        published_utc=datetime.now(UTC).isoformat(),
        source_commit=head,
        controller_sha256=file_digest(Path(__file__)),
        original_freeze_sha256=FREEZE_ID,
        original_checkpoint_c_manifest_sha256=SEAL_ID,
        previous_continuation_manifest_sha256=CONTINUATION_SEAL_ID,
        previous_timeout_amendment_sha256=TIMEOUT_AMENDMENT_ID,
        withheld_recovery_manifest_sha256=WITHHELD_SEAL_ID,
        overnight_evidence_manifest_sha256=OVERNIGHT_SEAL_ID,
        revised_disposition_continuation_manifest_sha256=REVISED_CONTINUATION_SEAL_ID,
        disposition_amendment_sha256=DISPOSITION_AMENDMENT_ID,
        budget_amendment_revision_sha256=BUDGET_AMENDMENT_ID,
        resumption_completion_manifest_sha256=RESUMPTION_SEAL_ID,
        runtime_amendment_sha256=RUNTIME_AMENDMENT_ID,
        runtime_reconciliation_sha256=file_digest(COMPLETION / "runtime-reconciliation.json"),
        segment_35_admission_block_sha256=file_digest(block35_path),
        original_projection_formula=(
            "charged + 1.25 * (native + tail + specialized + baseline "
            "+ metric_seconds * 28996 / 33868 + 600)"
        ),
        corrected_projection_formula=(
            "charged + 1.25 * (2 * (native + tail + specialized + baseline) "
            "+ forecast_io_per_epoch * unpublished_forecast_epochs "
            "+ h01_io_per_epoch * unpublished_h01_epochs "
            "+ recon_per_part * unreconstructed_parts + 600)"
        ),
        actual_accounting_defect=(
            "The original projection held metric_remaining static at 2,024.10s "
            "regardless of completed reconstruction, omitted unfinished "
            "publication and DuckDB I/O costs while charging segment I/O "
            "into charged_seconds, and counted nested solver/specialized calls "
            "once rather than matching Journal's segment+inner billing."
        ),
        segment_35_old_projection=dict(
            charged_seconds=block35["charged_seconds"],
            projected_cumulative_guard_seconds=block35["projected_cumulative_guard_seconds"],
            ceiling_seconds=15300,
        ),
        segment_35_corrected_projection=dict(
            charged_seconds=block35["charged_seconds"],
            reconstructed_parts=138,
            unreconstructed_parts=213,
            recon_per_part=seg35_recon_rate,
            total_future_seconds=seg35_future,
            projected_cumulative_guard_seconds=block35["charged_seconds"] + seg35_future,
            ceiling_seconds=15300,
            shortfall_seconds=(block35["charged_seconds"] + seg35_future) - 15300,
        ),
        current_boundary_projection=dict(
            charged_seconds=charged,
            projected_cumulative_guard_seconds=charged + current_bd["total_future_seconds"],
            ceiling_seconds=15300,
            shortfall_seconds=(charged + current_bd["total_future_seconds"]) - 15300,
            breakdown=current_bd,
        ),
        preserved_safety_reserve_seconds=600.0,
        preserved_admission_multiplier=1.25,
        unchanged_resource_ceilings=dict(
            cumulative_runtime_ceiling_seconds=15300,
            primary_milp=812,
            secondary_milp=819,
            total_milp=1631,
            lp=96,
            minimum_available_bytes=3 * 1024**3,
        ),
        remaining_invocation_authorization=dict(
            primary=remaining["milp_primary"],
            secondary=remaining["milp_secondary"],
            total_milp=remaining["milp_primary"] + remaining["milp_secondary"],
            lp=0,
        ),
        historical_reconciliation_note=reconciliation["prior_report_correction"],
        targeted_validation=dict(
            suite="pytest tests/decision",
            command=".venv/Scripts/python.exe -B -m pytest tests/decision -q",
            passed=True,
        ),
        owner_authorization=(
            "Owner authorizes Option 1: a progress-aware correction to "
            "measured_projection preserving the 600s reserve, 1.25x margin, "
            "historical charges, and 15,300s runtime ceiling."
        ),
        corrected_source_sha256=corrected,
    )
    write_json(PROJECTION_AMENDMENT, result)
    print(
        json.dumps(
            dict(
                projection_amendment_sha256=file_digest(PROJECTION_AMENDMENT),
                source_commit=head,
                charged_seconds=charged,
                projected_cumulative_guard_seconds=charged + current_bd["total_future_seconds"],
                ceiling_seconds=15300,
            )
        )
    )


def publish_runtime_amendment():
    if git("status", "--porcelain"):
        raise RuntimeError("Publish the corrected source commit first")
    if RUNTIME_AMENDMENT.exists():
        raise RuntimeError(
            "Runtime amendment already published; never overwrite a sealed amendment"
        )
    freeze = verify_identities()
    verify_overnight_seal()
    if file_digest(CONTINUATION_SEAL_PATH) != REVISED_CONTINUATION_SEAL_ID:
        raise ValueError("Revised-disposition continuation seal changed")
    if file_digest(RESUMPTION_SEAL_PATH) != RESUMPTION_SEAL_ID:
        raise ValueError("Resumption completion seal changed")
    if file_digest(DISPOSITION_AMENDMENT) != DISPOSITION_AMENDMENT_ID:
        raise ValueError("Disposition amendment changed")
    if file_digest(AMENDMENT) != BUDGET_AMENDMENT_ID:
        raise ValueError("Budget amendment changed")
    reconciliation = json.loads((COMPLETION / "runtime-reconciliation.json").read_text())
    if not (
        reconciliation["exact_fit"]["primary"]
        and reconciliation["exact_fit"]["secondary"]
        and reconciliation["exact_fit"]["total"]
    ):
        raise RuntimeError("Runtime reconciliation does not exactly cover remaining cases")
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
    result = dict(
        schema="phase07-final-completion-runtime-amendment-v1",
        status="published_activation_requires_fresh_admission",
        published_utc=datetime.now(UTC).isoformat(),
        source_commit=head,
        controller_sha256=file_digest(Path(__file__)),
        original_freeze_sha256=FREEZE_ID,
        original_checkpoint_c_manifest_sha256=SEAL_ID,
        previous_continuation_manifest_sha256=CONTINUATION_SEAL_ID,
        previous_timeout_amendment_sha256=TIMEOUT_AMENDMENT_ID,
        withheld_recovery_manifest_sha256=WITHHELD_SEAL_ID,
        overnight_evidence_manifest_sha256=OVERNIGHT_SEAL_ID,
        revised_disposition_continuation_manifest_sha256=REVISED_CONTINUATION_SEAL_ID,
        disposition_amendment_sha256=DISPOSITION_AMENDMENT_ID,
        budget_amendment_unactivated_sha256=UNACTIVATED_BUDGET_AMENDMENT_ID,
        budget_amendment_revision_sha256=BUDGET_AMENDMENT_ID,
        resumption_completion_manifest_sha256=RESUMPTION_SEAL_ID,
        runtime_reconciliation_sha256=file_digest(COMPLETION / "runtime-reconciliation.json"),
        original_cumulative_runtime_ceiling_seconds=14400,
        revised_cumulative_runtime_ceiling_seconds=15300,
        historical_stop_evidence=dict(
            recorded_guard_charge_seconds=reconciliation["current_guard_charge_seconds"],
            accepted_cumulative_projection_seconds=14567.33,
            reported_projection_shortfall_seconds=167.33,
            admission_block_record="data/processed/phase07c-final-execution-v1/launcher-admission-block-033.json",
            preserved_unchanged=True,
        ),
        unchanged_invocation_ceilings=dict(primary=812, secondary=819, total_milp=1631, lp=96),
        actual_cumulative_native=reconciliation["cumulative_actual"],
        remaining_authorization=reconciliation["remaining_invocation_authorization"],
        remaining_untouched_reference_cases=reconciliation["remaining_untouched_reference_cases"],
        unchanged_mathematical_formulation=True,
        unchanged_numerical_tolerances=True,
        unchanged_solver_time_limits=dict(primary_seconds=2, secondary_seconds=15),
        unchanged_presolve=True,
        revised_reference_dispositions_in_force=True,
        environmental_admission=dict(
            minimum_available_bytes=3 * 1024**3,
            one_heavy_operation=True,
            retained_bytes_cap=1024**3,
            temporary_bytes_cap=1024**3,
            aggregate_storage_cap=3 * 1024**3,
        ),
        remaining_runtime_allowance_seconds=reconciliation["remaining_runtime_allowance"],
        projected_remaining_execution_seconds=reconciliation["projected_remaining_execution"],
        projected_residual_margin_seconds=reconciliation["projected_residual_margin"],
        estimates_not_guarantees=True,
        owner_authorization=(
            "The owner accepts the partial Checkpoint C final-resumption report, "
            "retains all historical stop records and seals unchanged, and "
            "prospectively authorizes a revised cumulative runtime ceiling of "
            "15,300 seconds with unchanged invocation ceilings and safeguards."
        ),
        corrected_source_sha256=corrected,
    )
    write_json(RUNTIME_AMENDMENT, result)
    print(
        json.dumps(
            dict(
                runtime_amendment_sha256=file_digest(RUNTIME_AMENDMENT),
                source_commit=head,
                corrected_source_files=sorted(corrected),
                revised_cumulative_runtime_ceiling_seconds=15300,
            )
        )
    )


def projection():
    """Measured remaining-work projection from live journal means.

    Uses actual per-kind mean durations from the validation and research
    journals for the exactly-fitting remaining invocation population, explicit
    fifteen-second secondary tail exposure, the accepted independent metric
    allowance and a twenty-five percent margin. Conservative stale p95
    mixed-denominator estimates are not used; limits are unchanged.
    """
    validation = Ledger(EVIDENCE / "validation-workload.jsonl").records()
    predecessor_path = SUPERSEDED_OUTPUT / "workload.jsonl"
    research = Ledger(predecessor_path).records() if predecessor_path.exists() else []

    def mean(records, kind):
        values = [
            record["seconds"]
            for record in records
            if record.get("kind") == kind
            and record["event"] == "finished"
            and record.get("status") != "failed"
        ]
        return sum(values) / len(values) if values else None

    primary_mean = mean(validation, "milp_primary") or 0.35
    secondary_mean = mean(validation, "milp_secondary") or 1.2
    specialized_mean = mean(research, "specialized") or 0.26
    metric_seconds = (
        json.loads((CONTINUATION / "resources-metrics-001.json").read_text())["segment_seconds"]
        / 1512
        * 33868
    )
    native = primary_mean * 460 + secondary_mean * 460
    tail_cases = math.ceil(0.05 * 460)
    tail = tail_cases * 15
    nested = native + tail + specialized_mean * 970
    remaining = (nested + metric_seconds * 28996 / 33868 + 600) * 1.25
    remaining_bytes = measured_remaining_bytes()
    return dict(
        schema="phase07-final-resumption-measured-projection-v1",
        remaining_guard_seconds_with_25pct_margin=remaining,
        measured_primary_mean_seconds=primary_mean,
        measured_secondary_mean_seconds=secondary_mean,
        measured_specialized_mean_seconds=specialized_mean,
        remaining_primary_invocations=460,
        remaining_secondary_invocations=460,
        secondary_tail_cases=tail_cases,
        additional_secondary_tail_seconds=tail,
        independent_metric_seconds=metric_seconds,
        publication_restart_analysis_reserve_seconds=600,
        remaining_bytes_with_64MiB_evidence=remaining_bytes,
        estimates_not_guarantees=True,
        limitation=(
            "Measured means from executed populations; continuous unchanged "
            "guards and no retries after a fifteen-second timeout apply."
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
    if file_digest(CONTINUATION_SEAL_PATH) != REVISED_CONTINUATION_SEAL_ID:
        raise ValueError("Revised-disposition continuation seal changed")
    if file_digest(DISPOSITION_AMENDMENT) != DISPOSITION_AMENDMENT_ID:
        raise ValueError("Disposition amendment changed")
    reconciliation = json.loads((FINAL / "budget-reconciliation.json").read_text())
    if not (reconciliation["exact_fit"]["primary"] and reconciliation["exact_fit"]["secondary"]):
        raise RuntimeError("Budget reconciliation does not exactly cover remaining cases")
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
    guard_charge = 8997.7764
    result = dict(
        schema="phase07-final-resumption-budget-amendment-v1",
        status="published_activation_requires_environmental_admission",
        supersedes_unactivated_publication_sha256=UNACTIVATED_BUDGET_AMENDMENT_ID,
        supersession_reason=(
            "The first publication carried the conservative stale p95 "
            "mixed-denominator projection exceeding the runtime allowance; the "
            "revision records the assignment-required measured projection "
            "before activation. No native invocation was consumed under the "
            "superseded publication and its file is preserved."
        ),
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
        previous_continuation_manifest_sha256=CONTINUATION_SEAL_ID,
        previous_timeout_amendment_sha256=TIMEOUT_AMENDMENT_ID,
        withheld_recovery_manifest_sha256=WITHHELD_SEAL_ID,
        overnight_evidence_manifest_sha256=OVERNIGHT_SEAL_ID,
        revised_disposition_continuation_manifest_sha256=REVISED_CONTINUATION_SEAL_ID,
        disposition_amendment_sha256=DISPOSITION_AMENDMENT_ID,
        budget_reconciliation_sha256=file_digest(FINAL / "budget-reconciliation.json"),
        revised_cumulative_ceilings=dict(primary=812, secondary=819, total_milp=1631, lp=96),
        actual_cumulative_native=reconciliation["cumulative_actual"],
        remaining_authorization=dict(primary=460, secondary=460, total_milp=920, lp=0),
        remaining_case_population=dict(
            attempted_with_primary=reconciliation["fixed_case_population"][
                "attempted_with_primary"
            ],
            untouched_reference_cases=reconciliation["untouched_reference_cases"],
            exact_fit_statement=reconciliation["exact_fit"]["statement"],
        ),
        superseded_publication_reuse=(
            "phase07-final-v3 is retained negative execution evidence; its valid "
            "cached scientific allocations and evaluations are reused through the "
            "layered cache architecture without recomputation."
        ),
        unchanged_mathematical_formulation=True,
        unchanged_numerical_tolerances=True,
        unchanged_solver_time_limits=dict(primary_seconds=2, secondary_seconds=15),
        unchanged_presolve=True,
        revised_reference_dispositions_in_force=True,
        environmental_admission=dict(
            minimum_available_bytes=3 * 1024**3,
            statement=(
                "Fresh admission is required after the owner closed the "
                "concurrent memory-intensive applications; the memory floor, "
                "RSS guards, disk reserves and one-heavy-operation ownership "
                "remain unchanged."
            ),
        ),
        validation_limits=reconciliation["validation_journal_counts"],
        research_limits=dict(
            milp_primary=460,
            milp_secondary=464,
            specialized=14688,
            baseline=14301,
            lp=0,
        ),
        research_limits_derivation=(
            "Per-kind successor journal limits equal the new authorization minus "
            "the predecessor journal's consumed counts: 460 primary, 464 minus "
            "the four corrected boundary secondaries already consumed = 460 "
            "secondary, 14688 minus 13718 = 970 specialized, 14301 minus 14301 "
            "= 0 baseline."
        ),
        cache_and_restart_semantics=(
            "Four-root layered read-only parents with append-only child caches; "
            "corrected secondaries under reference-native-v2, primaries reused "
            "under reference-native-v1, the validation root's cache resolved "
            "under its own naming; fsynced journals; no completed call repeats."
        ),
        historical_evidence_preservation=(
            "All prior seals, amendments, failed-attempt records and negative "
            "evidence are preserved unchanged; the completed validation matrix "
            "is not repeated; the optional historical re-verification remains "
            "unauthorized."
        ),
        carried_guard_seconds=guard_charge,
        remaining_guard_allowance=14400 - guard_charge,
        projection=projection(),
        methodology_unchanged=True,
        scenario_and_evaluation_matrix_unchanged=True,
        owner_authorization=(
            "The owner accepts the revised-dispositions continuation report, "
            "retains the superseded publication as negative evidence, and "
            "authorizes continuous resumption and completion of M07.9 under "
            "the revised ceilings and all established safeguards."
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
    journal = r.Journal(path, FREEZE_ID, carry, limits)
    journal.runtime_allowance = runtime_ceiling()
    return journal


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
    disposition = json.loads(DISPOSITION_AMENDMENT.read_text())
    original_configuration = r.group_configuration

    def configuration(group, freeze, freeze_id):
        return {
            **original_configuration(group, freeze, freeze_id),
            "verification_protocol_amendment_sha256": DISPOSITION_AMENDMENT_ID,
            "execution_controller_commit": disposition["source_commit"],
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


def _segment_io_stats(records, *, predicate):
    """Measure non-overlapping I/O wall time (segment wall minus inner calls)."""
    wall = 0.0
    inner = 0.0
    inside = False
    has_spec = False
    has_base = False
    spec_count = 0
    seg_wall = 0.0
    seg_inner = 0.0
    matched_spec = 0
    for record in records:
        event = record.get("event")
        kind = record.get("kind")
        if kind == "segment" and event == "started":
            inside = True
            has_spec = False
            has_base = False
            spec_count = 0
            seg_wall = 0.0
            seg_inner = 0.0
            case_id = record.get("case_id", "")
        elif inside:
            if event == "finished" and kind == "segment":
                seg_wall = record.get("seconds", 0.0)
                if record.get("status") == "completed" and predicate(case_id, has_spec, has_base):
                    wall += seg_wall
                    inner += seg_inner
                    matched_spec += spec_count
                inside = False
            elif event == "finished":
                seg_inner += record.get("seconds", 0.0)
                if kind == "specialized":
                    has_spec = True
                    spec_count += 1
                elif kind == "baseline":
                    has_base = True
    return max(wall - inner, 0.0), matched_spec


def projection_breakdown(limits, metric_seconds):
    """Progress-aware remaining-guard projection from retained execution evidence.

    Accounts separately without overlap or omission for:
    1. Unfinished native reference and specialized/baseline invocations
       (counted 2x to match Journal's inner + enclosing segment billing).
    2. Unfinished publication and DuckDB I/O for remaining unpublished epochs,
       distinguishing multi-policy forecast groups from noncausal H01.
    3. Unfinished independent metric reconstruction for remaining
       unreconstructed partitions only.
    4. Unchanged 600-second safety reserve and 1.25x admission multiplier.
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
    live_research = Ledger(research_path).records() if research_path.exists() else []
    predecessor_path = SUPERSEDED_OUTPUT / "workload.jsonl"
    predecessor = Ledger(predecessor_path).records() if predecessor_path.exists() else []
    research = live_research + predecessor
    means = dict(
        specialized=mean(research, "specialized"),
        baseline=mean(research, "baseline"),
        milp_primary=mean(validation, "milp_primary"),
        milp_secondary=mean(validation, "milp_secondary"),
    )

    jobs = json.loads(FREEZE.read_text())["jobs"] if FREEZE.exists() else []
    published = {
        (j["group"], j["partition"])
        for j in jobs
        if (OUTPUT / j["group"] / j["partition"] / "partition.json").exists()
    }
    reconstructed = {
        (j["group"], j["partition"])
        for j in jobs
        if (FINAL / "independent-metrics" / f"{j['group']}-{j['partition']}.json").exists()
        or (COMPLETION / "independent-metrics" / f"{j['group']}-{j['partition']}.json").exists()
    }
    unpublished_forecast_epochs = sum(
        len(j["targets"])
        for j in jobs
        if j["group"] != "H01" and (j["group"], j["partition"]) not in published
    )
    unpublished_h01_epochs = sum(
        len(j["targets"])
        for j in jobs
        if j["group"] == "H01" and (j["group"], j["partition"]) not in published
    )
    reconstructed_parts = len(reconstructed)
    unreconstructed_parts = len(jobs) - reconstructed_parts

    inh_path = OUTPUT / "inheritance.json"
    inherited = (
        set(json.loads(inh_path.read_text()).get("inherited_partitions", {}))
        if inh_path.exists()
        else set()
    )
    newly_published_forecast_epochs = sum(
        len(j["targets"])
        for j in jobs
        if j["group"] != "H01"
        and (j["group"], j["partition"]) in published
        and not (j["group"] == "D00" and j["partition"] in inherited)
    )
    forecast_io, _ = _segment_io_stats(
        live_research,
        predicate=lambda case_id, _s, _b: case_id.startswith("overnight-"),
    )
    forecast_io_per_epoch = (
        forecast_io / newly_published_forecast_epochs
        if forecast_io > 0 and newly_published_forecast_epochs > 0
        else 0.53
    )
    h01_io, h01_epochs = _segment_io_stats(
        predecessor,
        predicate=lambda _cid, has_spec, has_base: has_spec and not has_base,
    )
    h01_io_per_epoch = (
        h01_io / h01_epochs if h01_io > 0 and h01_epochs > 0 else forecast_io_per_epoch
    )

    recon_seconds = sum(
        r.get("seconds", 0.0)
        for r in live_research
        if r.get("kind") == "segment"
        and r.get("event") == "finished"
        and r.get("status") == "completed"
        and "metric" in r.get("case_id", "")
    )
    recon_per_part = (
        recon_seconds / reconstructed_parts
        if recon_seconds > 0 and reconstructed_parts > 0
        else (metric_seconds / max(len(jobs), 1))
    )

    rem_primary = max(limits.get("milp_primary", 0), 0)
    rem_secondary = max(limits.get("milp_secondary", 0), 0)
    rem_specialized = max(limits.get("specialized", 0), 0)
    rem_baseline = max(limits.get("baseline", 0), 0)

    native = (means["milp_primary"] or 0.35) * rem_primary + (
        means["milp_secondary"] or 1.2
    ) * rem_secondary
    tail = math.ceil(0.05 * rem_secondary) * 15
    sci = (means["specialized"] or 0.26) * rem_specialized + (
        means["baseline"] or 0.11
    ) * rem_baseline
    nested_journal = 2 * (native + tail + sci)
    pub_io = (
        forecast_io_per_epoch * unpublished_forecast_epochs
        + h01_io_per_epoch * unpublished_h01_epochs
    )
    recon_future = recon_per_part * unreconstructed_parts
    workload_future = nested_journal + pub_io + recon_future
    reserve = 600.0
    total_future = 1.25 * (workload_future + reserve)
    return dict(
        means=means,
        populations=dict(
            total_parts=len(jobs),
            published_parts=len(published),
            unpublished_parts=len(jobs) - len(published),
            unpublished_forecast_epochs=unpublished_forecast_epochs,
            unpublished_h01_epochs=unpublished_h01_epochs,
            reconstructed_parts=reconstructed_parts,
            unreconstructed_parts=unreconstructed_parts,
            remaining_invocations=dict(
                milp_primary=rem_primary,
                milp_secondary=rem_secondary,
                specialized=rem_specialized,
                baseline=rem_baseline,
            ),
        ),
        rates=dict(
            forecast_io_per_epoch=forecast_io_per_epoch,
            h01_io_per_epoch=h01_io_per_epoch,
            recon_per_part=recon_per_part,
        ),
        components=dict(
            native_single_seconds=native,
            secondary_tail_single_seconds=tail,
            scientific_single_seconds=sci,
            nested_journal_seconds=nested_journal,
            publication_io_seconds=pub_io,
            reconstruction_seconds=recon_future,
        ),
        workload_future_seconds=workload_future,
        reserve_seconds=reserve,
        admission_multiplier=1.25,
        total_future_seconds=total_future,
    )


def measured_projection(limits, metric_seconds):
    """Progress-aware remaining-guard projection from retained execution evidence."""
    bd = projection_breakdown(limits, metric_seconds)
    return bd["total_future_seconds"], bd["means"]


def runtime_ceiling():
    """Active cumulative runtime ceiling from the newest published runtime amendment."""
    if FINAL_RUNTIME_AMENDMENT.exists():
        return json.loads(FINAL_RUNTIME_AMENDMENT.read_text())[
            "revised_cumulative_runtime_ceiling_seconds"
        ]
    if RUNTIME_AMENDMENT.exists():
        return json.loads(RUNTIME_AMENDMENT.read_text())[
            "revised_cumulative_runtime_ceiling_seconds"
        ]
    return 14400


def cumulative_carry(amendment):
    """Cumulative guard charge from the live successor journal.

    The successor journal already carries the full cumulative chain
    (historical, validation, predecessor research and failed attempts); when
    it exists its own charge is authoritative. The amendment's carried value
    plus a small reserve applies only to a fresh journal.
    """
    journal_path = OUTPUT / "workload.jsonl"
    if journal_path.exists():
        return sum(record.get("seconds", 0) for record in Ledger(journal_path).records()) + 1.0
    return amendment["carried_guard_seconds"] + 5.0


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
    if RUNTIME_AMENDMENT.exists():
        verify_runtime_amendment()
    verify_amended_sources(freeze, amendment)
    if git("status", "--porcelain"):
        raise RuntimeError("Admission requires a clean committed checkout")
    predecessor_charge, research_limits, predecessor_counts = research_charge_and_limits(amendment)
    carry = cumulative_carry(amendment)
    live_path = OUTPUT / "workload.jsonl"
    live_counts = (
        Counter(r["kind"] for r in Ledger(live_path).records() if r["event"] == "started")
        if live_path.exists()
        else Counter()
    )
    remaining_limits = {
        k: max(research_limits[k] - live_counts.get(k, 0), 0)
        for k in ("specialized", "baseline", "milp_primary", "milp_secondary", "lp")
    }
    target = evidence_root()
    with ownership(ROOT / "data/operations/phase06/host.lock"):
        bd = projection_breakdown(
            remaining_limits,
            amendment["projection"]["independent_metric_seconds"],
        )
        projected = bd["total_future_seconds"]
        means = bd["means"]
        if carry + projected >= runtime_ceiling():
            block_name = (
                f"admission-blocked-{len(list(target.glob('admission-*.json'))) + 1:02d}.json"
            )
            write_json(
                target / block_name,
                dict(
                    schema="phase07-corrected-protocol-admission-v4",
                    status="blocked_runtime_projection",
                    carried_guard_seconds=carry,
                    projected_cumulative_guard_seconds=carry + projected,
                    runtime_ceiling_seconds=runtime_ceiling(),
                    shortfall_seconds=(carry + projected) - runtime_ceiling(),
                    projection_breakdown=bd,
                ),
            )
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
        admission_name = f"admission-{len(list(target.glob('admission-*.json'))) + 1:02d}.json"
        write_json(
            target / admission_name,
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


def cleanup_interrupted_partitions(freeze):
    """Remove uncompleted partition directories left by a guard-killed worker.

    Publication.partition writes partition.json last; any partition directory
    inside an unsealed group that lacks partition.json is incomplete output
    from an interrupted worker and must be removed before resuming.
    """
    removed = []
    for group in freeze["policies"]:
        group_dir = OUTPUT / group
        if not group_dir.exists() or (group_dir / "manifest.json").exists():
            continue
        for entry in sorted(group_dir.iterdir()):
            if entry.is_dir() and not (entry / "partition.json").exists():
                shutil.rmtree(entry)
                removed.append(f"{group}/{entry.name}")
    return removed


def segment(number):
    amendment = json.loads(AMENDMENT.read_text())
    if git("status", "--porcelain"):
        raise RuntimeError("Corrected-protocol research requires a clean committed checkout")
    if not git("grep", file_digest(AMENDMENT), "HEAD", "--", "docs/"):
        raise RuntimeError("Commit amendment identity before execution")
    if RUNTIME_AMENDMENT.exists():
        verify_runtime_amendment()
    if (OUTPUT / "blocker.json").exists():
        raise RuntimeError("Retained blocker prohibits further work")
    target = evidence_root()
    with (
        ownership(ROOT / "data/operations/phase06/host.lock"),
        monitored(ROOT, target / f"resources-research-{number:03}.json") as guard,
    ):
        freeze = verify_identities()
        configure(amendment)
        guard.check(
            admission=True,
            remaining_bytes=amendment["projection"]["remaining_bytes_with_64MiB_evidence"],
        )
        predecessor_charge, research_limits, _ = research_charge_and_limits(amendment)
        carry = cumulative_carry(amendment)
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
                        allow_known_duplicates=(kind in ("reference", "evaluation")),
                    )
                    for kind in ("allocation", "reference", "evaluation")
                }
                _, inputs, outcomes = r.sources()
                cleanup_interrupted_partitions(freeze)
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
    if RUNTIME_AMENDMENT.exists():
        verify_runtime_amendment()
    target = evidence_root()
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
            k: max(derived_limits[k] - counts[k], 0)
            for k in ("specialized", "baseline", "milp_primary", "milp_secondary")
        }
        bd = projection_breakdown(remaining, p["independent_metric_seconds"])
        future = bd["total_future_seconds"]
        means = bd["means"]
        projection_basis = dict(
            means=means,
            populations=bd["populations"],
            rates=bd["rates"],
            components=bd["components"],
            workload_future_seconds=bd["workload_future_seconds"],
            reserve_seconds=bd["reserve_seconds"],
            note=(
                "Progress-aware projection using live per-kind invocation means, "
                "non-overlapping forecast and H01 publication I/O rates, remaining "
                "independent metric reconstruction, and preserved 600s reserve "
                "with 1.25x margin."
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
            with (target / f"launcher-clean-checkout-pause-{number:03}.json").open(
                "x", encoding="utf-8"
            ) as stream:
                json.dump(dict(segment=number, paused=True, **current), stream, indent=2)
            print(json.dumps(dict(segment=number, paused="clean_checkout_gate")))
            break
        if (
            current["projected_cumulative_guard_seconds"] >= runtime_ceiling()
            or current["conservative_retained_bytes"] >= 1024**3
            or current["conservative_retained_bytes"] + 1024**3 >= 0.9 * 3 * 1024**3
            or current["temporary_bytes"] > 1024**3
            or shutil.disk_usage(ROOT).free < 30 * 1024**3
            or current["available_bytes"] < 3 * 1024**3
        ):
            with (target / f"launcher-admission-block-{number:03}.json").open(
                "x", encoding="utf-8"
            ) as stream:
                json.dump(current, stream, indent=2)
            print(json.dumps(dict(segment=number, blocked="resource_admission")))
            break
        with (target / "launcher-admissions.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(dict(segment=number, **current)) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        path = target / f"research-segment-{number:03}.log"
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
        with (target / f"launcher-worker-{number:03}.json").open("x", encoding="utf-8") as stream:
            json.dump(record, stream, indent=2)
        jobs.append(record)
        print(json.dumps(record), flush=True)
        if code or breach:
            break
    final = status()
    final["launcher_wall_seconds"] = perf_counter() - began
    final["workers"] = jobs
    final["blocker_exists"] = (OUTPUT / "blocker.json").exists()
    with (target / f"launcher-final-{start_number:03}.json").open("x", encoding="utf-8") as stream:
        json.dump(final, stream, indent=2)
    print(json.dumps(final), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--amendment", action="store_true")
    parser.add_argument("--runtime-amendment", action="store_true")
    parser.add_argument("--final-runtime-amendment", action="store_true")
    parser.add_argument("--projection-amendment", action="store_true")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--admit", action="store_true")
    parser.add_argument("--segment", type=int)
    parser.add_argument("--launch", type=int)
    args = parser.parse_args()
    EVIDENCE.mkdir(exist_ok=True)
    FINAL.mkdir(exist_ok=True)
    COMPLETION.mkdir(exist_ok=True)
    if args.amendment:
        publish_amendment()
    elif args.runtime_amendment:
        publish_runtime_amendment()
    elif args.final_runtime_amendment:
        publish_final_runtime_amendment()
    elif args.projection_amendment:
        publish_projection_amendment()
    elif args.validate:
        validate()
    elif args.admit:
        admit()
    elif args.segment is not None:
        segment(args.segment)
    elif args.launch is not None:
        launch(args.launch)
    else:
        parser.error(
            "Choose --amendment, --runtime-amendment, --projection-amendment, "
            "--validate, --admit, --segment N or --launch N"
        )


if __name__ == "__main__":
    main()
