"""Tests for taxi zone lookup validation."""

import pytest

from flowcast.validation import (
    DataValidationError,
    validate_zone_lookup,
)

HEADER = "LocationID,Borough,Zone,service_zone\n"


@pytest.fixture
def valid_lookup(tmp_path):
    path = tmp_path / "taxi_zone_lookup.csv"

    path.write_text(
        HEADER
        + "1,EWR,Newark Airport,EWR\n"
        + "161,Manhattan,Midtown Center,Yellow Zone\n"
        + "264,Unknown,N/A,N/A\n"
        + "265,N/A,Outside of NYC,N/A\n",
        encoding="utf-8",
    )

    return path


def test_valid_zone_lookup(valid_lookup):
    result = validate_zone_lookup(valid_lookup)

    assert result.path == valid_lookup
    assert result.num_zones == 4
    assert result.num_columns == 4
    assert result.file_size_bytes == valid_lookup.stat().st_size


def test_missing_lookup(tmp_path):
    with pytest.raises(DataValidationError, match="not found"):
        validate_zone_lookup(tmp_path / "missing.csv")


def test_empty_lookup(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text(HEADER, encoding="utf-8")

    with pytest.raises(DataValidationError, match="no records"):
        validate_zone_lookup(path)


def test_missing_required_column(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        "LocationID,Borough,Zone\n1,EWR,Newark Airport\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="Missing required columns"):
        validate_zone_lookup(path)


def test_duplicate_location_id(tmp_path):
    path = tmp_path / "duplicate.csv"

    path.write_text(
        HEADER + "1,EWR,Newark Airport,EWR\n" + "1,Manhattan,Midtown Center,Yellow Zone\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="Duplicate LocationID"):
        validate_zone_lookup(path)


@pytest.mark.parametrize("location_id", ["abc", "1.5", ""])
def test_invalid_location_id(tmp_path, location_id):
    path = tmp_path / "invalid.csv"

    path.write_text(
        HEADER + f"{location_id},EWR,Newark Airport,EWR\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="Invalid LocationID"):
        validate_zone_lookup(path)


@pytest.mark.parametrize("location_id", [0, -1])
def test_nonpositive_location_id(tmp_path, location_id):
    path = tmp_path / "invalid.csv"

    path.write_text(
        HEADER + f"{location_id},EWR,Newark Airport,EWR\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="must be positive"):
        validate_zone_lookup(path)


def test_empty_zone_name(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        HEADER + "1,EWR,,EWR\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="Empty Zone"):
        validate_zone_lookup(path)


def test_malformed_row(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        HEADER + "1,EWR,Newark Airport\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="Malformed CSV row"):
        validate_zone_lookup(path)
