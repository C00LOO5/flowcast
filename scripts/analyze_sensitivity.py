import time
from pathlib import Path

import duckdb

from flowcast.config import PROCESSED_DATA_DIR, RAW_DATA_DIR

YEAR = 2025

REPORT_DIR = PROCESSED_DATA_DIR / "sensitivity_analysis" / str(YEAR)

POLICIES = {
    "P0_baseline": "TRUE",
    "P1_complete_metadata": "passenger_count IS NOT NULL",
    "P2_valid_duration": """
        tpep_dropoff_datetime > tpep_pickup_datetime
    """,
    "P3_valid_distance": "trip_distance > 0",
    "P4_valid_financials": """
        fare_amount >= 0 AND total_amount >= 0
    """,
    "P5_strict_cleaning": """
        passenger_count IS NOT NULL
        AND tpep_dropoff_datetime > tpep_pickup_datetime
        AND trip_distance > 0
        AND fare_amount >= 0
        AND total_amount >= 0
    """,
}


def save_report(
    con: duckdb.DuckDBPyConnection,
    query: str,
    destination: Path,
) -> None:
    start = time.perf_counter()

    result = con.sql(query).df()
    result.to_csv(destination, index=False)

    print(
        f"{destination.name}: {len(result):,} rows | {time.perf_counter() - start:.3f}s",
        flush=True,
    )


def main() -> None:
    start = time.perf_counter()

    paths = [RAW_DATA_DIR / f"yellow_tripdata_{YEAR}-{month:02d}.parquet" for month in range(1, 13)]

    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    policy_columns = ",\n".join(
        f"COUNT(*) FILTER (WHERE {condition}) AS {name}" for name, condition in POLICIES.items()
    )

    with duckdb.connect(":memory:") as con:
        con.read_parquet(
            [str(path) for path in paths],
            filename=True,
        ).create_view("raw_trips")

        con.sql("""
            CREATE VIEW trips AS
            SELECT
                *,
                REGEXP_EXTRACT(
                    filename,
                    'yellow_tripdata_([0-9]{4}-[0-9]{2})',
                    1
                ) AS source_period
            FROM raw_trips
            WHERE PULocationID IS NOT NULL
              AND tpep_pickup_datetime IS NOT NULL
              AND STRFTIME(
                    tpep_pickup_datetime, '%Y-%m'
                  ) = REGEXP_EXTRACT(
                    filename,
                    'yellow_tripdata_([0-9]{4}-[0-9]{2})',
                    1
                  )
        """)

        save_report(
            con,
            f"""
            SELECT {policy_columns}
            FROM trips
            """,
            REPORT_DIR / "annual_sensitivity.csv",
        )

        save_report(
            con,
            f"""
            SELECT
                source_period,
                {policy_columns}
            FROM trips
            GROUP BY source_period
            ORDER BY source_period
            """,
            REPORT_DIR / "monthly_sensitivity.csv",
        )

        save_report(
            con,
            f"""
            SELECT
                PULocationID AS zone_id,
                {policy_columns}
            FROM trips
            GROUP BY zone_id
            ORDER BY P0_baseline DESC
            """,
            REPORT_DIR / "spatial_sensitivity.csv",
        )

        save_report(
            con,
            f"""
            SELECT
                EXTRACT(HOUR FROM tpep_pickup_datetime)
                    AS pickup_hour,
                {policy_columns}
            FROM trips
            GROUP BY pickup_hour
            ORDER BY pickup_hour
            """,
            REPORT_DIR / "hourly_sensitivity.csv",
        )

        save_report(
            con,
            f"""
            SELECT
                VendorID,
                payment_type,
                {policy_columns}
            FROM trips
            GROUP BY ALL
            ORDER BY P0_baseline DESC
            """,
            REPORT_DIR / "vendor_sensitivity.csv",
        )

        save_report(
            con,
            """
            SELECT
                source_period,
                VendorID,
                payment_type,
                COUNT(*) AS total_records,
                COUNT(*) FILTER (
                    WHERE fare_amount < 0
                ) AS negative_fares,
                COUNT(*) FILTER (
                    WHERE total_amount < 0
                ) AS negative_totals,
                COUNT(*) FILTER (
                    WHERE tpep_dropoff_datetime
                        = tpep_pickup_datetime
                ) AS zero_duration,
                COUNT(*) FILTER (
                    WHERE trip_distance = 0
                ) AS zero_distance
            FROM trips
            GROUP BY ALL
            ORDER BY source_period, VendorID, payment_type
            """,
            REPORT_DIR / "anomaly_breakdown.csv",
        )

        print("Checking cross-file duplicate records...")

        save_report(
            con,
            """
            SELECT
                COUNT(*) AS duplicate_groups,
                COALESCE(SUM(record_count - 1), 0)
                    AS excess_records
            FROM (
                SELECT COUNT(*) AS record_count
                FROM raw_trips
                GROUP BY ALL
                -- Filename is excluded below instead.
            )
            WHERE record_count > 1
            """.replace(
                "SELECT COUNT(*) AS record_count",
                """
                SELECT
                    * EXCLUDE (filename),
                    COUNT(*) AS record_count
                """,
            ),
            REPORT_DIR / "annual_duplicates.csv",
        )

    print(f"\nTotal execution time: {time.perf_counter() - start:.3f}s")
    print(f"Reports: {REPORT_DIR}")


if __name__ == "__main__":
    main()
