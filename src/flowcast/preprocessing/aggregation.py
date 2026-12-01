"""Observed local counts and a shared unreconciled citywide coverage proxy."""

import duckdb


def aggregate(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    con.execute("""
        CREATE OR REPLACE TEMP TABLE hourly_counts AS
        SELECT date_trunc('hour', tpep_pickup_datetime) AS timestamp_local,
            PULocationID AS zone_id, count(*)::BIGINT AS baseline,
            count(*) FILTER (WHERE NOT r3_excluded)::BIGINT AS r3
        FROM reconciled GROUP BY 1, 2
    """)
    con.execute("""
        CREATE OR REPLACE TEMP TABLE hourly_coverage AS
        SELECT timestamp_local, sum(baseline)::BIGINT AS citywide_pickups
        FROM hourly_counts GROUP BY 1
    """)
    baseline, r3 = con.execute(
        "SELECT coalesce(sum(baseline), 0), coalesce(sum(r3), 0) FROM hourly_counts"
    ).fetchone()
    expected, excluded = con.execute(
        "SELECT count(*), count(*) FILTER (WHERE r3_excluded) FROM reconciled"
    ).fetchone()
    if baseline != expected or r3 + excluded != baseline:
        raise ValueError("Aggregation count conservation failed.")
    return {"baseline": int(baseline), "r3": int(r3), "r3_excluded": excluded}
