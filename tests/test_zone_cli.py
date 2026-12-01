"""Tests for taxi zone lookup CLI commands."""

from unittest.mock import patch

from flowcast.cli import main
from flowcast.config import TAXI_ZONE_LOOKUP_FILENAME


def test_download_zones_command(tmp_path, capsys):
    expected_path = tmp_path / TAXI_ZONE_LOOKUP_FILENAME

    with patch(
        "flowcast.cli.download_zone_lookup",
        return_value=expected_path,
    ) as mock_download:
        exit_code = main(
            [
                "download-zones",
                "--output-dir",
                str(tmp_path),
            ]
        )

    assert exit_code == 0
    assert "Zone lookup ready" in capsys.readouterr().out

    mock_download.assert_called_once_with(
        output_dir=tmp_path,
        overwrite=False,
    )


def test_download_zones_overwrite(tmp_path):
    expected_path = tmp_path / TAXI_ZONE_LOOKUP_FILENAME

    with patch(
        "flowcast.cli.download_zone_lookup",
        return_value=expected_path,
    ) as mock_download:
        exit_code = main(
            [
                "download-zones",
                "--output-dir",
                str(tmp_path),
                "--overwrite",
            ]
        )

    assert exit_code == 0

    mock_download.assert_called_once_with(
        output_dir=tmp_path,
        overwrite=True,
    )


def test_validate_zones_command(tmp_path, capsys):
    path = tmp_path / TAXI_ZONE_LOOKUP_FILENAME

    path.write_text(
        "LocationID,Borough,Zone,service_zone\n1,EWR,Newark Airport,EWR\n264,Unknown,N/A,N/A\n",
        encoding="utf-8",
    )

    exit_code = main(
        [
            "validate-zones",
            "--output-dir",
            str(tmp_path),
        ]
    )

    output = capsys.readouterr().out

    assert exit_code == 0
    assert "Zone lookup validation report" in output
    assert "Identifiers: 2" in output
    assert "PASSED" in output


def test_validate_zones_missing_file(tmp_path):
    exit_code = main(
        [
            "validate-zones",
            "--output-dir",
            str(tmp_path),
        ]
    )

    assert exit_code == 1


def test_validate_zones_invalid_file(tmp_path):
    path = tmp_path / TAXI_ZONE_LOOKUP_FILENAME

    path.write_text(
        "LocationID,Borough,Zone,service_zone\ninvalid,EWR,Newark Airport,EWR\n",
        encoding="utf-8",
    )

    exit_code = main(
        [
            "validate-zones",
            "--output-dir",
            str(tmp_path),
        ]
    )

    assert exit_code == 1
