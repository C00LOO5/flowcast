"""Independent raw pickup aggregation and UTC/DST controls for the new Q1 scope."""

import json
from pathlib import Path
from time import perf_counter

import pandas as pd
import pyarrow.parquet as pq

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.ml_data import InputScope, load_ml_panel
from flowcast.preprocessing.database import preprocessing_connection
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.preprocessing.storage import file_digest


def main():
    root = Path("data/processed/phase04-baseline-2026-q1-v1")
    manifest = json.loads((root / "manifest.json").read_text())
    checks, started = [], perf_counter()
    settings = PreprocessingSettings(temp_dir=Path("data/tmp/phase04-stage-c-independent"))
    with preprocessing_connection(settings) as con:
        for month in manifest["months"]:
            period = month["period"]
            source = Path(month["source"])
            if file_digest(source) != month["sha256"]:
                raise ValueError("Source identity mismatch")
            first = pd.Timestamp(period + "-01")
            last = first + pd.offsets.MonthBegin()
            con.execute(
                """CREATE OR REPLACE TEMP TABLE independent AS
                SELECT date_trunc('hour',tpep_pickup_datetime) AS timestamp_local,
                       PULocationID AS zone_id, count(*)::BIGINT AS n
                FROM read_parquet(?) WHERE tpep_pickup_datetime >= ?
                    AND tpep_pickup_datetime < ? AND PULocationID BETWEEN 1 AND 263
                GROUP BY 1,2""",
                [str(source), first, last],
            )
            local = root / "baseline" / period / "local.parquet"
            mismatches = con.execute(
                """WITH coverage AS (
                SELECT timestamp_local,sum(n) AS city FROM independent GROUP BY 1)
                SELECT count(*) FROM read_parquet(?) p
                FULL JOIN independent i USING(timestamp_local,zone_id)
                LEFT JOIN coverage c USING(timestamp_local)
                WHERE p.zone_id IS NULL
                    OR p.source_coverage_available IS DISTINCT FROM coalesce(c.city>0,false)
                    OR p.pickup_count IS DISTINCT FROM
                        CASE WHEN c.city>0 THEN coalesce(i.n,0) END""",
                [str(local)],
            ).fetchone()[0]
            raw_total = con.execute("SELECT sum(n) FROM independent").fetchone()[0]
            stored_total = con.execute(
                "SELECT sum(pickup_count) FROM read_parquet(?)", [str(local)]
            ).fetchone()[0]
            if mismatches or raw_total != stored_total:
                raise ValueError("Independent eligibility/hourly aggregation mismatch")
            frame = pq.read_table(root / "baseline" / period / "utc.parquet").to_pandas()
            times = pd.DatetimeIndex(frame.timestamp_utc.unique())
            expected = pd.date_range(
                first, last, freq="h", inclusive="left", tz="America/New_York"
            ).tz_convert("UTC")
            if not times.equals(expected) or len(frame) != len(expected) * 263:
                raise ValueError("UTC grid/spring DST identity mismatch")
            if period == "2026-03":
                spring = frame[
                    frame.timestamp_utc.between(
                        pd.Timestamp("2026-03-08T06:00Z"), pd.Timestamp("2026-03-08T07:00Z")
                    )
                ]
                if sorted(spring.timestamp_local.dt.hour.unique()) != [1, 3]:
                    raise ValueError(
                        "March transition must skip local02:00 and preserve elapsed UTC"
                    )
            checks.append(
                {
                    "period": period,
                    "independent_pickups": raw_total,
                    "stored_pickups": stored_total,
                    "hour_zone_mismatches": mismatches,
                    "utc_positions": len(times),
                    "zone_hour_rows": len(frame),
                    "available": int(frame.target_available.sum()),
                    "ambiguous": int(frame.dst_ambiguous.sum()),
                    "source_sha256": file_digest(source),
                }
            )
    panel = load_ml_panel([InputScope(root, ("2026-01", "2026-02", "2026-03"))])
    record = {
        "version": "phase04-independent-preprocessing-v1",
        "completed_at_utc": now(),
        "seconds": perf_counter() - started,
        "checks": checks,
        "panel_rows": int(panel.values.size),
        "publication_sha256": file_digest(root / "manifest.json"),
        "artifact_hashes_verified": len(manifest["artifact_hashes"]),
    }
    if any(
        file_digest(root / name) != digest for name, digest in manifest["artifact_hashes"].items()
    ):
        raise ValueError("Publication artifact corruption")
    write_json(Path("data/tmp/phase04-stage-c/independent-preprocessing.json"), record)
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
