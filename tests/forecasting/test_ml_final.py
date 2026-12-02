"""Synthetic end-to-end publication and inference checks; no benchmark fits."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_data_protocol import frame_for
from test_ml_data import small_data

from flowcast.cli import main
from flowcast.forecasting.data import SCHEMA
from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.features import build_features
from flowcast.forecasting.ml_data import dataset_batches
from flowcast.forecasting.ml_final import (
    point_records,
    publish_freeze,
    publish_validation,
    rank_models,
)
from flowcast.forecasting.ml_inference import (
    LoadedModel,
    frozen_model,
    history_from_parquet,
    inference_features,
    load_freeze,
    load_model,
    predict,
    predict_quantiles,
    read_publication,
    utc_hour,
)
from flowcast.forecasting.ml_reference import publish_validation_references
from flowcast.forecasting.quantiles import QuantileConfig, fit_quantile
from flowcast.forecasting.ridge import RidgeConfig, fit_ridge
from flowcast.forecasting.trees import TreeConfig, fit_tree
from flowcast.preprocessing.storage import file_digest


def completion(path):
    write_json(
        path / "manifest.json",
        {
            "artifact_hashes": {
                p.name: file_digest(p) for p in path.iterdir() if p.name != "manifest.json"
            }
        },
    )


@pytest.fixture
def experiment(monkeypatch, tmp_path):
    """Fifteen tiny serialization fits, three zones/80 hours, not experimental data."""
    import flowcast.forecasting.ml_final as final
    import flowcast.forecasting.ml_inference as inference

    monkeypatch.setattr(inference, "validate_reference", lambda p: [1, 2, 3])
    _, panel, fold = small_data(feature_set="F03")
    fold = replace(fold, name="A")
    root = tmp_path
    ref = root / "zones.csv"
    panel.geography.rename_axis("LocationID").to_csv(ref)
    provenance = {
        "publications": [{"reference_resolved": str(ref), "reference_sha256": file_digest(ref)}]
    }
    panel.provenance = provenance
    publish_validation_references(panel, fold, root)
    records, quantiles = [], []
    inherited = {
        "model_id": "ML02",
        "candidate": "T1",
        "best_iterations": {"D1": 2, "D2": 2},
        "fixed_iterations": 2,
    }
    for h in (1, 3, 6, 24):
        training = next(dataset_batches(panel, fold, "training", h, "F03"))
        evaluation = next(dataset_batches(panel, fold, "evaluation", h, "F03"))
        for model_id in ("ML01", "ML02", "ML03"):
            if model_id == "ML01":
                model = fit_ridge(training, RidgeConfig(horizon=h))
            else:
                model = fit_tree(
                    training, TreeConfig(model_id, "T1", h), mode="pilot", iterations=2
                )
            path = root / f"fits/{model_id}-h{h:02}"
            model.save(path / "model", evaluation.features)
            model.predict(evaluation.features).to_parquet(path / "predictions.parquet", index=False)
            records.append(
                {
                    "task": {
                        "model_id": model_id,
                        "horizon": h,
                        "feature_set": "F03",
                        "iterations": None if model_id == "ML01" else 2,
                    },
                    "artifact_path": str(path),
                    "result": {
                        "model_manifest_sha256": file_digest(path / "model/manifest.json"),
                        "selected_iteration": 2,
                        "input_provenance": provenance,
                    },
                }
            )
        if h == 1:
            for alpha in (0.1, 0.5, 0.9):
                model = fit_quantile(training, QuantileConfig(alpha, "T1"), inherited)
                path = root / f"fits/U01-q{int(alpha * 100):02}"
                model.save(path / "model", evaluation.features)
                quantiles.append(
                    {
                        "task": {"model_id": "U01", "horizon": 1, "alpha": alpha, "iterations": 2},
                        "artifact_path": str(path),
                        "result": {"selected_iteration": 2},
                    }
                )
    for name in (
        "development-selection-v1",
        "ablation-selection-v1",
        "uncertainty-validation-v1",
        "interpretability-validation-v1",
    ):
        path = root / name
        path.mkdir()
        write_json(
            path / "selection.json",
            {"feature_set": "F03"} if name.startswith("ablation") else inherited,
        )
        completion(path)
    write_json(root / "fit-ledger.json", {"synthetic_test_only": True})
    monkeypatch.setattr(final, "point_records", lambda r: records)
    monkeypatch.setattr(final, "verified_records", lambda r, p: quantiles)
    return root, records, panel, ref


def test_final_validation_freeze_and_cli_inference(experiment):
    root, records, panel, reference = experiment
    selection = publish_validation(root)
    assert selection["preselected_statistical_comparator"] == "B05"
    assert selection["ml_winner"] in ("ML01", "ML02", "ML03")
    metrics = pd.read_parquet(root / "final-validation-v1/metrics.parquet")
    assert set(metrics["mode"]) == {"native_common", "final_common", "native_own", "final_own"}
    assert rank_models(metrics.assign(value=1))["overall_winner"] == "B00"
    with pytest.raises(ValueError):
        rank_models(metrics.assign(value=np.nan))
    with pytest.raises(ValueError):
        rank_models(metrics[metrics.model_id != "ML01"])
    digest = publish_freeze(root)
    freeze = root / "experiment-freeze-v1"
    assert file_digest(freeze / "configuration.json") == digest
    config, scope = load_freeze(freeze)
    assert len(config["models"]) == 15 and scope == root
    assert main(["ml-validate", "--freeze", str(freeze), "--reference", str(reference)]) == 0
    frozen = frozen_model(config, root, "ML01-h01", reference)
    with pytest.raises(ValueError, match="selection unavailable"):
        inference_features(frozen, panel, panel.times[-2], issued_at=panel.times[-1])
    loaded = load_model(root / config["models"]["ML01-h01"]["path"], reference)
    features = inference_features(loaded, panel, panel.times[-2], issued_at=panel.times[-1])
    expected = build_features(panel, panel.times[-2:-1], 1, "F03")
    pd.testing.assert_frame_equal(features, expected)
    panel.values[-1] = 100000
    pd.testing.assert_frame_equal(
        features, inference_features(loaded, panel, panel.times[-2], issued_at=panel.times[-1])
    )
    assert predict(loaded, features).prediction_available.all()
    wrong_horizon = features.copy()
    wrong_horizon["horizon_hours"] = 3
    wrong_horizon["target_timestamp_utc"] = wrong_horizon.origin_utc + pd.Timedelta(hours=3)
    with pytest.raises(ValueError):
        predict(loaded, wrong_horizon)
    with pytest.raises(ValueError, match="unavailable"):
        inference_features(loaded, panel, panel.times[-2], issued_at=panel.times[-2])
    with pytest.raises(ValueError, match="context"):
        inference_features(
            loaded,
            replace(panel, times=panel.times[1:]),
            panel.times[-2],
            issued_at=panel.times[-1],
        )
    with pytest.raises(ValueError, match="geographical"):
        inference_features(
            loaded,
            replace(panel, zones=np.array([1, 2, 4])),
            panel.times[-2],
            issued_at=panel.times[-1],
        )
    with pytest.raises(ValueError):
        predict(loaded, features[features.columns[::-1]])
    history = root / "history.parquet"
    pq.write_table(
        pa.Table.from_pandas(frame_for(panel.times, panel.zones), schema=pa.schema(SCHEMA)), history
    )
    assert len(history_from_parquet(history, reference, panel.times[-2]).times) == 79
    # CLI uses the real logical selection cutoff; synthetic timestamps advance only issuance.
    for model in ("ML01", "U01"):
        assert (
            main(
                [
                    "ml-predict",
                    "--freeze",
                    str(freeze),
                    "--reference",
                    str(reference),
                    "--history",
                    str(history),
                    "--model",
                    model,
                    "--horizon",
                    "1",
                    "--origin",
                    str(panel.times[-2]),
                    "--issued-at",
                    "2025-11-01T04:00Z",
                    "--destination",
                    str(root / f"prediction-{model}"),
                ]
            )
            == 0
        )
        read_publication(root / f"prediction-{model}")
    assert (
        main(
            [
                "ml-predict",
                "--freeze",
                str(freeze),
                "--model",
                "ML01",
                "--horizon",
                "1",
                "--history",
                str(history),
                "--origin",
                str(panel.times[-2]),
                "--issued-at",
                str(panel.times[-1]),
                "--destination",
                str(root / "forbidden"),
            ]
        )
        == 1
    )
    bad = dict(config["models"]["ML01-h01"])
    config["models"]["ML01-h01"]["configuration"] = {}
    with pytest.raises(ValueError, match="identity"):
        frozen_model(config, root, "ML01-h01", reference)
    config["models"]["ML01-h01"] = bad
    original_config = (freeze / "configuration.json").read_bytes()
    original_manifest = (freeze / "manifest.json").read_bytes()
    for kind in ("registry", "version", "dependency", "path"):
        changed = json.loads(original_config)
        if kind == "registry":
            changed["models"].pop("ML01-h01")
        elif kind == "version":
            changed["version"] = "unsupported"
        elif kind == "dependency":
            changed["lockfile_sha256"] = "incorrect"
        else:
            changed["models"]["ML01-h01"]["path"] = "../outside"
        write_json(freeze / "configuration.json", changed)
        manifest = json.loads(original_manifest)
        manifest["artifact_hashes"]["configuration.json"] = file_digest(
            freeze / "configuration.json"
        )
        write_json(freeze / "manifest.json", manifest)
        with pytest.raises(ValueError):
            load_freeze(freeze)
    (freeze / "configuration.json").write_bytes(original_config)
    (freeze / "manifest.json").write_bytes(original_manifest)
    (root / bad["path"] / "ridge.npz").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="digest"):
        frozen_model(config, root, "ML01-h01", reference)


def test_registry_and_artifact_rejections(monkeypatch, tmp_path):
    import flowcast.forecasting.ml_final as final

    path = tmp_path / "ablation-selection-v1"
    path.mkdir()
    write_json(path / "selection.json", {"feature_set": "F03"})
    completion(path)
    records = [
        {"task": {"model_id": m, "horizon": h, "feature_set": "F03"}}
        for m in ("ML01", "ML02", "ML03")
        for h in (1, 3, 6, 24)
    ]
    monkeypatch.setattr(final, "verified_records", lambda r, p: [] if p == "ablation" else records)
    assert len(point_records(tmp_path)) == 12
    records[-1]["task"]["feature_set"] = "F04"
    with pytest.raises(ValueError):
        point_records(tmp_path)
    records.pop()
    with pytest.raises(ValueError):
        point_records(tmp_path)
    for value in ("2025-01-01", "2025-01-01T01:01Z"):
        with pytest.raises(ValueError):
            utc_hour(value)
    (path / "selection.json").write_text("corruption")
    with pytest.raises(ValueError):
        read_publication(path)


def test_inference_quantile_failures_and_rearrangement():
    from flowcast.forecasting.ml_common import predictions

    data, _, _ = small_data()
    frame = data.features.iloc[:2]
    models = []
    for alpha, raw in [(0.1, [5, 1]), (0.5, [-2, np.inf]), (0.9, [3, 5])]:
        estimator = SimpleNamespace(
            config=SimpleNamespace(alpha=alpha),
            predict=lambda f, values=raw: predictions(f, values),
        )
        models.append(LoadedModel(estimator, {"model_id": "U01"}, "synthetic", None, "ref"))
    rows, intervals = predict_quantiles(models, frame)
    assert rows.prediction.iloc[[0, 2, 4]].tolist() == [0, 3, 5]
    assert not rows.prediction_available.iloc[[1, 3, 5]].any()
    assert rows.native_prediction_available.iloc[[1, 5]].all()
    assert rows.prediction.iloc[[1, 3, 5]].isna().all()
    assert intervals.raw_crossing.tolist() == [True, False]
    assert intervals.lower.iloc[0] == 0 and intervals.upper.iloc[0] == 5
    with pytest.raises(ValueError):
        predict_quantiles(models[:2], frame)


def test_history_schema_dst_and_relocation_rejections(experiment):
    root, records, panel, reference = experiment
    path = root / "history-dst.parquet"
    times = pd.date_range("2025-11-02T04:00Z", periods=4, freq="h")
    pq.write_table(
        pa.Table.from_pandas(frame_for(times, panel.zones), schema=pa.schema(SCHEMA)), path
    )
    # First ambiguous occurrence is still unavailable even when the future occurrence is not read.
    history = history_from_parquet(path, reference, times[1])
    assert not history.available[-1].any() and history.ambiguous[-1].all()
    bad = root / "wrong-reference.csv"
    bad.write_text("different")
    with pytest.raises(ValueError, match="digest"):
        load_model(Path(records[0]["artifact_path"]) / "model", bad)
    pd.DataFrame({"bad": [1]}).to_parquet(path)
    with pytest.raises(ValueError, match="schema"):
        history_from_parquet(path, reference, times[-1])
