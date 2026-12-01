import time

import duckdb

from flowcast.config import PROCESSED_DATA_DIR, RAW_DATA_DIR

DATA_PATH = RAW_DATA_DIR / "yellow_tripdata_2025-01.parquet"
REPORT_DIR = PROCESSED_DATA_DIR / "profiling"

QUERIES = {
    "dataset_summary": """
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT PULocationID) AS pickup_zones,
            COUNT(DISTINCT DOLocationID) AS dropoff_zones
        FROM trips
    """,
    "data_quality": """
        SELECT
            COUNT(*) FILTER (
                WHERE tpep_dropoff_datetime < tpep_pickup_datetime
            ) AS negative_duration,
            COUNT(*) FILTER (
                WHERE tpep_dropoff_datetime = tpep_pickup_datetime
            ) AS zero_duration,
            COUNT(*) FILTER (
                WHERE trip_distance < 0
            ) AS negative_distance,
            COUNT(*) FILTER (
                WHERE trip_distance = 0
            ) AS zero_distance,
            COUNT(*) FILTER (
                WHERE passenger_count = 0
            ) AS zero_passengers,
            COUNT(*) FILTER (
                WHERE passenger_count < 0
            ) AS negative_passengers,
            COUNT(*) FILTER (
                WHERE fare_amount < 0
            ) AS negative_fares,
            COUNT(*) FILTER (
                WHERE total_amount < 0
            ) AS negative_total_amount
        FROM trips
    """,
    "duplicates": """
        SELECT
            COUNT(*) AS total_records,
            (SELECT COUNT(*) FROM (
                SELECT DISTINCT * FROM trips
            )) AS distinct_records
        FROM trips
    """,
    "descriptive_statistics": """
        SUMMARIZE trips
    """,
    "pickup_zones": """
        SELECT
            PULocationID,
            COUNT(*) AS trip_count
        FROM trips
        GROUP BY PULocationID
        ORDER BY trip_count DESC
    """,
    "dropoff_zones": """
        SELECT
            DOLocationID,
            COUNT(*) AS trip_count
        FROM trips
        GROUP BY DOLocationID
        ORDER BY trip_count DESC
    """,
    "daily_pickups": """
        SELECT
            CAST(tpep_pickup_datetime AS DATE) AS pickup_date,
            COUNT(*) AS trip_count
        FROM trips
        GROUP BY pickup_date
        ORDER BY pickup_date
    """,
    "hourly_pickups": """
        SELECT
            DATE_TRUNC('hour', tpep_pickup_datetime) AS pickup_hour,
            COUNT(*) AS trip_count
        FROM trips
        GROUP BY pickup_hour
        ORDER BY pickup_hour
    """,
    "trip_duration_percentiles": """
        SELECT
            QUANTILE_CONT(
                EPOCH(tpep_dropoff_datetime - tpep_pickup_datetime)
                / 60.0,
                [0, 0.01, 0.25, 0.5, 0.75, 0.95, 0.99, 1]
            ) AS duration_minutes
        FROM trips
    """,
    "trip_distance_percentiles": """
        SELECT
            QUANTILE_CONT(
                trip_distance,
                [0, 0.01, 0.25, 0.5, 0.75, 0.95, 0.99, 1]
            ) AS distance_miles
        FROM trips
    """,
}


def main():
    if not DATA_PATH.is_file():
        raise FileNotFoundError(DATA_PATH)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    total_start = time.perf_counter()

    with duckdb.connect(":memory:") as con:
        con.read_parquet(str(DATA_PATH)).create_view("trips")

        for name, query in QUERIES.items():
            print(f"Running: {name}", flush=True)

            start = time.perf_counter()

            result = con.sql(query).df()
            result.to_csv(REPORT_DIR / f"{name}.csv", index=False)

            elapsed = time.perf_counter() - start

            print(f"Completed in {elapsed:.3f}s", flush=True)

    total_elapsed = time.perf_counter() - total_start

    print("\nProfiling completed.")
    print(f"Total execution time: {total_elapsed:.3f}s")
    print(f"Reports saved to: {REPORT_DIR}")


if __name__ == "__main__":
    main()
