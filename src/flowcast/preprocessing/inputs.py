"""Deterministic local input discovery and stage-specific validation."""

import csv
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from flowcast.validation import DataValidationError, validate_trip_data, validate_zone_lookup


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
    for path in directory.glob("yellow_tripdata_*"):
        if not re.fullmatch(r"yellow_tripdata_\d{4}-\d{2}\.parquet", path.name):
            raise DataValidationError(f"Malformed source filename: {path.name}")
    result = []
    for start in starts:
        end = datetime(start.year + start.month // 12, start.month % 12 + 1, 1)
        path = (directory / f"yellow_tripdata_{start:%Y-%m}.parquet").resolve()
        metadata = validate_trip_data(path)
        schema = pq.read_schema(path)
        for name in ("tpep_pickup_datetime", "tpep_dropoff_datetime"):
            if schema.field(name).type.tz is not None:
                raise DataValidationError(f"{path.name}: {name} must be timezone-naive.")
        if stage != "eligibility":
            numeric = ("VendorID", "passenger_count", "payment_type", "trip_distance")
            for name in numeric + FINANCIAL_FIELDS:
                if name not in schema.names:
                    raise DataValidationError(f"{path.name}: missing {name} for {stage}")
                dtype = schema.field(name).type
                if not (
                    pa.types.is_integer(dtype)
                    or pa.types.is_floating(dtype)
                    or pa.types.is_decimal(dtype)
                ):
                    raise DataValidationError(f"{path.name}: {name} must be numeric.")
        result.append(MonthlyInput(path, start, end, metadata.num_rows))
    return result
