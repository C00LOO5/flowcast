from unittest.mock import patch

import pytest
import requests

from flowcast.cli import build_parser, main
from flowcast.validation import (
    DataValidationError,
    ValidationResult,
)


def test_download_argument_parsing():
    parser = build_parser()

    args = parser.parse_args(
        [
            "download",
            "--year",
            "2025",
            "--month",
            "1",
            "--overwrite",
        ]
    )

    assert args.command == "download"
    assert args.year == 2025
    assert args.month == 1
    assert args.overwrite is True


def test_validate_argument_parsing():
    parser = build_parser()

    args = parser.parse_args(
        [
            "validate",
            "--year",
            "2025",
            "--month",
            "1",
        ]
    )

    assert args.command == "validate"
    assert args.year == 2025
    assert args.month == 1


@pytest.mark.parametrize("month", ["0", "13"])
def test_invalid_month(month):
    parser = build_parser()

    with pytest.raises(SystemExit) as error:
        parser.parse_args(
            [
                "download",
                "--year",
                "2025",
                "--month",
                month,
            ]
        )

    assert error.value.code == 2


def test_missing_required_argument():
    parser = build_parser()

    with pytest.raises(SystemExit) as error:
        parser.parse_args(["download", "--year", "2025"])

    assert error.value.code == 2


def test_download_command(tmp_path, capsys):
    path = tmp_path / "yellow_tripdata_2025-01.parquet"

    with patch("flowcast.cli.download_trip_data") as mock_download:
        mock_download.return_value = path

        exit_code = main(
            [
                "download",
                "--year",
                "2025",
                "--month",
                "1",
                "--output-dir",
                str(tmp_path),
            ]
        )

    mock_download.assert_called_once_with(
        2025,
        1,
        output_dir=tmp_path,
        overwrite=False,
    )

    assert exit_code == 0
    assert "Dataset ready:" in capsys.readouterr().out


def test_validate_command(tmp_path, capsys):
    path = tmp_path / "yellow_tripdata_2025-01.parquet"

    result = ValidationResult(
        path=path,
        num_rows=1000,
        num_columns=20,
        num_row_groups=1,
        file_size_bytes=1024,
    )

    with patch("flowcast.cli.validate_trip_data") as mock_validate:
        mock_validate.return_value = result

        exit_code = main(
            [
                "validate",
                "--year",
                "2025",
                "--month",
                "1",
                "--output-dir",
                str(tmp_path),
            ]
        )

    mock_validate.assert_called_once_with(path)

    output = capsys.readouterr().out

    assert exit_code == 0
    assert "1,000" in output
    assert "PASSED" in output


def test_validation_failure(tmp_path):
    with patch("flowcast.cli.validate_trip_data") as mock_validate:
        mock_validate.side_effect = DataValidationError("Invalid dataset")

        exit_code = main(
            [
                "validate",
                "--year",
                "2025",
                "--month",
                "1",
                "--output-dir",
                str(tmp_path),
            ]
        )

    assert exit_code == 1


def test_help_command(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--help"])

    assert error.value.code == 0

    output = capsys.readouterr().out

    assert "download" in output
    assert "validate" in output


def test_version_command(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--version"])

    assert error.value.code == 0
    assert "flowcast" in capsys.readouterr().out


def test_cli_keyboard_interrupt():
    with patch("flowcast.cli.download_trip_data") as mock_download:
        mock_download.side_effect = KeyboardInterrupt

        exit_code = main(
            [
                "download",
                "--year",
                "2025",
                "--month",
                "1",
            ]
        )

    assert exit_code == 130


def test_cli_network_failure():
    with patch("flowcast.cli.download_trip_data") as mock_download:
        mock_download.side_effect = requests.ConnectionError("Network unavailable")

        exit_code = main(
            [
                "download",
                "--year",
                "2025",
                "--month",
                "1",
            ]
        )

    assert exit_code == 1
