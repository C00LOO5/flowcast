import pytest

from flowcast.ingestion import (
    build_trip_filename,
    build_trip_url,
)


@pytest.mark.parametrize(
    ("year", "month", "expected"),
    [
        (2025, 1, "yellow_tripdata_2025-01.parquet"),
        (2024, 9, "yellow_tripdata_2024-09.parquet"),
        (2023, 12, "yellow_tripdata_2023-12.parquet"),
    ],
)
def test_build_trip_filename(year, month, expected):
    assert build_trip_filename(year, month) == expected


@pytest.mark.parametrize("month", [0, -1, 13, 100])
def test_invalid_month(month):
    with pytest.raises(ValueError):
        build_trip_filename(2025, month)


def test_invalid_year():
    with pytest.raises(ValueError):
        build_trip_filename(2008, 1)


def test_build_trip_url():
    expected = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"

    assert build_trip_url(2025, 1) == expected
