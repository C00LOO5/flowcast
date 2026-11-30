from unittest.mock import MagicMock, patch

import pytest
import requests

from flowcast.ingestion import (
    build_trip_filename,
    build_trip_url,
    download_file,
    download_trip_data,
)
from flowcast.validation import DataValidationError, validate_trip_data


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


def test_download_validates_before_replacement(tmp_path):
    destination = tmp_path / "example.parquet"

    response = MagicMock()
    response.iter_content.return_value = [b"new data"]

    def validate_temporary_file(path):
        assert path.read_bytes() == b"new data"
        assert not destination.exists()

    validator = MagicMock(side_effect=validate_temporary_file)

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        download_file(
            "https://example.com/data.parquet",
            destination,
            validator=validator,
        )

    validator.assert_called_once_with(destination.with_suffix(".parquet.part"))

    assert destination.read_bytes() == b"new data"


def test_download_rejects_invalid_replacement(tmp_path):
    destination = tmp_path / "example.parquet"
    destination.write_bytes(b"original data")

    response = MagicMock()
    response.iter_content.return_value = [b"invalid data"]

    validator = MagicMock(side_effect=DataValidationError("Invalid dataset"))

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        with pytest.raises(DataValidationError):
            download_file(
                "https://example.com/data.parquet",
                destination,
                overwrite=True,
                validator=validator,
            )

    assert mock_get.call_count == 1
    assert destination.read_bytes() == b"original data"
    assert not destination.with_suffix(".parquet.part").exists()


def test_download_validates_existing_file(tmp_path):
    destination = tmp_path / "example.parquet"
    destination.write_bytes(b"existing data")

    validator = MagicMock()

    with patch("flowcast.ingestion.requests.get") as mock_get:
        download_file(
            "https://example.com/data.parquet",
            destination,
            validator=validator,
        )

        mock_get.assert_not_called()

    validator.assert_called_once_with(destination)


def test_download_trip_data(tmp_path):
    expected_path = tmp_path / "yellow_tripdata_2025-01.parquet"

    with patch("flowcast.ingestion.download_file") as mock_download:
        mock_download.return_value = expected_path

        result = download_trip_data(
            2025,
            1,
            output_dir=tmp_path,
        )

    mock_download.assert_called_once_with(
        "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet",
        expected_path,
        overwrite=False,
        validator=validate_trip_data,
    )

    assert result == expected_path


def test_download_does_not_retry_ssl_error(tmp_path):
    destination = tmp_path / "example.parquet"

    with (
        patch("flowcast.ingestion.requests.get") as mock_get,
        patch("flowcast.ingestion.time.sleep") as mock_sleep,
    ):
        mock_get.side_effect = requests.exceptions.SSLError("Certificate verification failed")

        with pytest.raises(requests.exceptions.SSLError):
            download_file(
                "https://example.com/data.parquet",
                destination,
            )

    mock_get.assert_called_once()
    mock_sleep.assert_not_called()
    assert not destination.exists()


def test_download_ignores_empty_chunks(tmp_path):
    destination = tmp_path / "example.parquet"

    response = MagicMock()
    response.iter_content.return_value = [
        b"first",
        b"",
        b"second",
        b"",
    ]

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        download_file(
            "https://example.com/data.parquet",
            destination,
        )

    assert destination.read_bytes() == b"firstsecond"


@pytest.mark.parametrize(
    "status_code",
    [408, 429, 500, 502, 503, 504],
)
def test_download_retries_temporary_http_error(
    tmp_path,
    status_code,
):
    destination = tmp_path / "example.parquet"

    failed_response = requests.Response()
    failed_response.status_code = status_code

    error = requests.HTTPError(
        "Temporary HTTP failure",
        response=failed_response,
    )

    response = MagicMock()
    response.iter_content.return_value = [b"downloaded data"]

    successful_request = MagicMock()
    successful_request.__enter__.return_value = response

    with (
        patch("flowcast.ingestion.requests.get") as mock_get,
        patch("flowcast.ingestion.time.sleep") as mock_sleep,
    ):
        mock_get.side_effect = [
            error,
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


def test_download_retries_after_timeout(tmp_path):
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
            requests.exceptions.Timeout("Request timed out"),
            successful_request,
        ]

        download_file(
            "https://example.com/data.parquet",
            destination,
        )

    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(2)
    assert destination.read_bytes() == b"downloaded data"
