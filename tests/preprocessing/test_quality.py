import duckdb

from flowcast.preprocessing.inputs import FINANCIAL_FIELDS
from flowcast.preprocessing.quality import quality_indicators


def test_quality_flags_overlap_without_dropping_rows():
    with duckdb.connect() as con:
        financial = ", ".join(f"-1.0 AS {name}" for name in FINANCIAL_FIELDS)
        con.execute(f"""CREATE TABLE raw_trips AS
            SELECT TIMESTAMP '2024-01-02' AS tpep_pickup_datetime,
                   TIMESTAMP '2024-01-01' AS tpep_dropoff_datetime,
                   NULL::INTEGER AS passenger_count, 1 AS VendorID, 1 AS payment_type,
                   -1.0 AS trip_distance, {financial}
            FROM range(2)""")
        flags = quality_indicators(con)
        assert flags["negative_duration"] == flags["exact_duplicate"] == 2
        assert flags["negative_financial"] == flags["missing_metadata"] == 2
        assert flags["zero_duration"] == flags["zero_distance"] == 0
        assert con.execute("SELECT count(*) FROM quality_flags").fetchone() == (2,)
