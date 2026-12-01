import argparse
import logging
import time
from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd
from profile_data import QUERIES

from flowcast.config import PROCESSED_DATA_DIR
from flowcast.ingestion import download_trip_data

logger = logging.getLogger(__name__)


def profile_month(
    year: int,
    month: int,
    report_dir: Path,
) -> dict:
    period = f"{year}-{month:02d}"
    start = time.perf_counter()

    path = download_trip_data(year, month)

    month_dir = report_dir / period
    month_dir.mkdir(parents=True, exist_ok=True)

    period_start = datetime(year, month, 1)
    period_end = datetime(year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

    with duckdb.connect(":memory:") as con:
        con.read_parquet(str(path)).create_view("trips")

        # Reuse the existing exploratory queries.
        for name, query in QUERIES.items():
            logger.info("%s | Running %s", period, name)

            result = con.sql(query).df()
            result.to_csv(
                month_dir / f"{name}.csv",
                index=False,
            )

        # Capture the actual schema for comparison.
        schema = con.sql("DESCRIBE trips").df()
        schema.to_csv(month_dir / "schema.csv", index=False)

        # Investigate systematic missingness.
        missingness = con.sql("""
            SELECT
                VendorID,
                payment_type,
                passenger_count IS NULL AS missing_passengers,
                RatecodeID IS NULL AS missing_ratecode,
                store_and_fwd_flag IS NULL AS missing_store_flag,
                congestion_surcharge IS NULL AS missing_surcharge,
                Airport_fee IS NULL AS missing_airport_fee,
                COUNT(*) AS record_count
            FROM trips
            GROUP BY ALL
            ORDER BY record_count DESC
        """).df()

        missingness.to_csv(
            month_dir / "missingness_patterns.csv",
            index=False,
        )

        # Measure reporting-period inconsistencies.
        coverage = con.execute(
            """
            SELECT
                COUNT(*) AS total_records,
                COUNT(*) FILTER (
                    WHERE tpep_pickup_datetime >= ?
                      AND tpep_pickup_datetime < ?
                ) AS in_period,
                COUNT(*) FILTER (
                    WHERE tpep_pickup_datetime IS NULL
                ) AS missing_pickup_timestamp
            FROM trips
            """,
            [period_start, period_end],
        ).df()

        coverage["outside_period"] = (
            coverage["total_records"] - coverage["in_period"] - coverage["missing_pickup_timestamp"]
        )

        coverage.to_csv(
            month_dir / "temporal_coverage.csv",
            index=False,
        )

        # Exploratory zone-hour aggregation.
        zone_hour = con.execute(
            """
            SELECT
                DATE_TRUNC(
                    'hour', tpep_pickup_datetime
                ) AS pickup_hour,
                PULocationID AS zone_id,
                COUNT(*) AS pickup_count
            FROM trips
            WHERE tpep_pickup_datetime >= ?
              AND tpep_pickup_datetime < ?
              AND PULocationID IS NOT NULL
            GROUP BY ALL
            ORDER BY pickup_hour, zone_id
            """,
            [period_start, period_end],
        ).df()

        zone_hour.to_parquet(
            month_dir / "zone_hour_pickups.parquet",
            index=False,
        )

    elapsed = time.perf_counter() - start

    return {
        "period": period,
        "status": "success",
        "total_records": int(coverage["total_records"].iloc[0]),
        "in_period": int(coverage["in_period"].iloc[0]),
        "outside_period": int(coverage["outside_period"].iloc[0]),
        "missing_pickup_timestamp": int(coverage["missing_pickup_timestamp"].iloc[0]),
        "zone_hour_rows": len(zone_hour),
        "file_size_mib": path.stat().st_size / 1024**2,
        "elapsed_seconds": round(elapsed, 3),
    }


def consolidate_reports(
    report_dir: Path,
    successful_periods: list[str],
) -> None:
    report_names = [
        "dataset_summary",
        "data_quality",
        "duplicates",
        "descriptive_statistics",
        "missingness_patterns",
        "temporal_coverage",
        "schema",
        "daily_pickups",
        "hourly_pickups",
        "pickup_zones",
        "dropoff_zones",
        "trip_duration_percentiles",
        "trip_distance_percentiles",
    ]

    for name in report_names:
        frames = []

        for period in successful_periods:
            path = report_dir / period / f"{name}.csv"
            frame = pd.read_csv(path)
            frame.insert(0, "source_period", period)
            frames.append(frame)

        if frames:
            pd.concat(frames, ignore_index=True).to_csv(
                report_dir / f"combined_{name}.csv",
                index=False,
            )

    logger.info("Consolidated reports generated.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Download and profile monthly taxi datasets.")

    parser.add_argument("--year", type=int, default=2025)
    parser.add_argument(
        "--months",
        type=int,
        nargs="+",
        choices=range(1, 13),
        default=list(range(1, 13)),
    )

    args = parser.parse_args()

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_dir = PROCESSED_DATA_DIR / "batch_profiling" / str(args.year) / run_id
    report_dir.mkdir(parents=True, exist_ok=False)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                report_dir / "execution.log",
                encoding="utf-8",
            ),
        ],
    )

    results = []
    successful_periods = []
    start = time.perf_counter()

    for month in sorted(set(args.months)):
        period = f"{args.year}-{month:02d}"

        logger.info("Starting %s", period)

        try:
            result = profile_month(
                args.year,
                month,
                report_dir,
            )
        except Exception as error:
            logger.exception("Failed to process %s", period)

            result = {
                "period": period,
                "status": "failed",
                "error": str(error),
            }
        else:
            successful_periods.append(period)
            logger.info(
                "Completed %s | %s records | %.3fs",
                period,
                f"{result['total_records']:,}",
                result["elapsed_seconds"],
            )

        results.append(result)

        # Persist progress after each month.
        pd.DataFrame(results).to_csv(
            report_dir / "batch_summary.csv",
            index=False,
        )

    consolidate_reports(report_dir, successful_periods)

    logger.info(
        "Batch completed in %.3f seconds",
        time.perf_counter() - start,
    )
    logger.info(
        "Successful months: %d/%d",
        len(successful_periods),
        len(results),
    )
    logger.info("Reports: %s", report_dir)

    return 0 if len(successful_periods) == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
