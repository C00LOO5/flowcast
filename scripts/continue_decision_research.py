"""Owner-authorized continuation; immutable original evidence and layered recovery."""

import argparse
import json
import math
import shutil
import subprocess
from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

STARTED = perf_counter()
import run_decision_research as r  # noqa: E402

from flowcast.decision.artifacts import Publication, write_json  # noqa: E402
from flowcast.decision.contracts import identity  # noqa: E402
from flowcast.decision.resources import Ledger, monitored, ownership, size  # noqa: E402
from flowcast.preprocessing.storage import file_digest  # noqa: E402

ROOT = r.ROOT
ORIGINAL = ROOT / "data/processed/phase07c-verification-v1"
PREVIOUS = ROOT / "data/processed/phase07-final-v1"
EVIDENCE = ROOT / "data/processed/phase07c-continuation-v1"
OUTPUT = ROOT / "data/processed/phase07-final-v2"
AMENDMENT = EVIDENCE / "execution-amendment.json"
FREEZE = ORIGINAL / "final-execution-freeze.json"
FAILED_CASE = "44868b935849386187d550d37886533884713ad4609adeca874744c42895fe6d"
FREEZE_ID = "cb02ef3157336f5e63aefbdcf3d03af345814ef899fbec95c25c5eacafa6fa82"
SEAL_ID = "34dc3f46b46dde415c9fbe213c2e4f57af292d3cc10e97f2dd1948577cecfc87"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify_original():
    seal = ORIGINAL / "completion-manifest.json"
    if file_digest(seal) != SEAL_ID or file_digest(FREEZE) != FREEZE_ID:
        raise ValueError("Original seal/freeze changed")
    manifest = json.loads(seal.read_text())
    if len(manifest["files"]) != 232:
        raise ValueError("Original evidence population changed")
    for member in manifest["files"]:
        if file_digest(ROOT / member["path"]) != member["sha256"]:
            raise ValueError("Original sealed member changed: " + member["path"])
    return json.loads(FREEZE.read_text())


def projection():
    rows = r.Ledger(PREVIOUS / "workload.jsonl").records()

    def samples(kind):
        return sorted(
            x["seconds"] for x in rows if x.get("kind") == kind and x["event"] == "finished"
        )

    def p95(kind):
        values = samples(kind)
        return values[math.ceil(0.95 * len(values)) - 1]

    resource = json.loads((ORIGINAL / "resources-research-001.json").read_text())
    native = sum(samples("milp_primary")) + sum(samples("milp_secondary"))
    nonnative = (resource["segment_seconds"] - native) / 1516 * 33864
    primary = p95("milp_primary") * 583
    secondary = p95("milp_secondary") * 584
    # Observed timeout frequency1/37=2.7%; reserve5% of remaining cases at15s,
    # then retain the additional25% margin over the entire remaining guard estimate.
    tail_cases = math.ceil(0.05 * 584)
    tail = tail_cases * (15 - p95("milp_secondary"))
    metric_seconds = (
        json.loads((ORIGINAL / "resources-metrics-001.json").read_text())["segment_seconds"]
        / 1512
        * 33868
    )
    # Use all completed non-native measurements, as in outer throughput. Reference
    # solves use p95 plus explicit15s tail exposure and a further25% overall margin.
    specialized_mean = sum(samples("specialized")) / len(samples("specialized"))
    baseline_mean = sum(samples("baseline")) / len(samples("baseline"))
    nested = primary + secondary + tail + specialized_mean * 17475 + baseline_mean * 16389
    remaining = (nonnative + primary + secondary + tail + metric_seconds + nested + 600) * 1.25
    # Actual growth includes all raw solver payloads, journals and failure metadata.
    remaining_bytes = math.ceil(size(PREVIOUS) / 1516 * 33864) + 64 * 1024**2
    return dict(
        schema="phase07-continuation-resource-projection-v1",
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
        measured_original_research_bytes=size(PREVIOUS),
        completed_cached_vectors=1516,
        remaining_allocation_vectors=33864,
        estimates_not_guarantees=True,
        limitation="Nine-day D00 timing/growth may not represent sensitivities or H01; "
        "continuous unchanged guards and no retries after15s timeout apply.",
    )


def prepare():
    if git("status", "--porcelain"):
        raise RuntimeError("Commit verified continuation controller first")
    with (
        ownership(ROOT / "data/operations/phase06/host.lock"),
        monitored(ROOT, EVIDENCE / "resources-amendment-preparation.json") as guard,
    ):
        freeze = verify_original()
        prior = json.loads((EVIDENCE / "budget-reconciliation.json").read_text())
        if prior["shortfall"] != {"primary": 0, "secondary": 1, "total": 1}:
            raise ValueError("Unexpected budget reconciliation")
        approval = json.loads((EVIDENCE / "owner-budget-approval.json").read_text())
        if approval["approved_cumulative_ceilings"] != dict(primary=798, secondary=799, total=1597):
            raise ValueError("No authority for required invocation")
        p = projection()
        rows = Ledger(PREVIOUS / "workload.jsonl").records()
        carry = sum(row.get("seconds", 0) for row in rows) + perf_counter() - STARTED + 5
        retained = sum(size(path) for path in (ROOT / "data/processed").glob("phase07*"))
        copied = size(PREVIOUS / "D00")
        conservative = retained + copied + 2 * p["remaining_bytes_with_64MiB_evidence"]
        if conservative >= 1024**3:
            raise RuntimeError("Separate retained storage admission failed")
        if conservative + 1024**3 >= 0.9 * 3 * 1024**3:
            raise RuntimeError("Aggregate storage admission failed")
        if carry + p["remaining_guard_seconds_with_25pct_margin"] >= 14400:
            raise RuntimeError("Revised cumulative runtime projection does not fit")
        guard.check(admission=True, remaining_bytes=p["remaining_bytes_with_64MiB_evidence"])
        result = dict(
            schema="phase07-secondary15s-continuation-amendment-v1",
            original_freeze_sha256=FREEZE_ID,
            original_seal_sha256=SEAL_ID,
            source_commit=git("rev-parse", "HEAD"),
            controller_sha256=file_digest(Path(__file__)),
            owner_authorization_sha256=file_digest(EVIDENCE / "owner-authorization.txt"),
            owner_budget_approval_sha256=file_digest(EVIDENCE / "owner-budget-approval.json"),
            original_secondary_seconds=5,
            secondary_seconds=15,
            primary_seconds=2,
            failed_case_id=FAILED_CASE,
            failed_attempt_status=1,
            failed_attempt_wrapper_seconds=5.1079283,
            retry_allowance=1,
            effective_boundary=(
                "Before the sole authorized failed-case secondary retry; "
                "all untouched secondary cases use15s; "
                "original successful cases reused"
            ),
            unchanged_methodology=True,
            unchanged_reference_cases_sha256=identity(
                "reference-case-population-v1", freeze["reference_cases"]
            ),
            unchanged_protocol_sha256=freeze["protocol_sha256"],
            cumulative_consumed=dict(primary=215, secondary=215, total=430, lp=96),
            cumulative_ceilings=dict(primary=798, secondary=799, total=1597),
            new_limits=dict(
                milp_primary=583, milp_secondary=584, lp=0, specialized=17475, baseline=16389
            ),
            budget_amendment=(
                "Owner approved exactly+1 secondary/+1 total after exact reconciliation"
            ),
            carried_guard_seconds=carry,
            projection=p,
            projected_cumulative_guard_seconds=carry
            + p["remaining_guard_seconds_with_25pct_margin"],
            retained_bytes_now=retained,
            inherited_partition_copy_bytes=copied,
            conservative_retained_bytes=conservative,
            old_publications_immutable=True,
            original_journals_and_caches_read_only=True,
            new_output_root=OUTPUT.relative_to(ROOT).as_posix(),
            stop=(
                "Any failed retry or further mandatory15s secondary timeout; no more retries/limits"
            ),
        )
        write_json(AMENDMENT, result)
        print(
            json.dumps(
                dict(
                    amendment_sha256=file_digest(AMENDMENT),
                    projected_guard_seconds=result["projected_cumulative_guard_seconds"],
                    conservative_retained_bytes=conservative,
                )
            )
        )


class Cache:
    """Immutable parent and append-only child; identities remain bound to original freeze."""

    def __init__(self, kind):
        self.parent = r.Cache(PREVIOUS / (kind + "-cache.jsonl"))
        self.child = r.Cache(OUTPUT / (kind + "-cache.jsonl"))
        if self.parent.values.keys() & self.child.values.keys():
            raise ValueError("Recovery case duplicated across generations")
        self.values = self.parent.values | self.child.values

    def get(self, key):
        return (self.parent if key in self.parent.values else self.child).get(key)

    def put(self, key, value):
        if key in self.values:
            raise ValueError("Completed recovery work cannot be overwritten")
        self.child.put(key, value)
        self.values[key] = self.child.values[key]


def check_reference(problem, values, canonical, key, journal, cache, guard):
    import numpy as np
    from scipy.optimize import milp

    def solve(costs, **kwargs):
        stage = "milp_primary" if np.any(costs < 0) else "milp_secondary"
        options = dict(kwargs["options"])
        if options != dict(
            presolve=True, time_limit=2.0 if stage == "milp_primary" else 15.0, mip_rel_gap=0.0
        ):
            raise ValueError("Unexpected corrected-protocol native settings")
        # Corrected secondaries carry a new cache domain so equality-era
        # secondary responses are never reused; primaries keep their original
        # domain and remain reusable without a new native call.
        domain = "reference-native-v1" if stage == "milp_primary" else "reference-native-v2"
        case = identity(domain, [key, stage, options])
        if case in cache.values:
            raw = cache.get(case)
            return SimpleNamespace(
                status=raw["status"],
                message=raw["message"],
                fun=float.fromhex(raw["fun"]) if raw["fun"] is not None else None,
                x=np.array([float.fromhex(v) for v in raw["x"]]) if raw["x"] is not None else None,
            )
        if key == FAILED_CASE and stage == "milp_primary":
            raise RuntimeError("Failed-case primary must reuse exact retained evidence")
        guard.check()
        with journal.call(stage, case) as record:
            result = milp(costs, **kwargs)
            record["solver_status"] = int(result.status)
            if result.status != 0:
                record["status"] = "solver_nonoptimal"
            cache.put(
                case,
                dict(
                    status=int(result.status),
                    message=str(result.message),
                    options=options,
                    fun=float(result.fun).hex()
                    if getattr(result, "fun", None) is not None
                    else None,
                    x=[float(v).hex() for v in result.x]
                    if getattr(result, "x", None) is not None
                    else None,
                    mip_gap=float(result.mip_gap).hex()
                    if getattr(result, "mip_gap", None) is not None
                    else None,
                    mip_node_count=int(result.mip_node_count)
                    if getattr(result, "mip_node_count", None) is not None
                    else None,
                ),
            )
            return result

    checks = r.reference(problem, values, canonical, solver=solve)
    evidence = [asdict(v) for v in checks]
    if len(checks) != 2 or any(not v.solver_optimal or not v.numerical_agreement for v in checks):
        r.block(
            "Mandatory15s reference verification failed; no further retry",
            case_id=key,
            reference=evidence,
        )
    if any(v.objective > canonical.objective for v in checks):
        r.block("Reference exceeds exact canonical objective", case_id=key, reference=evidence)
    if any(
        v.stage == "secondary" and v.exact_objective_equal and not v.minimum_adjustment_equal
        for v in checks
    ):
        r.block("Minimum-adjustment verification mismatch", case_id=key, reference=evidence)
    if any(v.classification == "counterexample" for v in checks):
        r.block(
            "Genuine reference counterexample; stop and preserve evidence",
            case_id=key,
            reference=evidence,
        )
    if any(v.classification == "numerical_artifact" for v in checks):
        r.block(
            "Secondary numerical artifact; verification inconclusive",
            case_id=key,
            reference=evidence,
        )
    return evidence


def configure(amendment):
    r.OUTPUT = OUTPUT
    r.EVIDENCE = EVIDENCE
    r.check_reference = check_reference
    original_config = r.group_configuration

    def configuration(group, freeze, freeze_id):
        return {
            **original_config(group, freeze, freeze_id),
            "execution_amendment_sha256": file_digest(AMENDMENT),
            "execution_controller_commit": amendment["source_commit"],
            "secondary_seconds": 15,
            "primary_seconds": 2,
        }

    r.group_configuration = configuration


def initialize(freeze, amendment):
    OUTPUT.mkdir(exist_ok=True)
    if not (OUTPUT / "inheritance.json").exists():
        path = OUTPUT / "D00"
        if path.exists():
            raise RuntimeError("Interrupted inheritance requires explicit disposition")
        pub = Publication(path, r.group_configuration("D00", freeze, FREEZE_ID))
        inherited = {}
        for marker in sorted((PREVIOUS / "D00").glob("*/partition.json")):
            Publication._verify_partition(marker.parent)
            shutil.copytree(marker.parent, pub.path / marker.parent.name)
            inherited[marker.parent.name] = file_digest(marker)
        write_json(
            OUTPUT / "inheritance.json",
            dict(
                original_seal_sha256=SEAL_ID,
                amendment_sha256=file_digest(AMENDMENT),
                partition_hashes=inherited,
                partitions_reexecuted=0,
                cached_vectors_reused=1516,
                original_complete_evaluations_reused=216,
            ),
        )
    journal = r.Journal(
        OUTPUT / "workload.jsonl",
        FREEZE_ID,
        amendment["carried_guard_seconds"],
        amendment["new_limits"],
    )
    if not any(row["event"] == "continuation_boundary" for row in journal.records()):
        journal.append(
            dict(
                event="continuation_boundary",
                cumulative_primary=215,
                cumulative_secondary=215,
                historical_lp=96,
                predecessor_ledger_sha256=file_digest(PREVIOUS / "workload.jsonl"),
                amendment_sha256=file_digest(AMENDMENT),
            )
        )
    return journal


def execute(number, *, retry=False):
    amendment = json.loads(AMENDMENT.read_text())
    if git("status", "--porcelain"):
        raise RuntimeError("Research requires clean committed controller/amendment")
    if not git("grep", file_digest(AMENDMENT), "HEAD", "--", "docs/"):
        raise RuntimeError("Commit amendment identity before retry")
    if file_digest(Path(__file__)) != amendment["controller_sha256"]:
        raise ValueError("Amended execution controller changed")
    if (OUTPUT / "blocker.json").exists():
        raise RuntimeError("Retained blocker prohibits further work")
    with (
        ownership(ROOT / "data/operations/phase06/host.lock"),
        monitored(
            ROOT,
            EVIDENCE
            / ("resources-retry.json" if retry else f"resources-research-{number:03}.json"),
        ) as guard,
    ):
        freeze = verify_original()
        configure(amendment)
        guard.check(
            admission=True,
            remaining_bytes=amendment["projection"]["remaining_bytes_with_64MiB_evidence"],
        )
        journal = initialize(freeze, amendment)
        with journal.call("segment", "authorized-retry" if retry else f"continuation-{number}"):
            journal.append(dict(event="worker_startup", seconds=perf_counter() - STARTED))
            journal.append(
                dict(
                    event="worker_overhead_reserve",
                    seconds=1,
                    reason="interpreter/stdlib startup and guard-close reserve",
                )
            )
            try:
                for name, digest in freeze["source_sha256"].items():
                    if file_digest(ROOT / name) != digest:
                        raise ValueError("Original scientific/controller source changed")
                for artifact in freeze["artifacts"].values():
                    if file_digest(ROOT / artifact["path"]) != artifact["sha256"]:
                        raise ValueError("Frozen scientific artifact changed")
                caches = {kind: Cache(kind) for kind in ("allocation", "reference", "evaluation")}
                _, inputs, outcomes = r.sources()
                with r.connection(ROOT / "data/tmp/phase07/continuation") as con:
                    if retry:
                        found = []
                        for key in caches["allocation"].values:
                            d = r.restore_decision(caches["allocation"].get(key))
                            case = identity(
                                "final-reference-v1",
                                [
                                    FREEZE_ID,
                                    "D00",
                                    d.policy,
                                    d.epoch.target.isoformat(),
                                    d.reference_id,
                                    d.input_id,
                                    d.id,
                                ],
                            )
                            if case == FAILED_CASE:
                                found.append(d)
                        if len(found) != 1:
                            raise ValueError("Failed fixed allocation identity unavailable")
                        d = found[0]
                        ref = r.saved_reference(inputs["statistics"], r.FULL, "D00")
                        forecast = r.read_forecasts(
                            con, d.epoch, inputs["ml"], inputs["statistical"], inputs["uncertainty"]
                        )[r.SOURCES[d.policy]]
                        if forecast.id != d.input_id or ref.id != d.reference_id:
                            raise ValueError("Failed case input/reference changed")
                        checks = check_reference(
                            ref.problem,
                            forecast.complete(),
                            d.solution,
                            FAILED_CASE,
                            journal,
                            caches["reference"],
                            guard,
                        )
                        write_json(
                            EVIDENCE / "retry-result.json",
                            dict(
                                case_id=FAILED_CASE,
                                decision_id=d.id,
                                primary_reused=True,
                                checks=checks,
                                amendment_sha256=file_digest(AMENDMENT),
                            ),
                        )
                    else:
                        if not (EVIDENCE / "retry-result.json").exists():
                            raise RuntimeError("Successful authorized retry required first")
                        cases = {tuple(case) for case in freeze["reference_cases"]}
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
                                SimpleNamespace(started=guard.started - 25, check=guard.check),
                                cases,
                            ):
                                break
                if not retry:
                    for group in freeze["policies"]:
                        path = OUTPUT / group
                        jobs = [j for j in freeze["jobs"] if j["group"] == group]
                        if (
                            path.exists()
                            and not (path / "manifest.json").exists()
                            and all(
                                (path / j["partition"] / "partition.json").exists() for j in jobs
                            )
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
                        OUTPUT / "blocker.json", dict(reason=str(exc), kind=type(exc).__name__)
                    )
                raise
        print(
            json.dumps(
                dict(
                    new_counts=dict(journal.counts),
                    charged_seconds=journal.charged,
                    complete=all(
                        (OUTPUT / g / "manifest.json").exists() for g in freeze["policies"]
                    ),
                )
            )
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--retry", action="store_true")
    parser.add_argument("--segment", type=int)
    args = parser.parse_args()
    if args.prepare:
        prepare()
    elif args.retry:
        execute(0, retry=True)
    elif args.segment is not None:
        execute(args.segment)
    else:
        parser.error("Choose --prepare, --retry or --segment N")


if __name__ == "__main__":
    main()
