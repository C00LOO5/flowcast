"""Consolidate independently reconstructed Phase 07 partition metrics.

Reads verified per-partition JSON summaries (defaulting to the Phase 07
reconstructed sets under data/processed/) and computes Q1 primary totals,
D01-D07 sensitivity comparisons, 503-epoch S01 quantile comparisons, H01
hindsight and valid regret, borough totals, and the 620-case reference census
with zero solver or optimization calls.
"""

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from flowcast.decision.artifacts import write_json  # noqa: E402
from flowcast.decision.contracts import ZONES  # noqa: E402

REFERENCE = ROOT / "data/raw/taxi_zone_lookup.csv"
BOROUGHS = {"Bronx", "Brooklyn", "EWR", "Manhattan", "Queens", "Staten Island"}


def load_boroughs(reference: Path) -> dict[int, str]:
    """Map all modeled TLC LocationIDs to their official borough labels."""
    zones = {}
    seen = set()
    with reference.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)
        if not {"LocationID", "Borough"} <= set(rows.fieldnames or ()):
            raise ValueError("Taxi-zone lookup must contain LocationID and Borough columns.")
        for row in rows:
            zone = int(row["LocationID"])
            if zone in seen:
                raise ValueError(f"Duplicate LocationID in taxi-zone lookup: {zone}")
            seen.add(zone)
            if zone not in (264, 265):
                zones[zone] = row["Borough"]

    missing = set(ZONES) - zones.keys()
    unexpected = zones.keys() - set(ZONES)
    if missing or unexpected:
        raise ValueError(
            f"Invalid taxi-zone population: missing {sorted(missing)}, "
            f"unexpected {sorted(unexpected)}"
        )
    if set(zones.values()) != BOROUGHS or {z for z in zones if zones[z] == "EWR"} != {1}:
        raise ValueError("Invalid borough labels or Newark Airport (EWR) assignment.")
    return zones


def _borough_totals(by_zone: dict, borough_by_zone: dict[int, str], overall: dict) -> dict:
    totals = {borough: dict(served=0, actual=0) for borough in sorted(BOROUGHS)}
    for zone, served, actual in zip(ZONES, by_zone["served"], by_zone["actual"], strict=True):
        counts = totals[borough_by_zone[zone]]
        counts["served"] += served
        counts["actual"] += actual
    if any(
        sum(row[field] for row in totals.values()) != overall[field]
        for field in ("served", "actual")
    ):
        raise ValueError("Borough service does not reconcile to overall served and actual counts.")
    return totals


def _add_epoch(bucket: dict, ev: dict) -> None:
    bucket["epochs"] += 1
    cost = Fraction(*map(int, ev["cost"]))
    utility = Fraction(*map(int, ev["utility"]))
    served = int(utility + cost)
    actual_total = ev["actual_total"]
    capacity = ev["capacity"]
    bucket["served"] += served
    bucket["actual_total"] += actual_total
    bucket["unserved"] += actual_total - served
    bucket["unused"] += capacity - served
    bucket["capacity"] += capacity
    bucket["adjustment_volume"] += ev["adjustment"]
    bucket["cost"] += cost
    bucket["utility"] += utility


def _empty_bucket() -> dict:
    return dict(
        epochs=0,
        served=0,
        actual_total=0,
        unserved=0,
        unused=0,
        capacity=0,
        adjustment_volume=0,
        cost=Fraction(),
        utility=Fraction(),
    )


def _finalize_bucket(row: dict) -> dict:
    return dict(
        epochs=row["epochs"],
        served=row["served"],
        actual_total=row["actual_total"],
        unserved=row["unserved"],
        unused=row["unused"],
        capacity=row["capacity"],
        utilization=str(Fraction(row["served"], row["capacity"])) if row["capacity"] else None,
        coverage=str(Fraction(row["served"], row["actual_total"])) if row["actual_total"] else None,
        adjustment_volume=row["adjustment_volume"],
        adjustment_cost=str(row["cost"]),
        realized_utility=str(row["utility"]),
    )


def consolidate_metrics(
    *,
    metric_dirs: list[Path],
    publication_root: Path,
    reference: Path = REFERENCE,
) -> dict:
    """Aggregate independent per-partition metric JSONs into final research tables."""
    borough_by_zone = load_boroughs(reference)
    seen_names: set[str] = set()
    files: list[Path] = []
    for directory in metric_dirs:
        for item in sorted(directory.glob("*.json")):
            if item.name in seen_names:
                raise ValueError(f"Duplicate partition metric file: {item.name}")
            seen_names.add(item.name)
            files.append(item)
    if not files:
        raise FileNotFoundError("No independent partition metric JSON files found.")

    partitions = [json.loads(p.read_text(encoding="utf-8")) for p in files]
    groups = Counter(p["group"] for p in partitions)
    completed_groups = [
        g
        for g in ("D00", "D01", "D02", "D03", "D04", "D05", "D06", "D07", "S01", "H01")
        if (publication_root / g / "manifest.json").exists()
    ]

    aggregate: dict = {}
    geography: dict = {}
    d00_epochs: dict = {}
    s01_epochs: dict = {}
    h01_epochs: dict = {}
    h01_verified_epochs: set[str] = set()

    for record in partitions:
        group = record["group"]
        target = aggregate.setdefault(group, {})
        for key, totals in record["totals"].items():
            row = target.setdefault(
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
            for field in (
                "epochs",
                "served",
                "actual",
                "unserved",
                "unused",
                "capacity",
                "adjustment",
            ):
                row[field] += totals[field]
            for field in ("cost", "utility", "planning"):
                row[field] += Fraction(*map(int, totals[field]))
        geo = geography.setdefault(group, {})
        for key, zones in record["geography"].items():
            zone_acc = geo.setdefault(key, dict(served=[0] * len(ZONES), actual=[0] * len(ZONES)))
            for i, (_, served, actual) in enumerate(
                zip(ZONES, zones["served"], zones["actual"], strict=True)
            ):
                zone_acc["served"][i] += served
                zone_acc["actual"][i] += actual
        if group == "D00":
            for t, em in record["epoch_metrics"].items():
                d00_epochs[t] = em
        elif group == "S01":
            for t, em in record["epoch_metrics"].items():
                s01_epochs[t] = em
        elif group == "H01":
            for t, em in record["epoch_metrics"].items():
                h01_epochs[t] = em
            for ref_row in record["reference"]:
                if ref_row["checks"][-1].get("disposition") == "verified":
                    h01_verified_epochs.add(ref_row["target"])

    h01_verified_origins = {
        (datetime.fromisoformat(t) - timedelta(hours=1)).isoformat() for t in h01_verified_epochs
    }

    def summary(group: str, key: str) -> dict:
        row = aggregate[group][key]
        coverage = Fraction(row["served"], row["actual"]) if row["actual"] else None
        return dict(
            epochs=row["epochs"],
            served=row["served"],
            actual_total=row["actual"],
            unserved=row["unserved"],
            unused=row["unused"],
            capacity=row["capacity"],
            utilization=str(Fraction(row["served"], row["capacity"])) if row["capacity"] else None,
            coverage=str(coverage) if coverage is not None else None,
            adjustment_volume=row["adjustment"],
            adjustment_cost=str(row["cost"]),
            realized_utility=str(row["utility"]),
            planning_objective=str(row["planning"]),
        )

    def paired_comparisons(table: dict) -> dict:
        out = {}
        if "primary:P05" in table and "primary:P06" in table:
            p06_served = table["primary:P06"]["served"]
            p05_served = table["primary:P05"]["served"]
            out["forecast_contribution"] = dict(
                statement="Paired ML03 minus B05 under the same exact allocation algorithm",
                ml03_minus_b05_served=p06_served - p05_served,
                ml03_minus_b05_utility=str(
                    Fraction(table["primary:P06"]["realized_utility"])
                    - Fraction(table["primary:P05"]["realized_utility"])
                ),
                ml03_minus_b05_planning=str(
                    Fraction(table["primary:P06"]["planning_objective"])
                    - Fraction(table["primary:P05"]["planning_objective"])
                ),
            )
        if "primary:P05" in table and "primary:P02" in table:
            out["algorithm_contribution_B05"] = dict(
                statement="Paired exact minus proportional under the B05 forecast source",
                exact_minus_proportional_served=table["primary:P05"]["served"]
                - table["primary:P02"]["served"],
                exact_minus_proportional_utility=str(
                    Fraction(table["primary:P05"]["realized_utility"])
                    - Fraction(table["primary:P02"]["realized_utility"])
                ),
            )
        if "primary:P06" in table and "primary:P03" in table:
            out["algorithm_contribution_ML03"] = dict(
                statement="Paired exact minus proportional under the ML03 forecast source",
                exact_minus_proportional_served=table["primary:P06"]["served"]
                - table["primary:P03"]["served"],
                exact_minus_proportional_utility=str(
                    Fraction(table["primary:P06"]["realized_utility"])
                    - Fraction(table["primary:P03"]["realized_utility"])
                ),
            )
        if "primary:P07" in table and "primary:P08" in table:
            p07_served = table["primary:P07"]["served"]
            p08_served = table["primary:P08"]["served"]
            out["quantile_contribution"] = dict(
                statement="Paired q50 minus q90 under the U01 marginal quantile forecasts",
                q50_minus_q90_served=p07_served - p08_served,
                q50_minus_q90_utility=str(
                    Fraction(table["primary:P07"]["realized_utility"])
                    - Fraction(table["primary:P08"]["realized_utility"])
                ),
            )
        return out

    d00 = {key: summary("D00", key) for key in sorted(aggregate.get("D00", {}))}
    sensitivities = {}
    sensitivity_comparisons = {}
    for group in ("D01", "D02", "D03", "D04", "D05", "D06", "D07"):
        if group in aggregate:
            table = {key: summary(group, key) for key in sorted(aggregate[group])}
            sensitivities[group] = table
            sensitivity_comparisons[group] = paired_comparisons(table)

    quantile_support: dict = {}
    quantile_comparisons: dict = {}
    if s01_epochs and d00_epochs:
        s01_keys = sorted(t for t in s01_epochs if t in d00_epochs)
        q_buckets = {p: _empty_bucket() for p in ("P01", "P05", "P06", "P07", "P08", "S01")}
        for t in s01_keys:
            _add_epoch(q_buckets["S01"], s01_epochs[t]["S01"])
            for p in ("P01", "P05", "P06", "P07", "P08"):
                _add_epoch(q_buckets[p], d00_epochs[t][p])
        quantile_support = {p: _finalize_bucket(b) for p, b in q_buckets.items()}
        q_p07 = quantile_support["P07"]
        q_p08 = quantile_support["P08"]
        q_s01 = quantile_support["S01"]
        quantile_comparisons = dict(
            support_epochs=len(s01_keys),
            q50_minus_q10_served=q_p07["served"] - q_s01["served"],
            q50_minus_q10_utility=str(
                Fraction(q_p07["realized_utility"]) - Fraction(q_s01["realized_utility"])
            ),
            q50_minus_q90_served=q_p07["served"] - q_p08["served"],
            q50_minus_q90_utility=str(
                Fraction(q_p07["realized_utility"]) - Fraction(q_p08["realized_utility"])
            ),
            q90_minus_q10_served=q_p08["served"] - q_s01["served"],
            q90_minus_q10_utility=str(
                Fraction(q_p08["realized_utility"]) - Fraction(q_s01["realized_utility"])
            ),
        )

    hindsight_full: dict = {}
    hindsight_verified: dict = {}
    if "H01" in aggregate and "primary:H01" in aggregate["H01"] and d00:
        h01_full = summary("H01", "primary:H01")
        h01_full_util = Fraction(h01_full["realized_utility"])
        hindsight_full = dict(
            epochs=h01_full["epochs"],
            h01=h01_full,
            regret={
                p: dict(
                    policy_served=d00[f"primary:{p}"]["served"],
                    hindsight_served=h01_full["served"],
                    served_gap=h01_full["served"] - d00[f"primary:{p}"]["served"],
                    policy_utility=d00[f"primary:{p}"]["realized_utility"],
                    hindsight_utility=h01_full["realized_utility"],
                    regret=str(h01_full_util - Fraction(d00[f"primary:{p}"]["realized_utility"])),
                )
                for p in ("P01", "P02", "P03", "P05", "P06", "P07", "P08")
            },
        )
    verified_intersect = sorted(h01_verified_origins & set(h01_epochs) & set(d00_epochs))
    if verified_intersect:
        h01_ver_buckets = {
            p: _empty_bucket() for p in ("P01", "P02", "P03", "P05", "P06", "P07", "P08", "H01")
        }
        for t in verified_intersect:
            _add_epoch(h01_ver_buckets["H01"], h01_epochs[t]["H01"])
            for p in ("P01", "P02", "P03", "P05", "P06", "P07", "P08"):
                _add_epoch(h01_ver_buckets[p], d00_epochs[t][p])
        h01_ver_summary = {p: _finalize_bucket(b) for p, b in h01_ver_buckets.items()}
        ver_h01_util = Fraction(h01_ver_summary["H01"]["realized_utility"])
        hindsight_verified = dict(
            epochs=len(verified_intersect),
            summary=h01_ver_summary,
            regret={
                p: dict(
                    policy_served=h01_ver_summary[p]["served"],
                    hindsight_served=h01_ver_summary["H01"]["served"],
                    served_gap=h01_ver_summary["H01"]["served"] - h01_ver_summary[p]["served"],
                    regret=str(ver_h01_util - Fraction(h01_ver_summary[p]["realized_utility"])),
                )
                for p in ("P01", "P02", "P03", "P05", "P06", "P07", "P08")
            },
            non_reference_checked_h01_epochs=len(h01_epochs) - len(verified_intersect),
        )

    borough = {}
    for group in ("D00", "H01"):
        for key, overall in aggregate.get(group, {}).items():
            if key.startswith("primary:"):
                if key not in geography[group]:
                    raise ValueError(f"Missing zone-level evidence for {group} {key}.")
                borough[key] = _borough_totals(geography[group][key], borough_by_zone, overall)

    dispositions = Counter()
    dispositions_by_group: dict = {}
    verified_cases = Counter()
    for record in partitions:
        grp = record["group"]
        for row in record["reference"]:
            disp = row["checks"][-1].get("disposition", "historical_qualified")
            dispositions[disp] += 1
            dispositions_by_group.setdefault(grp, Counter())[disp] += 1
            for check in row["checks"]:
                if check.get("stage") == "secondary":
                    verified_cases[check.get("classification", "historical")] += 1

    return dict(
        schema="flowcast-phase08-reproducible-metric-consolidation-v1",
        reconstructed_partitions=len(partitions),
        partitions_by_group=dict(groups),
        completed_groups=completed_groups,
        independent_objectives_total=sum(p["independent_objectives"] for p in partitions),
        d00_primary=d00,
        d00_comparisons=paired_comparisons(d00),
        sensitivity_totals=sensitivities,
        sensitivity_comparisons=sensitivity_comparisons,
        quantile_503_support=quantile_support,
        quantile_503_comparisons=quantile_comparisons,
        hindsight_full_support=hindsight_full,
        hindsight_verified_115_support=hindsight_verified,
        borough_service=borough,
        reference_disposition_census=dict(dispositions),
        reference_dispositions_by_group={
            k: dict(v) for k, v in sorted(dispositions_by_group.items())
        },
        reference_secondary_classifications=dict(verified_cases),
        native_calls=0,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Consolidate reconstructed Phase 07 partition JSON metrics."
    )
    parser.add_argument(
        "--metric-dirs",
        nargs="+",
        type=Path,
        default=[
            ROOT / "data/processed/phase07c-final-execution-v1/independent-metrics",
            ROOT / "data/processed/phase07c-completion-v1/independent-metrics",
        ],
        help="Directories containing reconstructed per-partition JSON files.",
    )
    parser.add_argument(
        "--publication-root",
        type=Path,
        default=ROOT / "data/processed/phase07-final-v4",
        help="Published decision experiment directory.",
    )
    parser.add_argument(
        "--reference",
        type=Path,
        default=REFERENCE,
        help="Official TLC taxi_zone_lookup.csv (defaults to data/raw/taxi_zone_lookup.csv).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data/tmp/phase08-consolidated-metrics.json",
        help="Destination path for consolidated summary JSON (must be fresh).",
    )
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit(f"Use a fresh output destination: {args.output}")
    result = consolidate_metrics(
        metric_dirs=args.metric_dirs,
        publication_root=args.publication_root,
        reference=args.reference,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_json(args.output, result)
    print(
        json.dumps(
            dict(
                output=str(args.output),
                partitions=result["reconstructed_partitions"],
                completed_groups=result["completed_groups"],
                independent_objectives=result["independent_objectives_total"],
                dispositions=result["reference_disposition_census"],
                quantile_503_comparisons=result["quantile_503_comparisons"],
            ),
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
