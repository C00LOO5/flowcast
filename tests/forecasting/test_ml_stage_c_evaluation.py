"""Final scoring, typed publications and cross-year state tests on synthetic data."""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from test_features import panel_at

from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.ml_common import predictions
from flowcast.forecasting.ml_data import Fold
from flowcast.forecasting.ml_evaluation import baseline_reference
from flowcast.forecasting.ml_stage_c_contracts import (
    EVALUATION,
    PREDICTION,
    scoring_rows,
    write_rows,
)
from flowcast.forecasting.ml_stage_c_evaluation import evaluate_experiment, score_horizon
from flowcast.forecasting.ml_stage_c_reference import (
    generalization_references,
    reference_frame,
    supports,
)
from flowcast.preprocessing.storage import file_digest


def test_historical_reuse_requires_exact_targets_scales_and_hashes(tmp_path, monkeypatch):
    import flowcast.forecasting.ml_stage_c_reference as controls
    from flowcast.forecasting.metrics import seasonal_scales

    panel = panel_at(start="2025-08-01T04:00Z", hours=3673)
    training = panel.times < pd.Timestamp("2025-09-01T04:00Z")
    scales = seasonal_scales(panel.values[training])
    old = tmp_path / "old"
    (old / "references/A-statistics-v1").mkdir(parents=True)
    np.savez(old / "references/A-statistics-v1/statistics.npz", mase_scales=scales)
    monkeypatch.setattr(controls, "STAGE_B", old)
    frame = reference_frame(
        panel,
        pd.Timestamp("2025-11-01T04:00Z"),
        pd.Timestamp("2026-01-01T05:00Z"),
        1,
        scales,
        np.repeat(">10", 3),
    )
    for i in range(7):
        frame[f"B{i:02}"] = 0.0
        frame[f"B{i:02}_native"] = 0.0
    supports(frame)
    source = tmp_path / "phase03"
    hashes = {}
    for i in range(7):
        name = f"evaluation/test/baseline/h01-B{i:02}.parquet"
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        stored = frame.assign(
            prediction=0.0,
            native_prediction=0.0,
            fallback_used=False,
            fallback_id=None,
            failure_code=None,
        )
        stored.to_parquet(path, index=False)
        hashes[name] = file_digest(path)
    write_json(source / "manifest.json", {"artifact_hashes": hashes})
    ref, meta = controls.historical_reference(
        panel, 1, source=source, expected_hash=file_digest(source / "manifest.json")
    )
    assert len(ref) == len(frame) and meta["statistical_fit_calls"] == 0
    with pytest.raises(ValueError, match="identity"):
        controls.historical_reference(panel, 1, source=source, expected_hash="wrong")
    path = source / "evaluation/test/baseline/h01-B03.parquet"
    stored = pd.read_parquet(path)
    stored.loc[0, "actual"] += 1
    stored.to_parquet(path, index=False)
    hashes["evaluation/test/baseline/h01-B03.parquet"] = file_digest(path)
    write_json(source / "manifest.json", {"artifact_hashes": hashes})
    with pytest.raises(ValueError, match="targets"):
        controls.historical_reference(
            panel, 1, source=source, expected_hash=file_digest(source / "manifest.json")
        )


def test_refit_publication_binds_complete_scope_and_rejects_future_data(tmp_path, monkeypatch):
    import copy

    import flowcast.forecasting.ml_stage_c_evaluation as evaluation
    from flowcast.forecasting.ml_data import source_identity
    from flowcast.forecasting.ml_stage_c_ledger import tasks

    config = {
        "models": {},
        "feature_contract": {"feature_set": "F04"},
        "input_provenance": {"publications": [{"manifest_sha256": "canonical"}]},
    }
    for h in (1, 3, 6, 24):
        for model in ("ML01", "ML02", "ML03"):
            config["models"][f"{model}-h{h:02}"] = {
                "configuration": {"horizon": h},
                "fixed_iterations": None if model == "ML01" else 749,
            }
    for q in (10, 50, 90):
        config["models"][f"U01-q{q:02}"] = {
            "configuration": {"horizon": 1},
            "fixed_iterations": 749,
        }
    models, entries = {}, {}
    scope = {"periods": [f"2025-{m:02}" for m in range(1, 13)], "manifest_sha256": "canonical"}
    for task in tasks(config):
        path = tmp_path / "fits" / task["id"] / "execution"
        (path / "model").mkdir(parents=True)
        write_json(path / "model/manifest.json", {"key": task["key"]})
        digest = file_digest(path / "model/manifest.json")
        result = {"model_manifest_sha256": digest}
        write_json(path / "result.json", result)
        write_json(
            path / "manifest.json",
            {"artifact_hashes": {"result.json": file_digest(path / "result.json")}},
        )
        entries[task["id"]] = {"task": task, "status": "completed", "result": result}
        models[str(path / "model")] = SimpleNamespace(
            digest=digest,
            manifest={
                "configuration": task["configuration"],
                "artifact_hashes": {"transform.json": "transform"},
                "fitting": {
                    "dataset": {
                        "role": "training",
                        "feature_contract": config["feature_contract"],
                        "fit_start": str(evaluation.B.fit_start),
                        "fit_end": str(evaluation.B.fit_end),
                        "input_provenance": {"publications": [copy.deepcopy(scope)]},
                    },
                    "training_engine_source_identity": source_identity(
                        ["src/flowcast/forecasting/ml_stage_c_ridge.py"]
                    ),
                },
            },
        )
    write_json(tmp_path / "fit-ledger.json", {"entries": entries})
    monkeypatch.setattr(evaluation, "STAGE_B", tmp_path)
    monkeypatch.setattr(evaluation, "accepted_freeze", lambda: (config, tmp_path))
    monkeypatch.setattr(evaluation, "load_model", lambda path, ref: models[str(path)])
    output = evaluation.publish_refitted_models(tmp_path)
    assert len(output) == 15 and all(
        not Path(item["path"]).is_absolute() for item in output.values()
    )
    first = next(iter(models.values()))
    first.manifest["fitting"]["dataset"]["input_provenance"]["publications"][0]["periods"].append(
        "2026-01"
    )
    with pytest.raises(ValueError, match="scope"):
        evaluation.publish_refitted_models(tmp_path)


def reference(panel, start, end, h):
    frame = reference_frame(
        panel, start, end, h, np.ones(len(panel.zones)), np.repeat("(0,1]", len(panel.zones))
    )
    for i in range(7):
        frame[f"B{i:02}"] = np.full(len(frame), float(i + 1))
        frame[f"B{i:02}_native"] = frame[f"B{i:02}"]
    return supports(frame)


def test_scoring_common_support_clipping_and_typed_rows(tmp_path):
    panel = panel_at(hours=80)
    panel.values[75, 0] = np.nan
    panel.available[75, 0] = panel.coverage[75, 0] = False
    ref = reference(panel, panel.times[70], panel.times[-1], 1)
    ref.loc[1, "B03_native"] = np.nan
    supports(ref)
    predicted = {
        m: predictions(ref, np.full(len(ref), -1 if m == "ML01" else 1))
        for m in ("ML01", "ML02", "ML03")
    }
    scored = score_horizon(ref, predicted, 1, {"fallback_counts": [0, 0, 0, 1, 0, 0, 0]})
    table = scored["metrics"]
    row = table[
        (table.model_id == "ML01")
        & (table.scoring_mode == "final_common")
        & (table.aggregation == "pooled")
        & (table.metric == "mae")
    ].iloc[0]
    actual = ref.actual.to_numpy(dtype=float, na_value=np.nan)
    assert row.value == np.abs(actual[ref.target_available]).mean()
    clip = scored["clipping"].query("model_id=='ML01' and activity_group=='all'").iloc[0]
    assert (
        clip.raw_negative_count == len(ref)
        and clip.target_available_negative_count == ref.target_available.sum()
    )
    frame = predicted["ML01"].assign(
        model_id="ML01",
        experiment_id="synthetic",
        model_bundle_sha256="toy",
        freeze_sha256="toy",
        input_policy="baseline",
        target_policy="baseline",
        schema_version="phase04-predictions-v1",
        split="generalization",
    )
    write_rows(frame, tmp_path / "prediction.parquet", PREDICTION)
    joined = scoring_rows(frame, ref)
    write_rows(joined, tmp_path / "evaluation.parquet", EVALUATION)
    assert pq.read_schema(tmp_path / "evaluation.parquet").remove_metadata() == EVALUATION
    assert joined.actual.isna().sum() == 1
    predicted["ML02"].loc[0, "prediction_available"] = False
    with pytest.raises(ValueError):
        score_horizon(ref, predicted, 1, {"fallback_counts": [0] * 7})


def test_generalization_reference_replay_matches_control_and_reuses_statistics(tmp_path):
    panel = panel_at(start="2025-12-01T05:00Z", hours=800)
    panel.provenance = {"publications": [{"synthetic": True}]}
    fold = Fold(
        "B",
        panel.times[0],
        pd.Timestamp("2026-01-01T05:00Z"),
        panel.times[-1] + pd.Timedelta(hours=1),
    )
    refs, _ = generalization_references(panel, tmp_path, fold=fold)
    digest = file_digest(tmp_path / "statistics-B-v1/statistics.npz")
    for h in (1, 3, 6, 24):
        expected, _ = baseline_reference(panel, fold, h)
        pd.testing.assert_frame_equal(refs[h][expected.columns], expected)
        assert refs[h].origin_utc.min() == fold.fit_end - pd.Timedelta(hours=1)
    again, _ = generalization_references(panel, tmp_path, fold=fold)
    assert file_digest(tmp_path / "statistics-B-v1/statistics.npz") == digest
    pd.testing.assert_frame_equal(again[1], refs[1])


@pytest.mark.parametrize("experiment", ["A", "B"])
def test_complete_evaluation_publication_without_any_estimator_fit(
    tmp_path, monkeypatch, experiment
):
    import flowcast.forecasting.ml_stage_c_evaluation as evaluation
    from flowcast.forecasting.ml_stage_c_data import cache_paths

    panel = panel_at(
        start="2025-10-30T04:00Z" if experiment == "A" else "2025-12-30T05:00Z", hours=120
    )
    panel.provenance = {
        "publications": [
            {
                "consumed_hashes": {
                    f"baseline/{period}/utc.parquet": "toy"
                    for period in set(panel.local.strftime("%Y-%m"))
                },
                "reference_sha256": "ref",
            }
        ]
    }
    root = tmp_path / experiment
    root.mkdir()
    config = {"models": {}}
    models = {}
    for h in (1, 3, 6, 24):
        for m in ("ML01", "ML02", "ML03"):
            key = f"{m}-h{h:02}"
            models[key] = {"path": key, "manifest_sha256": key, "configuration": {"horizon": h}}
    for q in (10, 50, 90):
        key = f"U01-q{q:02}"
        models[key] = {"path": key, "manifest_sha256": key, "configuration": {"horizon": 1}}

    def fake_model(key):
        key = str(key)
        return SimpleNamespace(
            digest=key,
            manifest={"configuration": models[key]["configuration"]},
            estimator=SimpleNamespace(predict=lambda f: predictions(f, np.ones(len(f)))),
        )

    monkeypatch.setattr(evaluation, "accepted_freeze", lambda: (config, tmp_path))
    monkeypatch.setattr(evaluation, "panel_for", lambda e: panel)
    monkeypatch.setattr(evaluation, "frozen_model", lambda c, r, k, ref: fake_model(k))
    monkeypatch.setattr(evaluation, "load_model", lambda k, ref: fake_model(Path(k).name))
    monkeypatch.setattr(
        evaluation,
        "cache_paths",
        lambda p, r, h, s, e: cache_paths(p, r, h, s, e, legacy=tmp_path / "absent"),
    )
    start = pd.Timestamp("2025-11-01T04:00Z" if experiment == "A" else "2026-01-01T05:00Z")
    refs = {
        h: reference(panel, start, panel.times[-1] + pd.Timedelta(hours=1), h)
        for h in (1, 3, 6, 24)
    }
    meta = {h: {"fallback_counts": [0] * 7} for h in refs}
    monkeypatch.setattr(evaluation, "historical_reference", lambda p, h: (refs[h], meta[h]))
    monkeypatch.setattr(evaluation, "generalization_references", lambda p, r: (refs, meta))
    if experiment == "B":
        path = root / "refitted-models-v1"
        path.mkdir()
        write_json(path / "models.json", {"models": models})
        write_json(
            path / "manifest.json",
            {"artifact_hashes": {"models.json": file_digest(path / "models.json")}},
        )
    destination = evaluate_experiment(experiment, root)
    manifest = json.loads((destination / "manifest.json").read_text())
    assert manifest["primary_model"] == "ML03" and manifest["no_reselection"]
    assert len(manifest["model_hashes"]) == 15
    assert all(
        file_digest(destination / name) == digest
        for name, digest in manifest["artifact_hashes"].items()
    )
    assert (
        pq.read_schema(destination / "evaluation-h01-ML01.parquet").remove_metadata() == EVALUATION
    )
