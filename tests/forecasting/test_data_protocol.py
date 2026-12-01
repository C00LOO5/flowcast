import json

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from flowcast.forecasting.data import SCHEMA, Panel, load_panel, require_alignment, validate_frame
from flowcast.forecasting.protocol import BOUNDS, TIMEZONE, boundary, schedule, split_for
from flowcast.forecasting.settings import ForecastSettings
from flowcast.preprocessing.storage import file_digest


def frame_for(times, zones=(1, 2)):
    local = times.tz_convert(TIMEZONE).tz_localize(None)
    ambiguous = np.repeat(local.duplicated(keep=False), len(zones))
    frame = pd.MultiIndex.from_product([times, zones], names=["timestamp_utc", "zone_id"]).to_frame(
        index=False
    )
    frame["timestamp_local"] = np.repeat(local.to_numpy(), len(zones))
    frame["pickup_count"] = np.where(ambiguous, np.nan, 0)
    frame["target_available"] = ~ambiguous
    frame["dst_ambiguous"] = ambiguous
    frame["source_coverage_available"] = True
    frame["reconciliation_policy"] = "baseline"
    return frame[list(SCHEMA)]


@pytest.fixture
def publication(tmp_path):
    times = pd.date_range(
        "2025-01-01", "2025-02-01", freq="h", inclusive="left", tz=TIMEZONE
    ).tz_convert("UTC")
    ref = tmp_path / "zones.csv"
    ref.write_text(
        "LocationID,Borough,Zone,service_zone\n"
        + "".join(f"{z},N/A,N/A,N/A\n" for z in range(1, 266))
    )
    path = tmp_path / "baseline/2025-01/utc.parquet"
    path.parent.mkdir(parents=True)
    pq.write_table(
        pa.Table.from_pandas(frame_for(times, range(1, 264)), schema=pa.schema(SCHEMA)), path
    )
    manifest = {
        "schema_version": 1,
        "coverage_policy": "adr-010-citywide-positive",
        "settings": {"timezone": TIMEZONE},
        "output_policies": ["baseline", "r3"],
        "months": [{"period": f"2025-{m:02}"} for m in range(1, 13)],
        "reference": {
            "path": str(ref),
            "sha256": file_digest(ref),
            "snapshot": "tlc-265",
            "expected_ids": list(range(1, 266)),
            "special_ids": [264, 265],
        },
        "artifact_hashes": {"baseline/2025-01/utc.parquet": file_digest(path)},
    }
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    return ForecastSettings(dataset=tmp_path), manifest


def test_loader_roundtrip(publication):
    settings, _ = publication
    panel = load_panel(settings, through_month=1)
    assert panel.values.shape == (744, 263)
    assert panel.available.all() and panel.values.sum() == 0
    assert panel.geography.loc[1, "Zone"] == "N/A"
    assert panel.provenance["manifest_sha256"] == file_digest(settings.dataset / "manifest.json")
    require_alignment(panel, panel)
    altered = Panel(**{**vars(panel), "available": ~panel.available})
    with pytest.raises(ValueError, match="align"):
        require_alignment(panel, altered)


@pytest.mark.parametrize(
    "mutation",
    [
        "version",
        "coverage",
        "timezone",
        "policy",
        "periods",
        "reference",
        "hash",
        "schema",
        "missing_manifest",
    ],
)
def test_loader_rejects_contract_failures(publication, mutation):
    settings, m = publication
    path = settings.dataset / "manifest.json"
    if mutation == "version":
        m["schema_version"] = 2
    if mutation == "coverage":
        m["coverage_policy"] = "unknown"
    if mutation == "timezone":
        m["settings"]["timezone"] = "UTC"
    if mutation == "policy":
        m["output_policies"] = ["r3"]
    if mutation == "periods":
        m["months"].pop()
    if mutation == "reference":
        m["reference"]["sha256"] = "wrong"
    if mutation == "hash":
        m["artifact_hashes"] = {}
    if mutation == "schema":
        artifact = settings.dataset / "baseline/2025-01/utc.parquet"
        pq.write_table(pa.table({"wrong": [1]}), artifact)
        m["artifact_hashes"]["baseline/2025-01/utc.parquet"] = file_digest(artifact)
    path.write_text(json.dumps(m))
    if mutation == "missing_manifest":
        settings = ForecastSettings(dataset=settings.dataset / "absent")
    with pytest.raises((ValueError, FileNotFoundError)):
        load_panel(settings, through_month=1)


@pytest.mark.parametrize(
    "mutation",
    [
        "duplicate",
        "missing",
        "local",
        "null",
        "negative",
        "policy",
        "availability",
        "coverage",
        "dst",
    ],
)
def test_frame_invariants(mutation):
    times = pd.date_range("2025-11-02T04:00Z", periods=5, freq="h")
    f = frame_for(times)
    arrays = validate_frame(f, times, [1, 2], "baseline")
    assert np.isnan(arrays[0][1:3]).all()
    if mutation == "duplicate":
        f = pd.concat([f, f.iloc[:1]])
    if mutation == "missing":
        f = f.iloc[1:]
    if mutation == "local":
        f.loc[0, "timestamp_local"] += pd.Timedelta(hours=1)
    if mutation == "null":
        f.loc[0, "reconciliation_policy"] = None
    if mutation == "negative":
        f.loc[0, "pickup_count"] = -1
    if mutation == "policy":
        f.loc[0, "reconciliation_policy"] = "r3"
    if mutation == "availability":
        f.loc[0, "pickup_count"] = np.nan
    if mutation == "coverage":
        f.loc[0, "source_coverage_available"] = False
    if mutation == "dst":
        f.loc[0, "dst_ambiguous"] = True
    with pytest.raises(ValueError):
        validate_frame(f, times, [1, 2], "baseline")


def test_protocol_and_settings():
    assert boundary("2025-09-01") == pd.Timestamp("2025-09-01T04:00Z")
    assert boundary("2026-01-01") == pd.Timestamp("2026-01-01T05:00Z")
    for split, (start, end) in BOUNDS.items():
        assert split_for(start) == split and split_for(end - pd.Timedelta(hours=1)) == split
    assert split_for(boundary("2026-01-01")) is None
    with pytest.raises(ValueError):
        split_for(pd.Timestamp("2025-01-01"))
    times = pd.date_range("2025-08-31T04:00Z", "2025-11-01T03:00Z", freq="h")
    for h in (1, 3, 6, 24):
        s = schedule(times, "validation", h)
        assert s.iloc[0].target_timestamp_utc == BOUNDS["validation"][0] + pd.Timedelta(hours=h - 1)
        assert (s.target_timestamp_utc - s.origin_utc == pd.Timedelta(hours=h)).all()
    with pytest.raises(ValueError):
        schedule(times, "training", 1)
    with pytest.raises(ValueError):
        schedule(times[25:], "validation", 24)
    with pytest.raises(ValueError):
        ForecastSettings(threads=0)
    with pytest.raises(ValueError):
        ForecastSettings(memory_limit=" ")
    with pytest.raises(ValueError):
        load_panel(ForecastSettings(), "bad")
