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


def compare(con, expected, path, *, ordered_utc=False):
    """Compare complete multisets, including nulls, missing keys and duplicates."""
    expected_schema = [(r[0], r[1]) for r in con.execute("DESCRIBE " + expected).fetchall()]
    stored_schema = [
        (r[0], r[1])
        for r in con.execute("DESCRIBE SELECT * FROM read_parquet(?)", [str(path)]).fetchall()
    ]
    if expected_schema != stored_schema:
        raise ValueError(f"Schema mismatch: {path}")
    if (
        ordered_utc
        and con.execute(
            """
        SELECT count(*) FROM (
            SELECT timestamp_utc, zone_id,
                lag(timestamp_utc) OVER (ORDER BY file_row_number) AS prior_time,
                lag(zone_id) OVER (ORDER BY file_row_number) AS prior_zone
            FROM read_parquet(?, file_row_number=true)
        ) WHERE timestamp_utc < prior_time
            OR (timestamp_utc = prior_time AND zone_id < prior_zone)
    """,
            [str(path)],
        ).fetchone()[0]
    ):
        raise ValueError(f"UTC ordering mismatch: {path}")
    for left, right in (
        (expected, "SELECT * FROM read_parquet(?)"),
        ("SELECT * FROM read_parquet(?)", expected),
    ):
        if con.execute(
            f"SELECT count(*) FROM (({left}) EXCEPT ALL ({right}))", [str(path)]
        ).fetchone()[0]:
            raise ValueError(f"Source-derived data mismatch: {path}")


def verify(
    directory: Path,
    *,
    expected_year=None,
    expected_months=None,
    expected_policies=None,
    expected_reference=None,
) -> dict:
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if (
        manifest["schema_version"] != 1
        or manifest["coverage_policy"] != "adr-010-citywide-positive"
        or manifest["settings"]["timezone"] != "America/New_York"
    ):
        raise ValueError("Unsupported manifest semantics")
    periods = [month["period"] for month in manifest["months"]]
    if not periods or periods != sorted(set(periods)):
        raise ValueError("Invalid source period inventory")
    if expected_year is not None:
        scope = [
            f"{expected_year:04}-{month:02}" for month in sorted(expected_months or range(1, 13))
        ]
        if periods != scope:
            raise ValueError("Expected publication scope mismatch")
    elif expected_months is not None:
        raise ValueError("Expected months require an expected year")
    policies = manifest["output_policies"]
    if (
        not policies
        or len(set(policies)) != len(policies)
        or not set(policies) <= {"baseline", "r3"}
    ):
        raise ValueError("Invalid output policies")
    if expected_policies is not None and set(policies) != set(expected_policies):
        raise ValueError("Expected publication policies mismatch")
    inventory = {
        str(p.relative_to(directory)).replace("\\", "/")
        for p in directory.rglob("*")
        if p.is_file() and p != directory / "manifest.json"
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
    if contract != (expected_reference or ZoneReference()):
        raise ValueError("Expected reference contract mismatch")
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
            if source.path != path.resolve():
                raise ValueError("Source path does not match declared period")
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
            volume = con.execute("""
                SELECT min(citywide_pickups), median(citywide_pickups),
                       max(citywide_pickups) FROM hourly_coverage
            """).fetchone()
            diagnostics = con.execute("""
                SELECT timestamp_local::VARCHAR,citywide_pickups FROM hourly_coverage
                WHERE citywide_pickups < (SELECT median(citywide_pickups)/10 FROM hourly_coverage)
                   OR citywide_pickups > (SELECT median(citywide_pickups)*5 FROM hourly_coverage)
                ORDER BY 1
            """).fetchall()
            if (
                list(volume) != month["citywide_min_median_max"]
                or [list(row) for row in diagnostics] != month["volume_diagnostics"]
            ):
                raise ValueError("Citywide summary mismatch")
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
            con.execute(
                "CREATE OR REPLACE TEMP TABLE stored_coverage AS SELECT * FROM read_csv(?)",
                [str(audits / "citywide_coverage.csv")],
            )
            if [(r[0], r[1]) for r in con.execute("DESCRIBE stored_coverage").fetchall()] != [
                ("timestamp_local", "TIMESTAMP"),
                ("citywide_pickups", "BIGINT"),
            ]:
                raise ValueError("Coverage CSV schema mismatch")
            expected_coverage = """SELECT c.timestamp_local,
                coalesce(h.citywide_pickups,0) AS citywide_pickups
                FROM (SELECT DISTINCT timestamp_local FROM calendar) c
                LEFT JOIN hourly_coverage h USING(timestamp_local)"""
            for left, right in (
                (expected_coverage, "SELECT * FROM stored_coverage"),
                ("SELECT * FROM stored_coverage", expected_coverage),
            ):
                if con.execute(f"SELECT count(*) FROM (({left}) EXCEPT ALL ({right}))").fetchone()[
                    0
                ]:
                    raise ValueError("Citywide coverage audit mismatch")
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
            else:
                compare(
                    con, "SELECT * FROM eligible WHERE false", audits / "reconciliation.parquet"
                )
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
                    compare(con, expected, output, ordered_utc=representation == "utc")
            for name in ("input", "excluded"):
                totals[name] += eligibility[name]
            for policy in policies:
                totals[policy] += counts[policy]
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--expected-year", type=int)
    parser.add_argument("--expected-months", type=int, nargs="+", choices=range(1, 13))
    parser.add_argument("--expected-policies", nargs="+", choices=("baseline", "r3"))
    args = parser.parse_args()
    print(
        json.dumps(
            verify(
                args.directory,
                expected_year=args.expected_year,
                expected_months=args.expected_months,
                expected_policies=args.expected_policies,
            ),
            indent=2,
        )
    )
