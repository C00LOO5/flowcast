"""Overlapping record quality indicators. These do not exclude pickups."""

import duckdb

from flowcast.preprocessing.inputs import FINANCIAL_FIELDS


def quality_indicators(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """Create quality_flags over raw rows and report affected row counts."""
    columns = [row[0] for row in con.execute("DESCRIBE raw_trips").fetchall()]
    original = ", ".join(f'"{name}"' for name in columns if name != "file_row_number")
    missing = " OR ".join(
        f'"{name}" IS NULL'
        for name in (
            "passenger_count",
            "VendorID",
            "payment_type",
            "RatecodeID",
            "store_and_fwd_flag",
            "tpep_dropoff_datetime",
            "trip_distance",
            *FINANCIAL_FIELDS,
        )
        if name in columns
    )
    negative = " OR ".join(f'"{name}" < 0' for name in FINANCIAL_FIELDS)
    flags = {
        "missing_dropoff": "DOLocationID IS NULL" if "DOLocationID" in columns else "true",
        "special_dropoff": "DOLocationID IN (264,265)" if "DOLocationID" in columns else "false",
        "unknown_dropoff": "DOLocationID NOT BETWEEN 1 AND 265"
        if "DOLocationID" in columns
        else "false",
        "missing_metadata": missing,
        "negative_duration": "tpep_dropoff_datetime < tpep_pickup_datetime",
        "zero_duration": "tpep_dropoff_datetime = tpep_pickup_datetime",
        "negative_distance": "trip_distance < 0",
        "zero_distance": "trip_distance = 0",
        "negative_financial": negative,
        "exact_duplicate": f"count(*) OVER (PARTITION BY {original}) > 1",
        "reversal_signal": "fare_amount < 0",
    }
    expressions = ", ".join(f"coalesce(({expr}), false) AS {name}" for name, expr in flags.items())
    con.execute(
        f"CREATE OR REPLACE TEMP VIEW quality_flags AS SELECT *, {expressions} FROM raw_trips"
    )
    counts = con.execute(
        "SELECT "
        + ", ".join(f"count(*) FILTER (WHERE {name})" for name in flags)
        + " FROM quality_flags"
    ).fetchone()
    return dict(zip(flags, counts, strict=True))
