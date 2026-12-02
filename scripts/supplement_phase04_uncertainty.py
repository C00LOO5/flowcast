"""Publish reporting-only macro pinball supplementation without changing frozen evidence."""

import argparse
import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def calculate(source):
    frame = pd.read_parquet(source)
    zones = frame[frame.aggregation.eq("per_zone") & frame.sample_count.gt(0)].copy()
    zones["zone_id"] = zones["group"].astype(int)
    zones = zones.sort_values("zone_id")
    if zones.zone_id.duplicated().any() or set(zones.zone_id) != set(range(1, 264)):
        raise ValueError("Expected exactly 263 mapped zones with scoring support")
    macro = frame[frame.aggregation.eq("macro")]
    if len(macro) != 1:
        raise ValueError("Expected one existing macro summary")
    results = {}
    for kind in ("raw", "final"):
        for quantile in (10, 50, 90):
            name = f"{kind}_pinball_q{quantile}"
            if not macro[name].isna().all():
                raise ValueError(f"Original macro field is already populated: {name}")
            values = zones[name].dropna()
            if not all(math.isfinite(value) for value in values):
                raise ValueError(f"Nonfinite defined per-zone loss: {name}")
            if values.empty:
                raise ValueError(f"No defined per-zone losses: {name}")
            primary = float(values.mean())
            # Separate numerical reduction: Python compensated summation, no pandas mean.
            check = math.fsum(float(value) for value in values) / len(values)
            if not math.isclose(primary, check, rel_tol=1e-14, abs_tol=1e-14):
                raise ValueError(f"Independent numerical methods disagree: {name}")
            results[name] = {
                "value": primary,
                "fsum_check": check,
                "absolute_difference": abs(primary - check),
                "included_zone_count": len(values),
                "undefined_zone_count": len(zones) - len(values),
                "included_zone_ids": zones.loc[values.index, "zone_id"].tolist(),
            }
    return results, int(zones.sample_count.sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    before = digest(args.source)
    results, samples = calculate(args.source)
    summary = {
        "schema_version": "phase04-uncertainty-macro-supplement-v1",
        "status": "supplementary reporting; original publication unchanged",
        "created_at": datetime.now(UTC).isoformat(),
        "source": args.source.as_posix(),
        "source_sha256": before,
        "source_manifest_sha256": digest(args.source.parent / "manifest.json"),
        "aggregation": "Unweighted arithmetic mean of defined per-zone quantile pinball losses",
        "undefined_handling": "Exclude null per-zone losses per field; never replace with zero",
        "zone_population": "Mapped zones 1 through 263 with sample_count > 0",
        "scoring_rows": samples,
        "units": "recorded pickups per zone-hour",
        "final_semantics": "Nonnegative clipping followed by ascending quantile rearrangement",
        "calculation": "pandas Series.mean independently checked with math.fsum / count",
        "calculator_sha256": digest(__file__),
        "dependencies": {"pandas": pd.__version__},
        "attribution": "Implementation-session supplementary calculation, not reviewer calculation",
        "metrics": results,
    }
    if digest(args.source) != before:
        raise ValueError("Source changed during calculation")
    args.destination.mkdir(parents=True, exist_ok=False)
    path = args.destination / "summary.json"
    path.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    manifest = {
        "schema_version": "phase04-reporting-supplement-manifest-v1",
        "complete": True,
        "created_at": summary["created_at"],
        "artifact_hashes": {"summary.json": digest(path)},
        "source_sha256": before,
        "calculator_sha256": summary["calculator_sha256"],
    }
    (args.destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({name: row["value"] for name, row in results.items()}, indent=2))


if __name__ == "__main__":
    main()
