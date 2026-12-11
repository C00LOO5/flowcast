"""Independent exact verification and reconstruction for Phase 07 decision publications.

Verifies partition manifests and hashes and independently checks exact rational
objectives, capacity conservation, adjustment conservation, and DuckDB actual
outcome joins against published allocations without calling any solver or
modifying sealed Phase 07 manifests.
"""

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from time import perf_counter

import pyarrow as pa

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
SCRIPTS = ROOT / "scripts"
for entry in (str(SRC), str(SCRIPTS)):
    if entry not in sys.path:
        sys.path.insert(0, entry)

import run_decision_research as r  # noqa: E402

from flowcast.decision.artifacts import (  # noqa: E402
    Publication,
    read_metadata,
    read_partition,
    write_json,
)
from flowcast.decision.contracts import rational  # noqa: E402
from flowcast.decision.inputs import (  # noqa: E402
    connection,
    read_forecasts,
    read_outcome,
    saved_reference,
)
from flowcast.preprocessing.storage import file_digest  # noqa: E402


def verify_partitions(
    *,
    publication_root: Path,
    freeze_path: Path,
    output_dir: Path,
    prior_metrics_dir: Path | None,
    groups_filter: set[str] | None,
    max_seconds: float | None,
    verify_only: bool,
) -> dict:
    """Reconstruct or hash-verify published decision partitions."""
    started = perf_counter()
    output_dir.mkdir(parents=True, exist_ok=True)
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    freeze_sha = file_digest(freeze_path)
    inputs, outcomes = (None, None) if verify_only else r.sources()[1:]

    verified_existing = 0
    reconstructed = 0
    missing = 0
    spill_dir = ROOT / "data/tmp/phase08-decision-verify"
    spill_dir.mkdir(parents=True, exist_ok=True)

    with connection(spill_dir) as con:
        for job in freeze["jobs"]:
            group = job["group"]
            if groups_filter and group not in groups_filter:
                continue
            directory = publication_root / group / job["partition"]
            marker = directory / "partition.json"
            filename = f"{group}-{job['partition']}.json"
            prior_file = prior_metrics_dir / filename if prior_metrics_dir else None
            dest_file = output_dir / filename

            if prior_file and prior_file.exists():
                previous = json.loads(prior_file.read_text(encoding="utf-8"))
                assert previous["partition_sha256"] == file_digest(marker), filename
                verified_existing += 1
                continue
            if dest_file.exists():
                previous = json.loads(dest_file.read_text(encoding="utf-8"))
                assert previous["partition_sha256"] == file_digest(marker), filename
                verified_existing += 1
                continue
            if not marker.exists():
                missing += 1
                continue

            Publication._verify_partition(directory)
            if verify_only:
                verified_existing += 1
                continue
            if max_seconds is not None and perf_counter() - started > max_seconds:
                break

            decisions = read_partition(directory)
            metadata = read_metadata(directory, "evaluation")
            scheduled = {row["epoch"]: row for row in metadata["scheduled"]}
            scenario = group if group in r.SCENARIOS else "D00"
            reference = saved_reference(inputs["statistics"], r.FULL, scenario)
            assert reference.id == freeze["references"][scenario]["id"]
            con.register(
                "reference_vector",
                pa.table(
                    {
                        "zone_id": list(reference.problem.zones),
                        "b": list(reference.problem.reference),
                    }
                ),
            )
            first = min(d.epoch.target for d in decisions)
            end = max(d.epoch.target for d in decisions) + r.HOUR
            cte = """WITH a AS (SELECT * FROM read_parquet(?)),
e AS (
    SELECT decision_id,
           json_extract_string(payload, '$.epoch.origin')::TIMESTAMPTZ AS origin
    FROM read_parquet(?)
),
y AS (SELECT * FROM read_parquet(?) WHERE timestamp_utc>=? AND timestamp_utc<?),
j AS (SELECT a.*,y.pickup_count,y.target_available,v.b FROM a JOIN e USING(decision_id)
JOIN reference_vector v USING(zone_id) LEFT JOIN y ON a.zone_id=y.zone_id
AND y.timestamp_utc=e.origin+INTERVAL 1 HOUR)
SELECT decision_id,count(*),count(pickup_count),bool_and(target_available),sum(abs(x-b)),
list(least(x,pickup_count) ORDER BY zone_id),list(greatest(pickup_count-x,0) ORDER BY zone_id),
list(greatest(x-pickup_count,0) ORDER BY zone_id),sum(pickup_count)
FROM j GROUP BY decision_id"""
            rows = con.execute(
                cte,
                [
                    str(directory / "allocations.parquet"),
                    str(directory / "epochs.parquet"),
                    [str(a.path) for a in outcomes.values()],
                    first,
                    end,
                ],
            ).fetchall()
            actual = {row[0]: row[1:] for row in rows}
            assert len(actual) == len(decisions)
            forecasts = {}
            counts = Counter()
            totals = {}
            geography = {}
            exactchecks = 0
            epoch_metrics = {}
            for d in decisions:
                policy = d.policy
                target_iso = d.epoch.origin.isoformat()
                alloc = d.solution.allocation
                problem = reference.problem
                assert len(alloc) == 263 and all(type(v) is int and v >= 0 for v in alloc)
                twice = sum(abs(a - b) for a, b in zip(alloc, problem.reference, strict=True))
                assert sum(alloc) == problem.capacity and twice % 2 == 0
                assert twice // 2 <= problem.budget
                assert twice // 2 == d.solution.adjustment
                if group == "H01":
                    outcome = read_outcome(
                        con,
                        d.epoch,
                        outcomes[d.epoch.target.astimezone(r.NY).strftime("%Y-%m")],
                    )
                    values = outcome.values
                elif policy == "P01":
                    values = (0,) * 263
                else:
                    if target_iso not in forecasts:
                        forecasts[target_iso] = read_forecasts(
                            con, d.epoch, inputs["ml"], inputs["statistical"], inputs["uncertainty"]
                        )
                    forecast = forecasts[target_iso][r.SOURCES[policy]]
                    assert forecast.id == d.input_id
                    values = forecast.complete()
                served = sum(
                    (min(Fraction(a), rational(v)) for a, v in zip(alloc, values, strict=True)),
                    Fraction(),
                )
                assert served == d.solution.served
                assert served - problem.penalty * (twice // 2) == d.solution.objective
                exactchecks += 1
                counts[policy] += 1
                count, available, valid, sql_twice, s, u, idle, total = actual[d.id]
                assert count == 263 and sql_twice == twice
                own = scheduled[target_iso]["evaluations"].get(policy)
                if own:
                    epoch_metrics.setdefault(target_iso, {})[policy] = {
                        k: own[k]
                        for k in (
                            "decision_id",
                            "support_key",
                            "actual_total",
                            "capacity",
                            "utility",
                            "adjustment",
                            "cost",
                        )
                    }
                    assert available == 263 and valid
                    assert s == own["served"] and u == own["unserved"] and idle == own["unused"]
                    assert total == own["actual_total"] and own["capacity"] == problem.capacity
                    assert Fraction(*map(int, own["cost"])) == problem.penalty * (twice // 2)
                    assert Fraction(*map(int, own["utility"])) == sum(s) - problem.penalty * (
                        twice // 2
                    )
                else:
                    assert (
                        not valid
                        or available < 263
                        or policy in scheduled[target_iso].get("failures", {})
                    )
                for mode, reason in (
                    ("primary", scheduled[target_iso]["primary_reason"]),
                    ("point_only", scheduled[target_iso]["point_reason"]),
                ):
                    if (
                        reason != "included"
                        or not own
                        or (mode == "point_only" and policy in ("P07", "P08", "S01", "H01"))
                    ):
                        continue
                    key = mode + ":" + policy
                    acc = totals.setdefault(
                        key,
                        dict(
                            epochs=0,
                            served=0,
                            actual=0,
                            unserved=0,
                            unused=0,
                            capacity=0,
                            adjustment=0,
                            cost=Fraction(),
                            utility=Fraction(),
                            planning=Fraction(),
                        ),
                    )
                    acc["epochs"] += 1
                    acc["served"] += sum(s)
                    acc["actual"] += total
                    acc["unserved"] += sum(u)
                    acc["unused"] += sum(idle)
                    acc["capacity"] += problem.capacity
                    acc["adjustment"] += twice // 2
                    acc["cost"] += problem.penalty * (twice // 2)
                    acc["utility"] += sum(s) - problem.penalty * (twice // 2)
                    acc["planning"] += d.solution.objective
                    zones = geography.setdefault(key, dict(served=[0] * 263, actual=[0] * 263))
                    for i in range(263):
                        zones["served"][i] += s[i]
                        zones["actual"][i] += s[i] + u[i]
            write_json(
                dest_file,
                dict(
                    group=group,
                    partition=job["partition"],
                    partition_sha256=file_digest(marker),
                    freeze_sha256=freeze_sha,
                    independent_objectives=exactchecks,
                    physical_counts=dict(counts),
                    outcome_vectors=len(rows),
                    totals=totals,
                    geography=geography,
                    reasons={
                        mode: dict(Counter(row[mode + "_reason"] for row in scheduled.values()))
                        for mode in ("primary", "point")
                    },
                    epoch_metrics=epoch_metrics,
                    support={
                        t: {
                            k: row[k]
                            for k in (
                                "primary_reason",
                                "point_reason",
                                "support_id",
                                "point_support_id",
                            )
                        }
                        for t, row in scheduled.items()
                    },
                    reference=metadata["reference"],
                    passed=True,
                    new_optimization_calls=0,
                ),
            )
            reconstructed += 1

    return dict(
        verified_existing_partitions=verified_existing,
        newly_reconstructed_partitions=reconstructed,
        missing_partitions=missing,
        elapsed_seconds=round(perf_counter() - started, 3),
        new_optimization_calls=0,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Independently verify and reconstruct Phase 07 decision partitions."
    )
    parser.add_argument(
        "--publication-root",
        type=Path,
        default=ROOT / "data/processed/phase07-final-v4",
        help="Path to published decision experiment directory.",
    )
    parser.add_argument(
        "--freeze",
        type=Path,
        default=ROOT / "data/processed/phase07c-verification-v1/final-execution-freeze.json",
        help="Path to frozen execution specification JSON.",
    )
    parser.add_argument(
        "--prior-metrics-dir",
        type=Path,
        default=ROOT / "data/processed/phase07c-final-execution-v1/independent-metrics",
        help="Optional directory of earlier reconstructed partition JSONs.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data/tmp/phase08-independent-metrics",
        help="Fresh destination directory for reconstructed partition JSONs.",
    )
    parser.add_argument(
        "--groups",
        nargs="*",
        default=None,
        help="Optional subset of experiment groups (e.g. D00 D01).",
    )
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=None,
        help="Optional soft wall-clock bound for bounded incremental runs.",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Check partition manifests and hashes without writing reconstructed files.",
    )
    args = parser.parse_args()
    summary = verify_partitions(
        publication_root=args.publication_root,
        freeze_path=args.freeze,
        output_dir=args.output_dir,
        prior_metrics_dir=(args.prior_metrics_dir if args.prior_metrics_dir.is_dir() else None),
        groups_filter=set(args.groups) if args.groups else None,
        max_seconds=args.max_seconds,
        verify_only=args.verify_only,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
