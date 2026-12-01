import duckdb

from flowcast.preprocessing.aggregation import aggregate


def test_observed_counts_and_shared_coverage():
    with duckdb.connect() as con:
        con.execute("""CREATE TABLE reconciled AS SELECT * FROM (VALUES
            (TIMESTAMP '2024-01-01 01:01', 1, false),
            (TIMESTAMP '2024-01-01 01:02', 1, true),
            (TIMESTAMP '2024-01-01 01:03', 2, false)
        ) t(tpep_pickup_datetime, PULocationID, r3_excluded)""")
        assert aggregate(con) == {"baseline": 3, "r3": 2, "r3_excluded": 1}
        assert con.execute(
            "SELECT baseline, r3 FROM hourly_counts ORDER BY zone_id"
        ).fetchall() == [(2, 1), (1, 1)]
        assert con.execute("SELECT citywide_pickups FROM hourly_coverage").fetchone() == (3,)
