from datetime import datetime

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from flowcast.validation import (
    DataValidationError,
    validate_trip_data,
)


@pytest.fixture
def valid_trip_table():
    """Create a small synthetic taxi dataset."""

    return pa.table(
        {
            "tpep_pickup_datetime": [
                datetime(2025, 1, 1, 10, 0),
                datetime(2025, 1, 1, 11, 0),
            ],
            "tpep_dropoff_datetime": [
                datetime(2025, 1, 1, 10, 15),
                datetime(2025, 1, 1, 11, 20),
            ],
            "PULocationID": [161, 237],
            "DOLocationID": [237, 161],
        }
    )


def test_validate_valid_dataset(tmp_path, valid_trip_table):
    path = tmp_path / "valid.parquet"
    pq.write_table(valid_trip_table, path)

    result = validate_trip_data(path)

    assert result.path == path
    assert result.num_rows == 2
    assert result.num_columns == 4
    assert result.num_row_groups == 1
    assert result.file_size_bytes > 0


def test_validate_corrupted_file(tmp_path):
    path = tmp_path / "corrupted.parquet"
    path.write_bytes(b"This is not a Parquet file.")

    with pytest.raises(
        DataValidationError,
        match="Cannot read Parquet",
    ):
        validate_trip_data(path)


def test_validate_missing_column(tmp_path, valid_trip_table):
    path = tmp_path / "missing_column.parquet"

    table = valid_trip_table.drop(["PULocationID"])
    pq.write_table(table, path)

    with pytest.raises(
        DataValidationError,
        match="Missing required columns",
    ):
        validate_trip_data(path)


def test_validate_invalid_column_type(
    tmp_path,
    valid_trip_table,
):
    path = tmp_path / "invalid_type.parquet"

    table = valid_trip_table.set_column(
        2,
        "PULocationID",
        pa.array(["161", "237"]),
    )

    pq.write_table(table, path)

    with pytest.raises(
        DataValidationError,
        match="must be an integer",
    ):
        validate_trip_data(path)


def test_validate_empty_dataset(tmp_path, valid_trip_table):
    path = tmp_path / "empty.parquet"

    pq.write_table(valid_trip_table.slice(0, 0), path)

    with pytest.raises(
        DataValidationError,
        match="contains no records",
    ):
        validate_trip_data(path)


def test_validate_nonexistent_file(tmp_path):
    path = tmp_path / "nonexistent.parquet"

    with pytest.raises(
        DataValidationError,
        match="Dataset not found",
    ):
        validate_trip_data(path)


def test_validate_invalid_timestamp_type(
    tmp_path,
    valid_trip_table,
):
    path = tmp_path / "invalid_timestamp.parquet"

    table = valid_trip_table.set_column(
        0,
        "tpep_pickup_datetime",
        pa.array(
            [
                "2025-01-01 10:00:00",
                "2025-01-01 11:00:00",
            ]
        ),
    )

    pq.write_table(table, path)

    with pytest.raises(
        DataValidationError,
        match="must be a timestamp",
    ):
        validate_trip_data(path)
