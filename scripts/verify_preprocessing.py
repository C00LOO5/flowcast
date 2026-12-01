"""Verify a published run using raw hashes, output invariants, and persisted audits."""

import argparse
import json
import time
from pathlib import Path

import pyarrow.parquet as pq

from flowcast.preprocessing.database import preprocessing_connection
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.preprocessing.storage import file_digest


def verify(directory: Path) -> dict:
    started = time.perf_counter()
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    reference = manifest["reference"]
    assert file_digest(Path(reference["path"])) == reference["sha256"]
    totals = {
        "input": 0,
        "excluded": 0,
        "baseline": 0,
        "r3": 0,
        "ambiguous_baseline": 0,
        "ambiguous_r3": 0,
        "local_rows": 0,
        "utc_rows": 0,
        "ambiguous_targets": 0,
        "uncovered_targets": 0,
        "observed_zone_hours": 0,
    }
    with preprocessing_connection(PreprocessingSettings()) as con:
        for month in manifest["months"]:
            assert file_digest(Path(month["source"])) == month["sha256"]
            period = month["period"]
            counts = month["counts"]
            assert (
                counts["baseline"] + month["eligibility"]["excluded"]
                == (month["eligibility"]["input"])
            )
            assert counts["r3"] + counts["r3_excluded"] == counts["baseline"]
            assert counts["r3_excluded"] == month["reconciliation"]["accepted_pairs"]
            for name in ("input", "excluded"):
                totals[name] += month["eligibility"][name]
            for name in ("baseline", "r3"):
                totals[name] += counts[name]
            for name in ("local_rows", "utc_rows", "ambiguous_targets", "uncovered_targets"):
                totals[name] += month["calendar"][name]
            for policy in ("baseline", "r3"):
                for representation in ("local", "utc"):
                    path = directory / policy / period / f"{representation}.parquet"
                    schema = pq.read_schema(path)
                    assert str(schema.field("pickup_count").type) == "int64"
                    assert str(schema.field("timestamp_local").type) == "timestamp[us]"
                    con.complete()
                    con.read_parquet(str(path)).create_view("output", replace=True)
                    key = "timestamp_utc" if representation == "utc" else "timestamp_local"
                    result = con.execute(f"""
                        SELECT count(*), count(DISTINCT (zone_id, {key})),
                            count(*) FILTER (WHERE target_available != (pickup_count IS NOT NULL)
                                OR pickup_count < 0 OR zone_id IN (264,265)),
                            coalesce(sum(pickup_count), 0)
                        FROM output
                    """).fetchone()
                    assert result[0] == result[1] == month["calendar"][f"{representation}_rows"]
                    assert result[2] == 0
                    if representation == "local":
                        assert result[3] == counts[policy]
                        ambiguous = con.execute("""
                            SELECT coalesce(sum(pickup_count),0) FROM output WHERE dst_ambiguous
                        """).fetchone()[0]
                        totals[f"ambiguous_{policy}"] += int(ambiguous)
                        if policy == "baseline":
                            totals["observed_zone_hours"] += con.execute("""
                                SELECT count(*) FROM output WHERE pickup_count > 0
                            """).fetchone()[0]
                    else:
                        assert con.execute("""
                            SELECT count(*) FROM output WHERE dst_ambiguous
                                AND (target_available OR pickup_count IS NOT NULL)
                        """).fetchone() == (0,)
            baseline_path = str(directory / "baseline" / period / "utc.parquet")
            r3_path = str(directory / "r3" / period / "utc.parquet")
            assert con.execute(
                """
                SELECT count(*) FROM read_parquet(?) b JOIN read_parquet(?) r
                USING (timestamp_utc, zone_id)
                WHERE b.target_available != r.target_available
                  OR b.source_coverage_available != r.source_coverage_available
                  OR b.pickup_count < r.pickup_count
            """,
                [baseline_path, r3_path],
            ).fetchone() == (0,)
            quality = str(directory / "audit" / period / "record_quality.parquet")
            assert (
                con.execute(
                    """
                SELECT count(*), count(DISTINCT file_row_number) FROM read_parquet(?)
            """,
                    [quality],
                ).fetchone()
                == (month["eligibility"]["input"],) * 2
            )
            for name, count in month["quality"].items():
                assert con.execute(
                    f"SELECT count(*) FROM read_parquet(?) WHERE {name}", [quality]
                ).fetchone() == (count,)
    totals["seconds"] = time.perf_counter() - started
    totals["output_bytes"] = sum(
        path.stat().st_size for path in directory.rglob("*") if path.is_file()
    )
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(verify(parser.parse_args().directory), indent=2))
