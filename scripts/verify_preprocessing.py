"""Verify publication against source-derived grids, row audits and artifact hashes."""

import argparse
import json
from pathlib import Path

from flowcast.preprocessing.aggregation import aggregate
from flowcast.preprocessing.database import preprocessing_connection
from flowcast.preprocessing.eligibility import REASONS, classify_month
from flowcast.preprocessing.inputs import ZoneReference, discover_inputs, validate_reference
from flowcast.preprocessing.quality import quality_indicators
from flowcast.preprocessing.reconciliation import reconcile
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.preprocessing.storage import file_digest
from flowcast.preprocessing.temporal import build_grids


def compare(con, expected, path):
    """Compare complete multisets, including nulls, missing keys and duplicates."""
    for left, right in (
        (expected, "SELECT * FROM read_parquet(?)"),
        ("SELECT * FROM read_parquet(?)", expected),
    ):
        if con.execute(
            f"SELECT count(*) FROM (({left}) EXCEPT ALL ({right}))", [str(path)]
        ).fetchone()[0]:
            raise ValueError(f"Source-derived data mismatch: {path}")


def verify(directory: Path) -> dict:
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    policies = manifest["output_policies"]
    if (
        not policies
        or len(set(policies)) != len(policies)
        or not set(policies) <= {"baseline", "r3"}
    ):
        raise ValueError("Invalid output policies")
    inventory = {
        str(p.relative_to(directory)).replace("\\", "/")
        for p in directory.rglob("*")
        if p.is_file() and p.name != "manifest.json"
    }
    expected_inventory = {
        f"{policy}/{m['period']}/{kind}.parquet"
        for m in manifest["months"]
        for policy in policies
        for kind in ("local", "utc")
    } | {
        f"audit/{m['period']}/{name}"
        for m in manifest["months"]
        for name in (
            "record_quality.parquet",
            "excluded_records.parquet",
            "exclusion_combinations.parquet",
            "reconciliation.parquet",
            "citywide_coverage.csv",
        )
    }
    if inventory != expected_inventory or inventory != set(manifest["artifact_hashes"]):
        raise ValueError("Artifact inventory mismatch")
    for relative, digest in manifest["artifact_hashes"].items():
        if file_digest(directory / relative) != digest:
            raise ValueError(f"Artifact hash mismatch: {relative}")
    ref = manifest["reference"]
    if file_digest(Path(ref["path"])) != ref["sha256"]:
        raise ValueError("Reference hash mismatch")
    contract = ZoneReference(
        ref["snapshot"], frozenset(ref["expected_ids"]), frozenset(ref["special_ids"])
    )
    mapped = validate_reference(Path(ref["path"]), contract)
    totals = {"baseline": 0, "r3": 0, "input": 0, "excluded": 0}
    with preprocessing_connection(PreprocessingSettings()) as con:
        for month in manifest["months"]:
            path = Path(month["source"])
            if file_digest(path) != month["sha256"]:
                raise ValueError("Raw hash mismatch")
            year, number = map(int, month["period"].split("-"))
            source = discover_inputs(
                path.parent, year, [number], stage="r3" if "r3" in policies else "quality"
            )[0]
            eligibility = classify_month(con, source, mapped, sorted(contract.special_ids))
            quality = quality_indicators(con)
            if "r3" in policies:
                reconciliation = reconcile(con)
            else:
                con.execute(
                    "CREATE OR REPLACE TEMP VIEW reconciled AS "
                    "SELECT *, false AS r3_excluded FROM eligible"
                )
                reconciliation = {"executed": False, "accepted_pairs": 0}
            counts = aggregate(con)
            calendar = build_grids(con, source, "America/New_York")
            if "r3" not in policies:
                counts["r3"] = None
                counts["r3_excluded"] = None
            for name, actual in (
                ("eligibility", eligibility),
                ("quality", quality),
                ("reconciliation", reconciliation),
                ("counts", counts),
                ("calendar", calendar),
            ):
                if actual != month[name]:
                    raise ValueError(f"{month['period']}: inconsistent manifest {name}")
            audits = directory / "audit" / month["period"]
            compare(
                con,
                "SELECT file_row_number, " + ", ".join(quality) + " FROM quality_flags",
                audits / "record_quality.parquet",
            )
            compare(
                con,
                "SELECT file_row_number, "
                + ", ".join(REASONS)
                + " FROM classified WHERE "
                + " OR ".join(REASONS),
                audits / "excluded_records.parquet",
            )
            compare(
                con,
                "SELECT " + ", ".join(REASONS) + ", count(*) AS records "
                "FROM classified GROUP BY " + ", ".join(REASONS),
                audits / "exclusion_combinations.parquet",
            )
            if "r3" in policies:
                compare(con, "SELECT * FROM r3_groups", audits / "reconciliation.parquet")
            elif con.execute(
                "SELECT count(*) FROM read_parquet(?)", [str(audits / "reconciliation.parquet")]
            ).fetchone()[0]:
                raise ValueError("Unexpected baseline-only reconciliation records")
            for policy in policies:
                for representation in ("local", "utc"):
                    utc = "timestamp_utc," if representation == "utc" else ""
                    availability = (
                        "target_available"
                        if representation == "utc"
                        else "source_coverage_available"
                    )
                    expected = f"""SELECT {utc} timestamp_local, zone_id,
                        {policy} AS pickup_count, {availability} AS target_available,
                        dst_ambiguous, source_coverage_available,
                        '{policy}' AS reconciliation_policy FROM {representation}_grid"""
                    output = directory / policy / month["period"] / f"{representation}.parquet"
                    digest = month["files"][f"{policy}/{month['period']}/{representation}"]
                    if file_digest(output) != digest:
                        raise ValueError(f"Grid hash mismatch: {output}")
                    compare(con, expected, output)
            for name in ("input", "excluded"):
                totals[name] += eligibility[name]
            for policy in policies:
                totals[policy] += counts[policy]
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(verify(parser.parse_args().directory), indent=2))
