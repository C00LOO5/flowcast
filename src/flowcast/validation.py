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
