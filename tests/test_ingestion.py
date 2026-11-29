from unittest.mock import MagicMock, patch

import pytest
import requests

from flowcast.ingestion import (
    build_trip_filename,
    build_trip_url,
    download_file,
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


def test_download_file(tmp_path):
    destination = tmp_path / "example.parquet"

    response = MagicMock()
    response.iter_content.return_value = [
        b"first chunk",
        b"second chunk",
    ]

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        result = download_file(
            "https://example.com/data.parquet",
            destination,
        )

    assert result == destination
    assert destination.read_bytes() == b"first chunksecond chunk"
    assert not destination.with_suffix(".parquet.part").exists()


def test_download_skips_existing_file(tmp_path):
    destination = tmp_path / "example.parquet"
    destination.write_bytes(b"existing data")

    with patch("flowcast.ingestion.requests.get") as mock_get:
        result = download_file(
            "https://example.com/data.parquet",
            destination,
        )

        mock_get.assert_not_called()

    assert result == destination
    assert destination.read_bytes() == b"existing data"


def test_download_overwrites_existing_file(tmp_path):
    destination = tmp_path / "example.parquet"
    destination.write_bytes(b"old data")

    response = MagicMock()
    response.iter_content.return_value = [b"new data"]

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        download_file(
            "https://example.com/data.parquet",
            destination,
            overwrite=True,
        )

    assert destination.read_bytes() == b"new data"


def test_download_cleans_up_after_failure(tmp_path):
    destination = tmp_path / "example.parquet"

    def failing_stream():
        yield b"partial data"
        raise requests.ConnectionError("Connection lost")

    response = MagicMock()
    response.iter_content.return_value = failing_stream()

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        with pytest.raises(requests.ConnectionError):
            download_file(
                "https://example.com/data.parquet",
                destination,
            )

    assert not destination.exists()
    assert not destination.with_suffix(".parquet.part").exists()
