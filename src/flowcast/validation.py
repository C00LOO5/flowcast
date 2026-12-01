import csv
import logging
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

logger = logging.getLogger(__name__)

REQUIRED_TIMESTAMP_COLUMNS = (
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
)

REQUIRED_INTEGER_COLUMNS = (
    "PULocationID",
    "DOLocationID",
)


class DataValidationError(Exception):
    """Raised when a dataset fails validation."""


@dataclass(frozen=True)
class ValidationResult:
    """Metadata describing a validated dataset."""

    path: Path
    num_rows: int
    num_columns: int
    num_row_groups: int
    file_size_bytes: int


def validate_trip_data(path: Path) -> ValidationResult:
    """Validate the metadata and schema of a taxi trip dataset."""

    path = Path(path)

    if not path.is_file():
        raise DataValidationError(f"Dataset not found: {path}")

    try:
        with pq.ParquetFile(path) as parquet_file:
            schema = parquet_file.schema_arrow
            metadata = parquet_file.metadata

    except (pa.ArrowInvalid, OSError) as error:
        raise DataValidationError(f"Cannot read Parquet file: {path}") from error

    required_columns = REQUIRED_TIMESTAMP_COLUMNS + REQUIRED_INTEGER_COLUMNS

    missing_columns = set(required_columns) - set(schema.names)

    if missing_columns:
        raise DataValidationError(f"Missing required columns: {sorted(missing_columns)}")

    for column in REQUIRED_TIMESTAMP_COLUMNS:
        if not pa.types.is_timestamp(schema.field(column).type):
            raise DataValidationError(f"Column {column} must be a timestamp.")

    for column in REQUIRED_INTEGER_COLUMNS:
        if not pa.types.is_integer(schema.field(column).type):
            raise DataValidationError(f"Column {column} must be an integer.")

    if metadata.num_rows == 0:
        raise DataValidationError("Dataset contains no records.")

    result = ValidationResult(
        path=path,
        num_rows=metadata.num_rows,
        num_columns=metadata.num_columns,
        num_row_groups=metadata.num_row_groups,
        file_size_bytes=path.stat().st_size,
    )

    logger.info(
        "Validation passed: %s (%s rows, %d columns)",
        path.name,
        f"{result.num_rows:,}",
        result.num_columns,
    )

    return result


REQUIRED_ZONE_COLUMNS = (
    "LocationID",
    "Borough",
    "Zone",
    "service_zone",
)


@dataclass(frozen=True)
class ZoneValidationResult:
    """Metadata describing a validated taxi zone lookup."""

    path: Path
    num_zones: int
    num_columns: int
    file_size_bytes: int


def validate_zone_lookup(path: Path) -> ZoneValidationResult:
    """Validate the structure and identifiers of a taxi zone lookup."""
    path = Path(path)

    if not path.is_file():
        raise DataValidationError(f"Zone lookup not found: {path}")

    seen_ids: set[int] = set()

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, strict=True)

            if reader.fieldnames is None:
                raise DataValidationError("Zone lookup has no header.")

            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise DataValidationError("Zone lookup contains duplicate column names.")

            missing_columns = set(REQUIRED_ZONE_COLUMNS) - set(reader.fieldnames)

            if missing_columns:
                raise DataValidationError(f"Missing required columns: {sorted(missing_columns)}")

            for row in reader:
                line_number = reader.line_num

                if None in row or any(value is None for value in row.values()):
                    raise DataValidationError(f"Malformed CSV row at line {line_number}.")

                try:
                    location_id = int(row["LocationID"])
                except ValueError as error:
                    raise DataValidationError(
                        f"Invalid LocationID at line {line_number}."
                    ) from error

                if location_id < 1:
                    raise DataValidationError(f"LocationID must be positive at line {line_number}.")

                if location_id in seen_ids:
                    raise DataValidationError(f"Duplicate LocationID: {location_id}")

                for column in REQUIRED_ZONE_COLUMNS[1:]:
                    if not row[column].strip():
                        raise DataValidationError(f"Empty {column} at line {line_number}.")

                seen_ids.add(location_id)

            num_columns = len(reader.fieldnames)

    except (OSError, UnicodeError, csv.Error) as error:
        raise DataValidationError(f"Cannot read zone lookup: {path}") from error

    if not seen_ids:
        raise DataValidationError("Zone lookup contains no records.")

    result = ZoneValidationResult(
        path=path,
        num_zones=len(seen_ids),
        num_columns=num_columns,
        file_size_bytes=path.stat().st_size,
    )

    logger.info(
        "Zone lookup validation passed: %s (%d identifiers)",
        path.name,
        result.num_zones,
    )

    return result
