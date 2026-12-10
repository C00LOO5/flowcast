"""Bounded Checkpoint B verification only; refuses final Q1/sensitivity execution."""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/backend/src"))

from flowcast.decision.artifacts import Publication, read_partition, write_json  # noqa: E402
from flowcast.decision.contracts import ORIGINAL, Epoch, encoded, identity  # noqa: E402
from flowcast.decision.evaluation import compare_epoch, summarize  # noqa: E402
from flowcast.decision.fixtures import fixtures  # noqa: E402
from flowcast.decision.inputs import (  # noqa: E402
    Artifact,
    connection,
    read_forecasts,
    read_outcome,
    saved_reference,
)
from flowcast.decision.optimization import optimize  # noqa: E402
from flowcast.decision.policies import PRIMARY, SOURCES, allocate  # noqa: E402
from flowcast.decision.resources import Guard, Ledger, ownership  # noqa: E402
from flowcast.decision.verification import enumerate_optima, lp_bound, reference  # noqa: E402
from flowcast.preprocessing.storage import file_digest  # noqa: E402

EVIDENCE = ROOT / "data/processed/phase07b-verification-v1"
START = datetime(2025, 11, 3, 5, tzinfo=UTC)
OPTIMIZERS = ("P05", "P06", "P07", "P08")


def execution_identity(label):
    paths = list((ROOT / "src/flowcast/decision").glob("*.py")) + [
        Path(__file__),
        ROOT / "apps/backend/src/flowcast_app/decision.py",
    ]
    snapshot = EVIDENCE / "execution-sources"
    snapshot.mkdir(exist_ok=True)
    sources = {}
    for path in paths:
        digest = file_digest(path)
        target = snapshot / (digest + ".txt")
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(path.read_bytes())
        sources[path.relative_to(ROOT).as_posix()] = digest
    write_json(
        EVIDENCE / f"identity-{label}.json",
        {
            "sources": sources,
            "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "dirty": bool(
                subprocess.check_output(["git", "status", "--porcelain"], text=True).strip()
            ),
            "versions": {n: version(n) for n in ("scipy", "numpy", "duckdb", "pyarrow")},
            "locks": {
                p: file_digest(ROOT / p)
                for p in ("uv.lock", "apps/backend/uv.lock", "apps/frontend/package-lock.json")
            },
        },
    )


def tracked_optimizer(ledger, kind="specialized"):
    def call(problem, values):
        with ledger.call(kind):
            return optimize(problem, values)

    return call


def reference_checks(problem, values, canonical, ledger, *, case_key=None):
    import numpy as np
    from scipy.optimize import milp

    def solve(c, **kwargs):
        kind = "milp_primary" if np.any(c < 0) else "milp_secondary"
        with ledger.call(kind) as details:
            result = milp(c, **kwargs)
            details["solver_status"] = int(result.status)
            if result.status != 0:
                details["status"] = "solver_nonoptimal"
            return result

    result_key = identity(
        "reference-case-v1", [case_key, problem.reference, problem.budget, problem.penalty, values]
    )
    cache_path = EVIDENCE / "verified-reference-cache.json"
    if cache_path.exists():
        cached = json.loads(cache_path.read_text()).get(result_key)
        if cached is not None:
            if cached["canonical"] != encoded(asdict(canonical)):
                raise AssertionError("Retained canonical reference case changed")
            return cached["reference"]
    rows = reference(problem, values, canonical, solver=solve)
    with (EVIDENCE / "reference-attempts.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(
            json.dumps(
                encoded({"reference": [asdict(r) for r in rows], "canonical": asdict(canonical)}),
                sort_keys=True,
            )
            + "\n"
        )
    if not rows or any(not r.solver_optimal or not r.numerical_agreement for r in rows):
        raise AssertionError(f"Reference verification failed: {rows}")
    if any(r.objective > canonical.objective for r in rows):
        raise AssertionError("Reference exact objective exceeds canonical optimum")
    if any(
        r.exact_objective_equal and not r.minimum_adjustment_equal
        for r in rows
        if r.stage == "secondary"
    ):
        raise AssertionError("Reference minimum adjustment mismatch")
    return [asdict(r) for r in rows]


def synthetic(ledger, guard):
    population = fixtures()
    frozen = [{"id": n, "problem": asdict(p), "values": v} for n, p, v in population]
    if json.loads((EVIDENCE / "fixtures.json").read_text()) != encoded(frozen):
        raise ValueError("Prospective fixture population changed")
    results = []
    for name, problem, values in population:
        guard.check()
        solution = tracked_optimizer(ledger, "specialized_synthetic")(problem, values)
        with ledger.call("enumeration"):
            oracle = enumerate_optima(problem, values)
        if solution.objective != oracle["objective"] or solution.adjustment != oracle["adjustment"]:
            raise AssertionError("Independent exhaustive enumeration mismatch")
        checks = reference_checks(problem, values, solution, ledger)
        with ledger.call("lp_synthetic") as details:
            bound = lp_bound(problem, values, solution)
            if not bound["bound_agreement"]:
                details["status"] = "failed"
                raise AssertionError("LP upper bound failure")
        record = {
            "id": name,
            "solution": asdict(solution),
            "oracle": oracle,
            "reference": checks,
            "lp": bound,
        }
        results.append(record)
        with (EVIDENCE / "synthetic-progress.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(encoded(record), sort_keys=True) + "\n")
    write_json(EVIDENCE / "synthetic.json", {"cases": results, "passed": True})


def sources():
    from flowcast_app.catalog import Catalog
    from flowcast_app.config import Settings
    from flowcast_app.decision import decision_sources

    catalog = Catalog(Settings(workspace=ROOT))
    inputs = decision_sources(catalog, ORIGINAL)
    observation_key = "observations-2025-11"
    inputs["outcomes"] = Artifact(
        catalog.verify(observation_key), catalog.entries[observation_key].sha256, ORIGINAL
    )
    return catalog, inputs


def retained_lp(problem, forecast, canonical, ledger):
    key = identity("lp-case-v1", [forecast.id, problem.reference, problem.budget, problem.penalty])
    cache = EVIDENCE / "lp-reference-cache.jsonl"
    if cache.exists():
        for line in cache.read_text().splitlines():
            record = json.loads(line)
            if record["case_id"] == key:
                bound = record["bound"]
                if not bound["bound_agreement"] or bound["upper_bound"] + 1e-6 + 1e-9 * abs(
                    bound["upper_bound"]
                ) < float(canonical.objective):
                    raise AssertionError("Retained LP bound mismatch")
                return bound
    with ledger.call("lp_real", limit=24):
        bound = lp_bound(problem, forecast.complete(), canonical)
        if not bound["bound_agreement"]:
            raise AssertionError("Real LP bound failure")
    with cache.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"case_id": key, "bound": bound}) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    return bound


def publication(inputs, ref):
    path = EVIDENCE / "development"
    config = {
        "schema": "phase07b-development-v1",
        "version": ORIGINAL,
        "start": START,
        "end": START + timedelta(hours=168),
        "scenario": ref.id,
        "inputs": {k: v.sha256 for k, v in inputs.items()},
        "protocol": json.loads(
            (ROOT / "data/processed/phase07a-specification-v1/completion-manifest.json").read_text()
        )["files"]["docs/research/038-phase07-prospective-decision-protocol.md"],
    }
    return Publication(path, config, resume=path.exists())


def repeat(inputs, ref, ledger, guard):
    pub = publication(inputs, ref)
    baseline, checks = [], []
    with connection(ROOT / "data/tmp/phase07/retained") as con:
        for offset in (0, 6, 12, 18):
            guard.check()
            epoch = Epoch(START + timedelta(hours=offset - 1), ORIGINAL)
            forecasts = read_forecasts(
                con, epoch, inputs["ml"], inputs["statistical"], inputs["uncertainty"]
            )
            first, failures = allocate(
                ref, epoch, forecasts, OPTIMIZERS, optimizer=tracked_optimizer(ledger)
            )
            if failures:
                raise AssertionError(failures)
            second, failures = allocate(
                ref,
                epoch,
                forecasts,
                OPTIMIZERS,
                optimizer=tracked_optimizer(ledger, "specialized_repeat"),
            )
            if failures or {p: d.id for p, d in first.items()} != {
                p: d.id for p, d in second.items()
            }:
                raise AssertionError("Deterministic repetition mismatch")
            for policy in OPTIMIZERS:
                values = forecasts[SOURCES[policy]].complete()
                a = reference_checks(ref.problem, values, first[policy].solution, ledger)
                b = reference_checks(ref.problem, values, second[policy].solution, ledger)
                checks.append(
                    {
                        "epoch": epoch.origin,
                        "policy": policy,
                        "first": a,
                        "repeat": b,
                        "canonical_identity_equal": True,
                    }
                )
            baseline.extend(first.values())
    pub.partition(
        "prelude", tuple(baseline), {"repetition": checks}, {"specialized": 16, "repeat": 16}
    )
    assert read_partition(pub.path / "prelude") == tuple(baseline)
    write_json(EVIDENCE / "repeat.json", {"cases": 16, "reference": checks, "passed": True})


def run_period(inputs, ref, ledger, guard, *, day=None, dst=False):
    start = datetime(2025, 11, 2, 4, tzinfo=UTC) if dst else START + timedelta(days=day)
    hours = 25 if dst else 24
    if dst:
        pub = Publication(
            EVIDENCE / "dst",
            {
                "start": start,
                "hours": hours,
                "scenario": ref.id,
                "inputs": {k: v.sha256 for k, v in inputs.items()},
            },
        )
    else:
        pub = publication(inputs, ref)
    cache = (
        {(d.epoch, d.policy): d for d in read_partition(pub.path / "prelude")} if not dst else {}
    )
    new, scoring, references, lp_rows = [], [], [], []
    own = {p: [] for p in PRIMARY}
    with connection(ROOT / "data/tmp/phase07/retained") as con:
        for offset in range(hours):
            guard.check(remaining_bytes=20 * 1024**2)
            epoch = Epoch(start + timedelta(hours=offset - 1), ORIGINAL)
            forecasts = read_forecasts(
                con, epoch, inputs["ml"], inputs["statistical"], inputs["uncertainty"]
            )
            cached = {p: d for (e, p), d in cache.items() if e == epoch}
            decisions, failures = allocate(
                ref, epoch, forecasts, cache=cached, optimizer=tracked_optimizer(ledger)
            )
            if failures:
                raise AssertionError(failures)
            new.extend(d for p, d in decisions.items() if p not in cached)
            if day == 0:
                for policy in OPTIMIZERS:
                    if policy not in cached:
                        references.extend(
                            reference_checks(
                                ref.problem,
                                forecasts[SOURCES[policy]].complete(),
                                decisions[policy].solution,
                                ledger,
                                case_key=(epoch.origin, policy, "pilot"),
                            )
                        )
                    if offset < 6:
                        lp_rows.append(
                            retained_lp(
                                ref.problem,
                                forecasts[SOURCES[policy]],
                                decisions[policy].solution,
                                ledger,
                            )
                        )
            outcome = read_outcome(con, epoch, inputs["outcomes"])
            primary = compare_epoch(ref, epoch, decisions, failures, outcome, outcome.released_at)
            point = compare_epoch(
                ref, epoch, decisions, failures, outcome, outcome.released_at, PRIMARY[:6]
            )
            scoring.append(
                {
                    "epoch": epoch.origin,
                    "primary_reason": primary["reason"],
                    "point_reason": point["reason"],
                    "support_id": primary["support_id"],
                    "evaluations": {p: asdict(v) for p, v in primary["own"].items()},
                }
            )
            if primary["included"]:
                for p, value in primary["own"].items():
                    own[p].append(value)
    summary = {
        p: summarize(
            v,
            scheduled=hours,
            executed=hours,
            feasible=hours,
            optimal=hours if p not in ("P01", "P02", "P03") else 0,
        )
        for p, v in own.items()
    }
    name = "dst" if dst else f"day{day}"
    pub.partition(
        name,
        tuple(new),
        {"scheduled": scoring, "summary": summary, "reference": references, "lp": lp_rows},
        {
            "cached": len(cache) if day == 0 else 0,
            "physical_decisions": len(new),
            "logical_epochs": hours * 8,
        },
    )
    assert read_partition(pub.path / name) == tuple(new)
    if dst or day == 6:
        pub.complete()
    write_json(
        EVIDENCE / f"{name}-results.json",
        {
            "hours": hours,
            "included": len(own["P01"]),
            "summary": summary,
            "physical_new": len(new),
            "reference_stages": len(references),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("synthetic", "repeat", "dst", "pilot", "week"))
    parser.add_argument("--day", type=int, choices=range(1, 7))
    parser.add_argument("--attempt", type=int, default=1, choices=range(1, 4))
    args = parser.parse_args()
    os.chdir(ROOT)
    if args.stage == "week" and args.day is None:
        parser.error("week requires --day 1..6; final Q1 is unsupported")
    for resource in EVIDENCE.glob("resources-*.json"):
        if json.loads(resource.read_text())["breach"]:
            raise RuntimeError("Retained resource breach prevents further admission")
    for requirement in {
        "repeat": ["synthetic"],
        "dst": ["repeat"],
        "pilot": ["dst-results"],
        "week": ["day0"],
    }.get(args.stage, []):
        if not (
            EVIDENCE / f"{requirement}{'-results' if requirement.startswith('day') else ''}.json"
        ).exists():
            raise RuntimeError("Preceding correctness/resource gate incomplete")
    label = args.stage + (f"-{args.day}" if args.day else "")
    if args.attempt != 1:
        label += f"-attempt{args.attempt}"
    completed = {
        "synthetic": "synthetic",
        "repeat": "repeat",
        "dst": "dst-results",
        "pilot": "day0-results",
        "week": f"day{args.day}-results",
    }[args.stage]
    if (EVIDENCE / f"{completed}.json").exists():
        raise FileExistsError("Stage already completed; use retained evidence, no repeated calls")
    if args.stage == "week" and not (EVIDENCE / f"day{args.day - 1}-results.json").exists():
        raise RuntimeError("Previous bounded development day incomplete")
    execution_identity(label)
    ledger = Ledger(EVIDENCE / "workload.jsonl")
    with ownership(ROOT / "data/operations/phase06/host.lock"):
        try:
            guard = Guard(ROOT)
        except RuntimeError as exc:
            write_json(
                EVIDENCE / f"resources-{label}.json",
                {"breach": str(exc), "measurements": getattr(exc, "measurements", {})},
            )
            raise
        started = perf_counter()
        try:
            with ledger.call("segment"):
                if args.stage == "synthetic":
                    synthetic(ledger, guard)
                else:
                    _, inputs = sources()
                    ref = saved_reference(inputs["statistics"], ORIGINAL)
                    if args.stage == "repeat":
                        repeat(inputs, ref, ledger, guard)
                    else:
                        run_period(
                            inputs,
                            ref,
                            ledger,
                            guard,
                            day=0 if args.stage == "pilot" else args.day,
                            dst=args.stage == "dst",
                        )
                guard.check()
        finally:
            write_json(EVIDENCE / f"resources-{label}.json", guard.close())
    counts = Counter(r["kind"] for r in ledger.records() if r["event"] == "started")
    print(
        json.dumps(
            {"stage": label, "seconds": perf_counter() - started, "counts": counts}, indent=2
        )
    )


if __name__ == "__main__":
    main()
