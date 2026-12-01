"""Calendar-derived DST handling and coverage-aware analytical grids."""

import duckdb
import pandas as pd
import pyarrow as pa

from flowcast.preprocessing.inputs import MonthlyInput


def build_grids(
    con: duckdb.DuckDBPyConnection, source: MonthlyInput, timezone: str
) -> dict[str, int]:
    """Keep ambiguous local observations and mask both corresponding UTC targets."""
    utc = pd.date_range(source.start, source.end, freq="h", inclusive="left", tz=timezone)
    local = utc.tz_localize(None)
    calendar = pa.table(
        {
            "timestamp_utc": pa.array(utc.tz_convert("UTC"), type=pa.timestamp("us", tz="UTC")),
            "timestamp_local": pa.array(local, type=pa.timestamp("us")),
            "dst_ambiguous": local.duplicated(keep=False),
        }
    )
    con.complete()
    con.register("calendar_arrow", calendar)
    con.execute("CREATE OR REPLACE TEMP TABLE calendar AS SELECT * FROM calendar_arrow")
    con.unregister("calendar_arrow")
    impossible = con.execute("""
        SELECT coalesce(sum(baseline), 0) FROM hourly_counts
        WHERE timestamp_local NOT IN (SELECT timestamp_local FROM calendar)
    """).fetchone()[0]
    if impossible:
        raise ValueError(
            f"{impossible} eligible pickups in nonexistent local hours. Owner disposition required."
        )
    con.execute("""
        CREATE OR REPLACE TEMP TABLE local_grid AS
        SELECT c.timestamp_local, z.zone_id, c.dst_ambiguous,
            coalesce(h.citywide_pickups > 0, false) AS source_coverage_available,
            CASE WHEN h.citywide_pickups > 0 THEN coalesce(n.baseline, 0) END::BIGINT
                AS baseline,
            CASE WHEN h.citywide_pickups > 0 THEN coalesce(n.r3, 0) END::BIGINT AS r3
        FROM (SELECT DISTINCT timestamp_local, dst_ambiguous FROM calendar) c
        CROSS JOIN zone_ids z
        LEFT JOIN hourly_counts n USING (timestamp_local, zone_id)
        LEFT JOIN hourly_coverage h USING (timestamp_local)
    """)
    con.execute("""
        CREATE OR REPLACE TEMP TABLE utc_grid AS
        SELECT c.timestamp_utc, l.timestamp_local, l.zone_id, l.dst_ambiguous,
            l.source_coverage_available,
            l.source_coverage_available AND NOT l.dst_ambiguous AS target_available,
            CASE WHEN NOT l.dst_ambiguous THEN l.baseline END::BIGINT AS baseline,
            CASE WHEN NOT l.dst_ambiguous THEN l.r3 END::BIGINT AS r3
        FROM calendar c JOIN local_grid l USING (timestamp_local, dst_ambiguous)
    """)
    for policy in ("baseline", "r3"):
        expected = con.execute(f"SELECT coalesce(sum({policy}),0) FROM hourly_counts").fetchone()[0]
        actual = con.execute(f"SELECT coalesce(sum({policy}),0) FROM local_grid").fetchone()[0]
        if expected != actual:
            raise ValueError(f"{policy}: published local grid conservation failed")
    counts = con.execute("""
        SELECT (SELECT count(*) FROM local_grid), count(*),
            count(*) FILTER (WHERE dst_ambiguous),
            count(*) FILTER (WHERE NOT source_coverage_available)
        FROM utc_grid
    """).fetchone()
    return dict(
        zip(
            ("local_rows", "utc_rows", "ambiguous_targets", "uncovered_targets"),
            counts,
            strict=True,
        )
    )
