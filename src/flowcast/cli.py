import argparse
import logging
from importlib.metadata import version
from pathlib import Path

import duckdb
import requests

from flowcast.config import RAW_DATA_DIR, TAXI_ZONE_LOOKUP_FILENAME
from flowcast.ingestion import (
    build_trip_filename,
    download_trip_data,
    download_zone_lookup,
)
from flowcast.preprocessing.pipeline import preprocess
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.validation import (
    DataValidationError,
    validate_trip_data,
    validate_zone_lookup,
)

logger = logging.getLogger(__name__)


def handle_preprocess(args: argparse.Namespace) -> int:
    settings = PreprocessingSettings(
        raw_data_dir=args.raw_dir, memory_limit=args.memory_limit, threads=args.threads
    )
    policies = ("baseline", "r3") if args.policy == "both" else (args.policy,)
    path = preprocess(settings, args.year, args.months, args.destination, policies=policies)
    print(f"Preprocessing run ready: {path}")
    return 0


def handle_forecast(args: argparse.Namespace) -> int:
    from flowcast.forecasting.artifacts import publish_benchmark
    from flowcast.forecasting.settings import ForecastSettings

    settings = ForecastSettings(
        dataset=args.dataset, memory_limit=args.memory_limit, threads=args.threads
    )
    path = publish_benchmark(settings, args.configuration, args.destination, args.split)
    print(f"Forecast benchmark ready: {path}")
    return 0


def handle_ml(args: argparse.Namespace) -> int:
    from flowcast.forecasting.ml_inference import run_cli

    return run_cli(args)


def configure_logging(verbose: bool = False) -> None:
    """Configure application-wide logging."""

    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def add_output_directory_argument(
    parser: argparse.ArgumentParser,
) -> None:
    """Add the shared raw data directory argument."""

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=RAW_DATA_DIR,
        help="Directory containing raw datasets.",
    )


def add_dataset_arguments(parser: argparse.ArgumentParser) -> None:
    """Add shared monthly dataset arguments to a command."""

    parser.add_argument(
        "--year",
        type=int,
        required=True,
        help="Dataset year, for example 2025.",
    )

    parser.add_argument(
        "--month",
        type=int,
        choices=range(1, 13),
        required=True,
        help="Dataset month (1-12).",
    )

    add_output_directory_argument(parser)


def handle_download(args: argparse.Namespace) -> int:
    """Execute the download command."""

    path = download_trip_data(
        args.year,
        args.month,
        output_dir=args.output_dir,
        overwrite=args.overwrite,
    )

    print(f"Dataset ready: {path}")

    return 0


def handle_validate(args: argparse.Namespace) -> int:
    """Execute the validation command."""

    filename = build_trip_filename(args.year, args.month)
    path = args.output_dir / filename

    result = validate_trip_data(path)

    print("\nDataset validation report")
    print("-" * 40)
    print(f"File:       {result.path.name}")
    print(f"Rows:       {result.num_rows:,}")
    print(f"Columns:    {result.num_columns}")
    print(f"Row groups: {result.num_row_groups}")
    print(f"Size:       {result.file_size_bytes / 1024**2:.2f} MiB")
    print("Status:     PASSED")

    return 0


def handle_download_zones(args: argparse.Namespace) -> int:
    """Execute the taxi zone lookup download command."""

    path = download_zone_lookup(
        output_dir=args.output_dir,
        overwrite=args.overwrite,
    )

    print(f"Zone lookup ready: {path}")

    return 0


def handle_validate_zones(args: argparse.Namespace) -> int:
    """Execute the taxi zone lookup validation command."""

    path = args.output_dir / TAXI_ZONE_LOOKUP_FILENAME

    result = validate_zone_lookup(path)

    print("\nZone lookup validation report")
    print("-" * 40)
    print(f"File:        {result.path.name}")
    print(f"Identifiers: {result.num_zones:,}")
    print(f"Columns:     {result.num_columns}")
    print(f"Size:        {result.file_size_bytes / 1024:.2f} KiB")
    print("Status:      PASSED")

    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct the FlowCast command-line parser."""

    parser = argparse.ArgumentParser(
        prog="flowcast",
        description=("Predictive intelligence platform for urban mobility."),
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {version('flowcast')}",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging.",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    preprocessing_parser = subparsers.add_parser(
        "preprocess", help="Preprocess local monthly inputs."
    )
    preprocessing_parser.add_argument("--year", type=int, required=True)
    preprocessing_parser.add_argument(
        "--months", type=int, nargs="+", choices=range(1, 13), default=list(range(1, 13))
    )
    preprocessing_parser.add_argument("--raw-dir", type=Path, default=RAW_DATA_DIR)
    preprocessing_parser.add_argument("--destination", type=Path, required=True)
    preprocessing_parser.add_argument("--memory-limit", default="4GB")
    preprocessing_parser.add_argument("--threads", type=int, default=4)
    preprocessing_parser.add_argument(
        "--policy", choices=("both", "baseline", "r3"), default="both"
    )
    preprocessing_parser.set_defaults(handler=handle_preprocess)

    from flowcast.forecasting.settings import ForecastSettings

    forecast_parser = subparsers.add_parser("forecast", help="Run a frozen forecasting benchmark.")
    forecast_parser.add_argument("--dataset", type=Path, default=ForecastSettings().dataset)
    forecast_parser.add_argument("--configuration", type=Path, required=True)
    forecast_parser.add_argument("--destination", type=Path, required=True)
    forecast_parser.add_argument("--split", choices=("validation", "test"), default="test")
    forecast_parser.add_argument("--memory-limit", default="4GB")
    forecast_parser.add_argument("--threads", type=int, default=4)
    forecast_parser.set_defaults(handler=handle_forecast)

    for command in ("ml-validate", "ml-predict"):
        ml_parser = subparsers.add_parser(command, help="Verify or use a frozen ML publication.")
        ml_parser.add_argument("--freeze", type=Path, required=True)
        ml_parser.add_argument("--reference", type=Path)
        ml_parser.set_defaults(handler=handle_ml)
        if command == "ml-predict":
            ml_parser.add_argument(
                "--model", choices=("ML01", "ML02", "ML03", "U01"), required=True
            )
            ml_parser.add_argument("--horizon", type=int, choices=(1, 3, 6, 24), required=True)
            ml_parser.add_argument("--history", type=Path, required=True)
            ml_parser.add_argument("--origin", required=True)
            ml_parser.add_argument("--issued-at", required=True)
            ml_parser.add_argument("--destination", type=Path, required=True)

    download_parser = subparsers.add_parser(
        "download",
        help="Download and validate monthly taxi trip data.",
    )

    add_dataset_arguments(download_parser)

    download_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing dataset.",
    )

    download_parser.set_defaults(handler=handle_download)

    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate an existing taxi trip dataset.",
    )

    add_dataset_arguments(validate_parser)

    validate_parser.set_defaults(handler=handle_validate)

    download_zones_parser = subparsers.add_parser(
        "download-zones",
        help="Download and validate the official taxi zone lookup.",
    )

    add_output_directory_argument(download_zones_parser)

    download_zones_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing zone lookup.",
    )

    download_zones_parser.set_defaults(
        handler=handle_download_zones,
    )

    validate_zones_parser = subparsers.add_parser(
        "validate-zones",
        help="Validate an existing taxi zone lookup.",
    )

    add_output_directory_argument(validate_zones_parser)

    validate_zones_parser.set_defaults(
        handler=handle_validate_zones,
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the FlowCast command-line application."""

    parser = build_parser()
    args = parser.parse_args(argv)

    configure_logging(args.verbose)

    try:
        return args.handler(args)

    except (
        duckdb.Error,
        DataValidationError,
        requests.exceptions.RequestException,
        OSError,
        ValueError,
    ) as error:
        logger.error("%s", error)
        return 1

    except KeyboardInterrupt:
        logger.warning("Operation cancelled by user.")
        return 130
