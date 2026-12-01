"""Tests for taxi zone lookup ingestion."""

from unittest.mock import patch

from flowcast.config import (
    TAXI_ZONE_LOOKUP_FILENAME,
    TAXI_ZONE_LOOKUP_URL,
)
from flowcast.ingestion import download_zone_lookup
from flowcast.validation import validate_zone_lookup


def test_download_zone_lookup(tmp_path):
    expected_path = tmp_path / TAXI_ZONE_LOOKUP_FILENAME

    with patch(
        "flowcast.ingestion.download_file",
        return_value=expected_path,
    ) as mock_download:
        result = download_zone_lookup(output_dir=tmp_path)

    assert result == expected_path

    mock_download.assert_called_once_with(
        TAXI_ZONE_LOOKUP_URL,
        expected_path,
        overwrite=False,
        validator=validate_zone_lookup,
    )


def test_download_zone_lookup_overwrite(tmp_path):
    expected_path = tmp_path / TAXI_ZONE_LOOKUP_FILENAME

    with patch(
        "flowcast.ingestion.download_file",
        return_value=expected_path,
    ) as mock_download:
        download_zone_lookup(
            output_dir=tmp_path,
            overwrite=True,
        )

    mock_download.assert_called_once_with(
        TAXI_ZONE_LOOKUP_URL,
        expected_path,
        overwrite=True,
        validator=validate_zone_lookup,
    )
