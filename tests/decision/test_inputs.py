from dataclasses import replace

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from flowcast.decision.contracts import Epoch, Outcome
from flowcast.decision.inputs import (
    Artifact,
    connection,
    points,
    quantiles,
    read_forecasts,
    read_outcome,
    saved_reference,
)
from flowcast.preprocessing.storage import file_digest


def point_rows(epoch):
    return [
        {
            "zone_id": i,
            "origin_utc": epoch.origin,
            "target_timestamp_utc": epoch.target,
            "horizon_hours": 1,
            "model_id": "ML03",
            "input_policy": "baseline",
            "target_policy": "baseline",
            "prediction": float(i),
            "prediction_available": True,
            "native_prediction_available": True,
            "prediction_status": "native",
            "clipped": False,
            "fallback_used": False,
            "fallback_id": None,
            "model_bundle_sha256": "a" * 64,
            "freeze_sha256": "b" * 64,
            "B05": float(i) / 2,
            "B05_native": float(i) / 2,
            "B05_fallback_code": 0,
            "actual": 9999,
            "target_available": False,
        }
        for i in range(1, 264)
    ]


def quantile_rows(epoch):
    return [
        {
            "zone_id": i,
            "origin_utc": epoch.origin,
            "target_timestamp_utc": epoch.target,
            "raw_q10": -1.0,
            "raw_q50": 2.0,
            "raw_q90": 1.0,
            "constrained_q10": 0.0,
            "constrained_q50": 2.0,
            "constrained_q90": 1.0,
            "final_q10": 0.0,
            "final_q50": 1.0,
            "final_q90": 2.0,
            "interval_available": True,
            "raw_crossing": True,
            "raw_crossing_magnitude": 1.0,
        }
        for i in range(1, 264)
    ]


def test_outcome_mutation_and_adversarial_forecasts(context):
    reference, epoch, _, _ = context
    rows = point_rows(epoch)
    first = points(rows, epoch, "ML03", reference.provenance)
    for row in rows:
        row["actual"] = -100000
        row["target_available"] = True
    assert points(rows, epoch, "ML03", reference.provenance) == first
    rows[0]["prediction_available"] = False
    assert points(rows, epoch, "ML03", reference.provenance).values[0] is None
    for mutate in [
        lambda r: r.pop(),
        lambda r: r[0].update(zone_id=2),
        lambda r: r[0].update(horizon_hours=3),
        lambda r: r[0].update(target_timestamp_utc=epoch.origin),
        lambda r: r[0].update(model_id="ML02"),
        lambda r: r[0].update(input_policy="r3"),
        lambda r: r[0].update(prediction=-1.0),
    ]:
        rows = point_rows(epoch)
        mutate(rows)
        with pytest.raises(ValueError):
            points(rows, epoch, "ML03", reference.provenance)
    rows = point_rows(epoch)
    rows[0]["B05"] = float("nan")
    assert points(rows, epoch, "B05", reference.provenance).values[0] is None


def test_complete_quantile_validation(context):
    reference, epoch, _, _ = context
    rows = quantile_rows(epoch)
    result = quantiles(rows, epoch, reference.provenance)
    assert [result[f"U01-q{q}"].values[0] for q in (10, 50, 90)] == [0, 1, 2]
    for mutate in [
        lambda r: r[0].update(final_q50=3.0),
        lambda r: r[0].update(raw_crossing=False),
        lambda r: r[0].update(raw_crossing_magnitude=0.0),
        lambda r: r[0].update(interval_available=False),
        lambda r: r[0].update(raw_q10=float("nan")),
    ]:
        rows = quantile_rows(epoch)
        mutate(rows)
        with pytest.raises(ValueError):
            quantiles(rows, epoch, reference.provenance)
    rows = quantile_rows(epoch)
    rows[0].update(raw_q10=float("nan"), interval_available=False)
    assert quantiles(rows, epoch, reference.provenance)["U01-q50"].values[0] is None


def test_real_duckdb_projection_statistics_and_masks(context, tmp_path):
    reference, epoch, _, _ = context
    artifacts = []
    for name, rows in [
        ("ml", point_rows(epoch)),
        ("stat", point_rows(epoch)),
        ("quantile", quantile_rows(epoch)),
    ]:
        path = tmp_path / (name + ".parquet")
        pq.write_table(pa.Table.from_pylist(rows), path)
        artifacts.append(Artifact(path, file_digest(path), epoch.version))
    stats = tmp_path / "stats.npz"
    np.savez(stats, zones=np.arange(1, 264), zone_mean=np.zeros(263))
    artifact = Artifact(stats, file_digest(stats), epoch.version)
    assert saved_reference(artifact, epoch.version).problem.capacity == 0
    with pytest.raises(ValueError):
        saved_reference(replace(artifact, version="full-2025"), epoch.version)
    with pytest.raises(ValueError):
        replace(artifact, sha256="0" * 64).verify()
    np.savez(stats, zones=np.array([1]), zone_mean=np.zeros(263))
    with pytest.raises(ValueError):
        saved_reference(replace(artifact, sha256=file_digest(stats)), epoch.version)
    observation_path = tmp_path / "observations.parquet"
    observed = [
        {
            "zone_id": i,
            "timestamp_utc": epoch.target,
            "pickup_count": 0,
            "target_available": True,
            "source_coverage_available": True,
            "dst_ambiguous": False,
        }
        for i in range(1, 264)
    ]
    pq.write_table(pa.Table.from_pylist(observed), observation_path)
    observations = Artifact(observation_path, file_digest(observation_path), epoch.version)
    with connection(tmp_path / "spill") as con:
        forecasts = read_forecasts(con, epoch, *artifacts)
        assert forecasts["ML03"].values[0] == 1
        assert read_outcome(con, epoch, observations).values == (0,) * 263
        with pytest.raises(ValueError):
            read_forecasts(con, epoch, replace(artifacts[0], version="full-2025"), *artifacts[1:])
        with pytest.raises(ValueError):
            read_outcome(con, replace(epoch, origin=epoch.target), observations)
    observed[0]["target_available"] = False
    pq.write_table(pa.Table.from_pylist(observed), observation_path)
    with connection(tmp_path / "spill") as con, pytest.raises(ValueError):
        read_outcome(con, epoch, observations)
    assert list((tmp_path / "spill").iterdir()) == []


def test_dst_and_outcome_contract(context):
    reference, epoch, _, outcome = context
    with pytest.raises(ValueError):
        replace(outcome, values=(0,) * 263, coverage=(False,) * 263)
    with pytest.raises(ValueError):
        replace(outcome, values=(None,) * 263, coverage=(1,) * 263)
    with pytest.raises(ValueError):
        replace(outcome, values=(None,))
    with pytest.raises(ValueError):
        replace(outcome, values=(-1,) * 263)
    import pandas as pd

    for stamp in ("2025-11-02T05:00Z", "2025-11-02T06:00Z"):
        target = pd.Timestamp(stamp)
        dst = Epoch((target - pd.Timedelta(hours=1)).to_pydatetime(), epoch.version)
        missing = Outcome(dst, (None,) * 263, (True,) * 263, (True,) * 263, reference.provenance)
        assert all(v is None for v in missing.values)
