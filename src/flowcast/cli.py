import argparse
import logging
from importlib.metadata import version
from pathlib import Path

import requests

from flowcast.config import RAW_DATA_DIR
from flowcast.ingestion import (
    build_trip_filename,
    download_trip_data,
)
from flowcast.validation import (
    DataValidationError,
    validate_trip_data,
)

logger = logging.getLogger(__name__)


def configure_logging(verbose: bool = False) -> None:
    """Configure application-wide logging."""

    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def add_dataset_arguments(parser: argparse.ArgumentParser) -> None:
    """Add shared dataset arguments to a command."""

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

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=RAW_DATA_DIR,
        help="Directory containing raw datasets.",
    )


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

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the FlowCast command-line application."""

    parser = build_parser()
    args = parser.parse_args(argv)

    configure_logging(args.verbose)

    try:
        return args.handler(args)

    except (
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
