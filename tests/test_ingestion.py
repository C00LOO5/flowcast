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
                max_attempts=1,
            )

    assert not destination.exists()
    assert not destination.with_suffix(".parquet.part").exists()


def test_download_retries_after_connection_error(tmp_path):
    destination = tmp_path / "example.parquet"

    response = MagicMock()
    response.iter_content.return_value = [b"downloaded data"]

    successful_request = MagicMock()
    successful_request.__enter__.return_value = response

    with (
        patch("flowcast.ingestion.requests.get") as mock_get,
        patch("flowcast.ingestion.time.sleep") as mock_sleep,
    ):
        mock_get.side_effect = [
            requests.ConnectionError("Connection lost"),
            successful_request,
        ]

        result = download_file(
            "https://example.com/data.parquet",
            destination,
        )

    assert result == destination
    assert destination.read_bytes() == b"downloaded data"
    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(2)


def test_download_exhausts_retries(tmp_path):
    destination = tmp_path / "example.parquet"

    with (
        patch("flowcast.ingestion.requests.get") as mock_get,
        patch("flowcast.ingestion.time.sleep") as mock_sleep,
    ):
        mock_get.side_effect = requests.ConnectionError("Connection unavailable")

        with pytest.raises(requests.ConnectionError):
            download_file(
                "https://example.com/data.parquet",
                destination,
            )

    assert mock_get.call_count == 3
    assert mock_sleep.call_count == 2

    delays = [call.args[0] for call in mock_sleep.call_args_list]

    assert delays == [2, 4]
    assert not destination.exists()


@pytest.mark.parametrize("status_code", [403, 404])
def test_download_does_not_retry_permanent_http_error(
    tmp_path,
    status_code,
):
    destination = tmp_path / "example.parquet"

    response = requests.Response()
    response.status_code = status_code

    error = requests.HTTPError(
        "Permanent HTTP error",
        response=response,
    )

    with (
        patch("flowcast.ingestion.requests.get") as mock_get,
        patch("flowcast.ingestion.time.sleep") as mock_sleep,
    ):
        mock_get.side_effect = error

        with pytest.raises(requests.HTTPError):
            download_file(
                "https://example.com/data.parquet",
                destination,
            )

    assert mock_get.call_count == 1
    mock_sleep.assert_not_called()


def test_download_rejects_invalid_max_attempts(tmp_path):
    destination = tmp_path / "example.parquet"

    with pytest.raises(ValueError):
        download_file(
            "https://example.com/data.parquet",
            destination,
            max_attempts=0,
        )


def test_download_preserves_existing_file_after_failure(tmp_path):
    destination = tmp_path / "example.parquet"
    destination.write_bytes(b"original data")

    def failing_stream():
        yield b"incomplete replacement"
        raise requests.ConnectionError("Connection lost")

    response = MagicMock()
    response.iter_content.return_value = failing_stream()

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        with pytest.raises(requests.ConnectionError):
            download_file(
                "https://example.com/data.parquet",
                destination,
                overwrite=True,
                max_attempts=1,
            )

    assert destination.read_bytes() == b"original data"
    assert not destination.with_suffix(".parquet.part").exists()
