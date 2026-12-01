"""Deterministic local input discovery and stage-specific validation."""

import csv
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from flowcast.validation import DataValidationError, validate_zone_lookup


@dataclass(frozen=True)
class ZoneReference:
    """Explicit snapshot contract. Other vintages require a validated contract."""

    snapshot: str = "tlc-265"
    expected_ids: frozenset[int] = frozenset(range(1, 266))
    special_ids: frozenset[int] = frozenset({264, 265})


@dataclass(frozen=True)
class MonthlyInput:
    path: Path
    start: datetime
    end: datetime
    rows: int

    @property
    def period(self) -> str:
        return self.start.strftime("%Y-%m")


FINANCIAL_FIELDS = (
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "Airport_fee",
    "cbd_congestion_fee",
)
IDENTITY_FIELDS = (
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "PULocationID",
    "DOLocationID",
    "trip_distance",
)
SOURCE_COLUMNS = (
    *IDENTITY_FIELDS,
    *FINANCIAL_FIELDS,
    "passenger_count",
    "payment_type",
    "RatecodeID",
    "store_and_fwd_flag",
)


def validate_reference(path: Path, contract: ZoneReference = ZoneReference()) -> list[int]:
    validate_zone_lookup(path)
    with path.open(encoding="utf-8-sig", newline="") as file:
        ids = {int(row["LocationID"]) for row in csv.DictReader(file)}
    if ids != contract.expected_ids or not contract.special_ids <= ids:
        raise DataValidationError(
            f"Incompatible reference {contract.snapshot}: "
            f"missing={sorted(contract.expected_ids - ids)}, "
            f"unexpected={sorted(ids - contract.expected_ids)}"
        )
    return sorted(ids - contract.special_ids)


def discover_inputs(
    directory: Path, year: int, months: list[int], *, stage: str = "eligibility"
) -> list[MonthlyInput]:
    """Select canonical files at the root and reject ambiguous candidate names."""
    if not months or len(months) != len(set(months)):
        raise ValueError("Request distinct, nonempty months.")
    starts = [datetime(year, month, 1) for month in sorted(months)]
    if stage not in ("eligibility", "quality", "r3"):
        raise ValueError(f"Unknown input stage: {stage}")
    for path in sorted(directory.glob("yellow_tripdata_*")):
        if not re.fullmatch(r"yellow_tripdata_\d{4}-\d{2}\.parquet", path.name):
            raise DataValidationError(f"Malformed source filename: {path.name}")
        try:
            datetime.strptime(path.name[16:23], "%Y-%m")
        except ValueError as error:
            raise DataValidationError(f"Invalid source period: {path}") from error
    result = []
    for start in starts:
        end = datetime(start.year + start.month // 12, start.month % 12 + 1, 1)
        path = (directory / f"yellow_tripdata_{start:%Y-%m}.parquet").resolve()
        if not path.is_file():
            raise DataValidationError(f"{start:%Y-%m} {path}: missing source")
        try:
            schema = pq.read_schema(path)
        except (pa.ArrowInvalid, OSError) as error:
            raise DataValidationError(f"{start:%Y-%m} {path}: unreadable schema") from error
        unsupported = set(schema.names) - set(SOURCE_COLUMNS)
        names = [name.lower() for name in schema.names]
        duplicates = sorted({name for name in names if names.count(name) > 1})
        if unsupported or duplicates:
            raise DataValidationError(
                f"{start:%Y-%m} {path}: unsupported fields {sorted(unsupported)}; "
                f"duplicate fields {duplicates}"
            )
        required = ("tpep_pickup_datetime", "PULocationID")
        if stage != "eligibility":
            for name, valid in (
                ("RatecodeID", pa.types.is_integer),
                (
                    "store_and_fwd_flag",
                    lambda dtype: pa.types.is_string(dtype) or pa.types.is_large_string(dtype),
                ),
            ):
                if name in schema.names and not valid(schema.field(name).type):
                    raise DataValidationError(f"{start:%Y-%m} {path}: invalid type for {name}")
            required += (
                "VendorID",
                "tpep_dropoff_datetime",
                "DOLocationID",
                "trip_distance",
                "passenger_count",
                "payment_type",
                "fare_amount",
                "total_amount",
            )
        if stage == "r3":
            required += FINANCIAL_FIELDS
        for name in required:
            if name not in schema.names:
                raise DataValidationError(f"{start:%Y-%m} {path}: missing field {name}")
        with pq.ParquetFile(path) as file:
            rows = file.metadata.num_rows
        if not rows:
            raise DataValidationError(f"{start:%Y-%m} {path}: empty source")
        for name in set(required) & {"tpep_pickup_datetime", "tpep_dropoff_datetime"}:
            if not pa.types.is_timestamp(schema.field(name).type):
                raise DataValidationError(f"{start:%Y-%m} {path}: {name} must be timestamp")
            if schema.field(name).type.tz is not None:
                raise DataValidationError(f"{start:%Y-%m} {path}: {name} must be timezone-naive.")
        if stage != "eligibility":
            numeric = ("VendorID", "passenger_count", "payment_type", "trip_distance")
            for name in set(numeric + FINANCIAL_FIELDS) & set(schema.names):
                if name not in schema.names:
                    raise DataValidationError(f"{path.name}: missing {name} for {stage}")
                dtype = schema.field(name).type
                if not (
                    pa.types.is_integer(dtype)
                    or pa.types.is_floating(dtype)
                    or pa.types.is_decimal(dtype)
                ):
                    raise DataValidationError(f"{start:%Y-%m} {path}: {name} must be numeric.")
        for name in set(required) & {"PULocationID", "DOLocationID"}:
            if not pa.types.is_integer(schema.field(name).type):
                raise DataValidationError(f"{start:%Y-%m} {path}: {name} must be integer")
        result.append(MonthlyInput(path, start, end, rows))
    return result
