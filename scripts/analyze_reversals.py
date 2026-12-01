import time

import duckdb
import pandas as pd

from flowcast.config import PROCESSED_DATA_DIR, RAW_DATA_DIR

YEAR = 2025

REPORT_DIR = PROCESSED_DATA_DIR / "reversal_analysis" / str(YEAR)

GROUP_QUERY = """
    SELECT
        VendorID,
        tpep_pickup_datetime,
        tpep_dropoff_datetime,
        PULocationID,
        DOLocationID,
        trip_distance,
        COUNT(*) AS record_count,
        COUNT(*) FILTER (
            WHERE fare_amount > 0
        ) AS positive_records,
        COUNT(*) FILTER (
            WHERE fare_amount < 0
        ) AS negative_records,
        SUM(fare_amount) AS net_fare,
        SUM(total_amount) AS net_total
    FROM trips
    WHERE VendorID IS NOT NULL
      AND tpep_pickup_datetime IS NOT NULL
      AND tpep_dropoff_datetime IS NOT NULL
      AND PULocationID IS NOT NULL
      AND DOLocationID IS NOT NULL
      AND trip_distance IS NOT NULL
    GROUP BY ALL
    HAVING COUNT(*) > 1
"""

BALANCED_CONDITION = """
    record_count = 2
    AND positive_records = 1
    AND negative_records = 1
    AND ABS(net_fare) < 0.01
    AND ABS(net_total) < 0.01
"""


def analyze_month(month: int) -> dict:
    period = f"{YEAR}-{month:02d}"
    path = RAW_DATA_DIR / f"yellow_tripdata_{period}.parquet"

    if not path.is_file():
        raise FileNotFoundError(path)

    start = time.perf_counter()

    with duckdb.connect(":memory:") as con:
        con.read_parquet(str(path)).create_view("trips")

        baseline = con.sql("""
            SELECT
                COUNT(*) AS total_records,
                COUNT(*) FILTER (
                    WHERE fare_amount < 0
                ) AS negative_fares
            FROM trips
        """).df()

        con.execute(
            f"""
            CREATE TEMP TABLE identity_groups AS
            {GROUP_QUERY}
            """
        )

        summary = con.sql(f"""
            SELECT
                COUNT(*) AS repeated_identity_groups,
                COUNT(*) FILTER (
                    WHERE positive_records > 0
                      AND negative_records > 0
                ) AS mixed_sign_groups,
                COALESCE(
                    SUM(negative_records) FILTER (
                        WHERE positive_records > 0
                    ),
                    0
                ) AS matched_negative_records,
                COUNT(*) FILTER (
                    WHERE {BALANCED_CONDITION}
                ) AS balanced_pairs
            FROM identity_groups
        """).df()

        con.execute(f"""
            CREATE TEMP VIEW balanced_pairs AS
            SELECT *
            FROM identity_groups
            WHERE {BALANCED_CONDITION}
        """)

        dimensions = {
            "vendor": "VendorID",
            "zone": "PULocationID",
            "hour": """
                EXTRACT(HOUR FROM tpep_pickup_datetime)
            """,
        }

        for name, expression in dimensions.items():
            breakdown = con.sql(f"""
                WITH baseline AS (
                    SELECT
                        {expression} AS dimension,
                        COUNT(*) AS total_records,
                        COUNT(*) FILTER (
                            WHERE fare_amount < 0
                        ) AS negative_fares
                    FROM trips
                    GROUP BY ALL
                ),
                candidates AS (
                    SELECT
                        {expression} AS dimension,
                        COUNT(*) AS balanced_pairs
                    FROM balanced_pairs
                    GROUP BY ALL
                )
                SELECT
                    b.dimension,
                    b.total_records,
                    b.negative_fares,
                    COALESCE(c.balanced_pairs, 0)
                        AS balanced_pairs
                FROM baseline AS b
                LEFT JOIN candidates AS c
                    ON b.dimension IS NOT DISTINCT
                       FROM c.dimension
                ORDER BY balanced_pairs DESC
            """).df()

            breakdown.insert(0, "period", period)

            breakdown.to_csv(
                REPORT_DIR / f"{period}_{name}.csv",
                index=False,
            )

    result = {
        "period": period,
        **baseline.iloc[0].to_dict(),
        **summary.iloc[0].to_dict(),
        "elapsed_seconds": round(time.perf_counter() - start, 3),
    }

    print(
        f"{period} | "
        f"{int(result['balanced_pairs']):,} balanced pairs | "
        f"{result['elapsed_seconds']:.3f}s",
        flush=True,
    )

    return result


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    results = []
    start = time.perf_counter()

    for month in range(1, 13):
        results.append(analyze_month(month))

        pd.DataFrame(results).to_csv(
            REPORT_DIR / "monthly_reversals.csv",
            index=False,
        )

    for dimension in ("vendor", "zone", "hour"):
        frames = [
            pd.read_csv(REPORT_DIR / f"{YEAR}-{month:02d}_{dimension}.csv")
            for month in range(1, 13)
        ]

        pd.concat(frames, ignore_index=True).to_csv(
            REPORT_DIR / f"combined_{dimension}.csv",
            index=False,
        )

    print(f"\nTotal execution time: {time.perf_counter() - start:.3f}s")
    print(f"Reports: {REPORT_DIR}")


if __name__ == "__main__":
    main()
