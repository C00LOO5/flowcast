import csv
import json
from datetime import datetime

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from flowcast.preprocessing.inputs import FINANCIAL_FIELDS
from flowcast.preprocessing.pipeline import preprocess
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.preprocessing.storage import file_digest


@pytest.fixture
def pipeline_inputs(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    with (raw / "taxi_zone_lookup.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["LocationID", "Borough", "Zone", "service_zone"])
        writer.writerows((i, "N/A", "N/A", "N/A") for i in range(1, 266))
    data = {
        "tpep_pickup_datetime": [datetime(2024, 11, 3, 1, 30)] * 2,
        "tpep_dropoff_datetime": [datetime(2024, 11, 3, 1, 45)] * 2,
        "PULocationID": [1, 1],
        "DOLocationID": [265, 265],
        "VendorID": [1, 1],
        "trip_distance": [1.0, 1.0],
        "passenger_count": [1, 1],
        "payment_type": [1, 1],
    }
    data.update({name: [1.0, -1.0] for name in FINANCIAL_FIELDS})
    pq.write_table(pa.table(data), raw / "yellow_tripdata_2024-11.parquet")
    return PreprocessingSettings(raw_data_dir=raw, temp_dir=tmp_path / "tmp")


def test_pipeline_roundtrip_reproducibility_and_preservation(pipeline_inputs, tmp_path):
    settings = pipeline_inputs
    before = {p.name: file_digest(p) for p in settings.raw_data_dir.iterdir()}
    first = preprocess(settings, 2024, [11], tmp_path / "first")
    second = preprocess(settings, 2024, [11], tmp_path / "second")
    manifest = json.loads((first / "manifest.json").read_text())
    assert manifest["months"][0]["counts"] == {"baseline": 2, "r3": 1, "r3_excluded": 1}
    for path in first.rglob("*.parquet"):
        relative = path.relative_to(first)
        assert pq.read_table(path).equals(pq.read_table(second / relative))
    with duckdb.connect() as con:
        path = str(first / "baseline/2024-11/utc.parquet")
        assert con.execute(
            "SELECT count(*) FROM read_parquet(?) WHERE dst_ambiguous AND target_available",
            [path],
        ).fetchone() == (0,)
    assert before == {p.name: file_digest(p) for p in settings.raw_data_dir.iterdir()}
    assert not list(settings.temp_dir.iterdir())
    with pytest.raises(ValueError, match="already exists"):
        preprocess(settings, 2024, [11], first)
    with pytest.raises(ValueError, match="separate"):
        preprocess(settings, 2024, [11], settings.raw_data_dir / "output")


def test_failed_pipeline_is_not_published(pipeline_inputs, tmp_path, monkeypatch):
    import flowcast.preprocessing.pipeline as pipeline

    def fail(*args):
        raise RuntimeError("publication test")

    monkeypatch.setattr(pipeline, "export_grids", fail)
    with pytest.raises(RuntimeError, match="publication test"):
        preprocess(pipeline_inputs, 2024, [11], tmp_path / "failed")
    assert not (tmp_path / "failed").exists()
    assert not list(tmp_path.glob(".flowcast-*"))


def test_preprocessing_cli_success_and_failure(pipeline_inputs, tmp_path, capsys):
    from flowcast.cli import main

    args = [
        "preprocess",
        "--year",
        "2024",
        "--months",
        "11",
        "--raw-dir",
        str(pipeline_inputs.raw_data_dir),
        "--destination",
        str(tmp_path / "cli"),
    ]
    assert main(args) == 0
    assert "Preprocessing run ready" in capsys.readouterr().out
    assert main(args) == 1
    args[-1] = str(tmp_path / "baseline_cli")
    assert main([*args, "--policy", "baseline"]) == 0
    assert not (tmp_path / "baseline_cli" / "r3").exists()
