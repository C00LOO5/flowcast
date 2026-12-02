import json
from copy import deepcopy

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from test_backtesting import synthetic_panel

from flowcast.cli import main
from flowcast.config import PROJECT_ROOT
from flowcast.forecasting import artifacts
from flowcast.forecasting.analysis import select_model
from flowcast.forecasting.artifacts import publish_benchmark, read_configuration, verify_publication
from flowcast.forecasting.protocol import BOUNDS
from flowcast.forecasting.settings import (
    ALPHAS,
    HORIZONS,
    MODELS,
    PROTOCOL_VERSION,
    ForecastSettings,
)
from flowcast.preprocessing.storage import file_digest


@pytest.fixture
def frozen(tmp_path):
    root = tmp_path / "selection"
    root.mkdir()
    metric = pd.DataFrame({"model_id": MODELS, "value": range(7)}).assign(
        split="validation",
        horizon_hours=1,
        input_policy="baseline",
        aggregation="pooled",
        scoring_mode="fallback_assisted",
        support_id="all_models",
        metric="mae",
    )
    metric.to_csv(root / "metrics.csv", index=False)
    c = {
        "protocol_version": PROTOCOL_VERSION,
        "specification_version": "0.1",
        "models": list(MODELS),
        "horizons": list(HORIZONS),
        "final_refit": False,
        "target_policy": "baseline",
        "input_policies": ["baseline", "r3"],
        "mase_lag_hours": 168,
        "selection_metric": "pooled_common_fallback_assisted_validation_mae_h1",
        "bounds": {k: [str(t) for t in v] for k, v in BOUNDS.items()},
        "selected_alpha": 0.1,
        "alpha_selection": {
            "candidates": [{"alpha": a, "mae": i, "sample_count": 10} for i, a in enumerate(ALPHAS)]
        },
        "selected_model": select_model(metric),
        "data_manifest_sha256": "synthetic",
        "validation_consumed_hashes": {},
        "source_hashes": {
            p.relative_to(PROJECT_ROOT).as_posix(): file_digest(p)
            for p in (PROJECT_ROOT / "src/flowcast/forecasting").glob("*.py")
        },
    }
    path = root / "frozen-configuration.json"
    path.write_text(json.dumps(c))
    (root / "execution.json").write_text(
        json.dumps({"frozen_configuration_sha256": file_digest(path)})
    )
    return path


@pytest.fixture
def panels(monkeypatch):
    baseline = synthetic_panel(end="2025-11-03T08:00Z")
    missing = baseline.local == pd.Timestamp("2025-11-02T01:00")
    baseline.values[missing] = np.nan
    baseline.available = np.isfinite(baseline.values)
    baseline.coverage = np.ones_like(baseline.available)
    baseline.ambiguous = np.repeat(missing[:, None], 3, axis=1)
    baseline.provenance = {
        "manifest_sha256": "synthetic",
        "preprocessing": {},
        "consumed_hashes": {},
    }
    baseline.geography = pd.DataFrame(
        {"Zone": ["A", "B", "C"], "Borough": ["X"] * 3}, index=[1, 2, 3]
    )
    r3 = deepcopy(baseline)
    r3.policy = "r3"
    r3.values *= 0.9
    monkeypatch.setattr(
        artifacts,
        "load_panel",
        lambda settings, policy="baseline", through_month=12: (
            baseline if policy == "baseline" else r3
        ),
    )
    return baseline, r3


def test_synthetic_publication_cli_readback_and_integrity(frozen, panels, tmp_path):
    settings = ForecastSettings(dataset=tmp_path / "input")
    output = tmp_path / "benchmark"
    assert (
        main(
            [
                "forecast",
                "--configuration",
                str(frozen),
                "--dataset",
                str(settings.dataset),
                "--destination",
                str(output),
            ]
        )
        == 0
    )
    verified = verify_publication(output)
    assert verified["prediction_rows"] > 0
    paths = sorted((output / "evaluation/test/baseline").glob("h01-*.parquet"))
    frame = pd.read_parquet(paths[3])
    assert frame["fallback_used"].any()
    assert frame["target_timestamp_utc"].dt.tz is not None
    assert (frame.target_timestamp_utc - frame.origin_utc == pd.Timedelta(hours=1)).all()
    assert frame.actual.isna().any()
    assert frame.loc[frame.actual.isna(), "signed_error"].isna().all()
    assert frame.loc[frame.fallback_used, "fallback_id"].isin(["B05", "B01"]).all()
    assert frame.loc[frame.history_timestamp_utc.notna(), "history_age_hours"].ge(0).all()
    with pytest.raises(FileExistsError):
        publish_benchmark(settings, frozen, output)
    with pytest.raises(ValueError, match="separate"):
        publish_benchmark(settings, frozen, settings.dataset / "child")
    with pytest.raises(ValueError):
        publish_benchmark(settings, frozen, tmp_path / "bad", "training")
    manifest_path = output / "manifest.json"
    m = json.loads(manifest_path.read_text())
    m["schema_version"] = 2
    manifest_path.write_text(json.dumps(m))
    with pytest.raises(ValueError, match="Unsupported"):
        verify_publication(output)
    m["schema_version"] = 1
    manifest_path.write_text(json.dumps(m))
    removed = next(iter(m["row_counts"]))
    original_rows = m["row_counts"].pop(removed)
    manifest_path.write_text(json.dumps(m))
    with pytest.raises(ValueError, match="scope"):
        verify_publication(output)
    m["row_counts"][removed] = original_rows + 1
    manifest_path.write_text(json.dumps(m))
    with pytest.raises(ValueError, match="schema/count"):
        verify_publication(output)
    m["row_counts"][removed] = original_rows
    manifest_path.write_text(json.dumps(m))
    execution_path = output / "execution-start.json"
    original = execution_path.read_bytes()
    execution_path.write_bytes(original + b" ")
    with pytest.raises(ValueError, match="digest"):
        verify_publication(output)
    execution_path.write_bytes(original)
    (output / "unexpected.txt").write_text("unexpected")
    with pytest.raises(ValueError, match="inventory"):
        verify_publication(output)


@pytest.mark.parametrize("mutation", ["protocol", "alpha", "digest", "model", "source"])
def test_configuration_rejects_tampering(frozen, mutation):
    c = json.loads(frozen.read_text())
    if mutation == "protocol":
        c["horizons"] = [1]
    if mutation == "alpha":
        c["alpha_selection"]["candidates"][0]["mae"] = np.nan
    if mutation == "model":
        c["selected_model"] = "B06"
    if mutation == "source":
        c["source_hashes"]["../outside.py"] = "bad"
    if mutation == "digest":
        c["note"] = "changed"
    frozen.write_text(json.dumps(c))
    if mutation != "digest":
        (frozen.parent / "execution.json").write_text(
            json.dumps({"frozen_configuration_sha256": file_digest(frozen)})
        )
    with pytest.raises(ValueError):
        read_configuration(frozen)


def test_failures_leave_incomplete_publication(frozen, panels, tmp_path, monkeypatch):
    original = artifacts.paired_results

    def failed(*args):
        left, right, shared, table, count = original(*args)
        left.failed[0, 0] = True
        left.native[0, 0] = np.nan
        left.final[0, 0] = np.nan
        left.exceptions["0/0"] = "RuntimeError"
        return left, right, shared, table, count

    monkeypatch.setattr(artifacts, "paired_results", failed)
    output = tmp_path / "incomplete"
    with pytest.raises(ValueError, match="Model failures"):
        publish_benchmark(ForecastSettings(dataset=tmp_path / "input"), frozen, output)
    assert not (output / "manifest.json").exists()
    assert (output / "execution-start.json").exists()
    p = pq.read_table(output / "predictions/test/baseline/h01-B00.parquet").to_pandas()
    assert p.iloc[0].prediction_status == "failed" and p.iloc[0].failure_code == "RuntimeError"


def test_dataset_identity_failure(frozen, panels, tmp_path):
    panels[0].provenance["manifest_sha256"] = "changed"
    with pytest.raises(ValueError, match="dataset identity"):
        publish_benchmark(
            ForecastSettings(dataset=tmp_path / "input"), frozen, tmp_path / "bad-input"
        )
