import duckdb
import pytest

from flowcast.preprocessing.inputs import FINANCIAL_FIELDS
from flowcast.preprocessing.reconciliation import reconcile


@pytest.mark.parametrize(
    "change,accepted",
    [
        ("", 1),
        ("UPDATE eligible SET tip_amount = 1 WHERE fare_amount < 0", 0),
        ("UPDATE eligible SET payment_type = NULL WHERE fare_amount < 0", 0),
        ("UPDATE eligible SET passenger_count = 2 WHERE fare_amount < 0", 0),
        ("UPDATE eligible SET extra = NULL WHERE fare_amount < 0", 0),
        ("UPDATE eligible SET extra = 0.01", 0),
        ("UPDATE eligible SET extra = CASE WHEN fare_amount > 0 THEN 0.01 ELSE 0 END", 0),
        ("UPDATE eligible SET extra = CASE WHEN fare_amount > 0 THEN 0.009 ELSE 0 END", 1),
        ("INSERT INTO eligible SELECT * FROM eligible LIMIT 1", 0),
    ],
)
def test_strict_r3(change, accepted):
    with duckdb.connect() as con:
        financial = ", ".join(f"sign::DOUBLE AS {name}" for name in FINANCIAL_FIELDS)
        con.execute(f"""CREATE TABLE eligible AS SELECT
            1 AS VendorID, TIMESTAMP '2024-01-01' AS tpep_pickup_datetime,
            TIMESTAMP '2024-01-01 00:01' AS tpep_dropoff_datetime,
            1 AS PULocationID, 265 AS DOLocationID, 1.0 AS trip_distance,
            1 AS passenger_count, 1 AS payment_type, {financial}
            FROM (VALUES (1), (-1)) t(sign)""")
        if change:
            con.execute(change)
        audit = reconcile(con)
        assert audit["accepted_pairs"] == accepted
        assert con.execute(
            "SELECT count(*) FILTER (WHERE r3_excluded) FROM reconciled"
        ).fetchone() == (accepted,)
