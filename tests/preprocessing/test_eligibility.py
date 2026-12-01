import csv
from datetime import datetime

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from flowcast.preprocessing.eligibility import classify_month
from flowcast.preprocessing.inputs import ZoneReference, discover_inputs, validate_reference
from flowcast.validation import DataValidationError


def write_trips(path):
    pq.write_table(
        pa.table(
            {
                "tpep_pickup_datetime": [
                    datetime(2024, 12, 1),
                    datetime(2025, 1, 1),
                    None,
                    datetime(2024, 12, 31),
                ],
                "tpep_dropoff_datetime": [datetime(2025, 1, 1)] * 4,
                "PULocationID": [1, 264, None, 999],
                "DOLocationID": [265] * 4,
            }
        ),
        path,
    )


def test_classification_conserves_overlapping_exclusions(tmp_path):
    path = tmp_path / "yellow_tripdata_2024-12.parquet"
    write_trips(path)
    source = discover_inputs(tmp_path, 2024, [12])[0]
    with duckdb.connect() as con:
        audit = classify_month(con, source, [1], [264, 265])
        assert audit == dict(
            input=4,
            excluded=3,
            missing_timestamp=1,
            outside_period=1,
            missing_pickup=1,
            unknown_pickup=1,
            special_pickup=1,
        )
        assert con.execute("SELECT PULocationID FROM eligible").fetchall() == [(1,)]
    assert source.end == datetime(2025, 1, 1)


def test_discovery_failures(tmp_path):
    with pytest.raises(ValueError):
        discover_inputs(tmp_path, 2025, [1, 1])
    with pytest.raises(ValueError):
        discover_inputs(tmp_path, 2025, [13])
    with pytest.raises(ValueError):
        discover_inputs(tmp_path, 2025, [1], stage="invalid")
    with pytest.raises(DataValidationError):
        discover_inputs(tmp_path, 2025, [1])
    path = tmp_path / "yellow_tripdata_2025-01.parquet"
    write_trips(path)
    with pytest.raises(DataValidationError, match="VendorID"):
        discover_inputs(tmp_path, 2025, [1], stage="r3")
    (tmp_path / "yellow_tripdata_2025-1.parquet").touch()
    with pytest.raises(DataValidationError, match="Malformed"):
        discover_inputs(tmp_path, 2025, [1])


def test_reference_literal_na_and_completeness(tmp_path):
    path = tmp_path / "zones.csv"
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["LocationID", "Borough", "Zone", "service_zone"])
        writer.writerows((i, "N/A", "N/A", "N/A") for i in range(1, 266))
    assert validate_reference(path) == list(range(1, 264))
    with pytest.raises(DataValidationError, match="Incompatible"):
        validate_reference(path, ZoneReference(expected_ids=frozenset({1})))
