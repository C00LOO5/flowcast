"""Frozen full-year execution boundaries and bounded encoding equivalence."""

import copy
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from test_ml_data import small_data

from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.ml_common import Transform
from flowcast.forecasting.ml_stage_c_data import cache_paths, materialize
from flowcast.forecasting.ml_stage_c_ledger import RefitLedger, tasks
from flowcast.forecasting.ml_stage_c_ridge import fit_bounded_ridge, matrix
from flowcast.forecasting.ridge import RidgeConfig, fit_ridge


def test_bounded_ridge_exact_matrix_and_matching_fit():
    data, _, _ = small_data(feature_set="F04")
    transform = Transform.fit(data)
    np.testing.assert_array_equal(
        matrix(transform, data.features, 7).toarray(),
        transform.ridge_matrix(data.features).toarray(),
    )
    config = RidgeConfig(alpha=10000)
    original, bounded = fit_ridge(data, config), fit_bounded_ridge(data, config)
    np.testing.assert_allclose(original.coef, bounded.coef, rtol=1e-10, atol=1e-10)
    np.testing.assert_allclose(
        original.predict(data.features).raw_prediction,
        bounded.predict(data.features).raw_prediction,
        rtol=1e-10,
        atol=1e-10,
    )
    with pytest.raises(ValueError):
        fit_bounded_ridge(data, RidgeConfig(horizon=3))


def test_new_cache_preserves_missing_context_and_shared_features(tmp_path):
    data, panel, fold = small_data(feature_set="F04")
    panel.provenance = {
        "publications": [
            {
                "consumed_hashes": {"baseline/2025-01/utc.parquet": "toy"},
                "reference_sha256": "synthetic",
            }
        ]
    }
    paths = cache_paths(
        panel, tmp_path, 1, fold.fit_start, fold.evaluation_end, legacy=tmp_path / "absent"
    )
    cached = materialize(panel, paths, fold, "training", 1)
    pd.testing.assert_frame_equal(data.features, cached.features)
    assert cached.labels.actual.equals(data.labels.actual)
    assert (
        cache_paths(
            panel, tmp_path, 1, fold.fit_start, fold.evaluation_end, legacy=tmp_path / "absent"
        )
        == paths
    )
    changed = replace(panel, values=panel.values.copy())
    changed.values[60:] = 99999
    # Evaluation observations perturb later state, never earlier fitting samples.
    from flowcast.forecasting.features import build_features

    pd.testing.assert_frame_equal(
        build_features(panel, panel.times[:39], 1, "F04"),
        build_features(changed, panel.times[:39], 1, "F04"),
    )


def test_refit_ledger_exact_fifteen_and_frozen_identity(tmp_path, monkeypatch):
    import flowcast.forecasting.ml_stage_c_ledger as fitting

    config = {"models": {}}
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
    monkeypatch.setattr(fitting, "accepted_configuration", lambda: (config, tmp_path))
    earlier = {str(i): {"status": "completed", "task": {"purpose": "point"}} for i in range(37)}
    ledger = RefitLedger(tmp_path / "ledger.json")
    write_json(
        ledger.path,
        {"version": "phase04-fit-ledger-v1", "stage_a_completed": 3, "entries": earlier},
    )
    snapshot = copy.deepcopy(earlier)
    planned = tasks(config)
    assert len(planned) == 15 and sum(t["model_id"] == "ML01" for t in planned) == 4
    altered = {**planned[0], "configuration": {"alpha": 1}}
    with pytest.raises(ValueError):
        ledger.reserve(altered)
    for task in planned:
        ledger.reserve(task)
        ledger.finish(task["id"], {"status": "completed", "wall_seconds": 1})
    assert len(ledger.read()["entries"]) == 52
    assert {k: ledger.read()["entries"][k] for k in snapshot} == snapshot
    with pytest.raises(ValueError):
        ledger.reserve(planned[0])


@pytest.mark.parametrize("family", ["ML01", "ML02", "U01"])
def test_refit_worker_uses_only_training_scope_and_roundtrips(tmp_path, monkeypatch, family):
    import flowcast.forecasting.ml_stage_c_fit as fitting
    from flowcast.forecasting.ml_stage_c_data import cache_paths

    _, panel, fold = small_data(feature_set="F04")
    fold = replace(fold, name="B")
    panel.provenance = {
        "publications": [
            {"consumed_hashes": {"baseline/2025-01/utc.parquet": "toy"}, "reference_sha256": "ref"}
        ]
    }
    inherited = {
        "model_id": "ML02",
        "candidate": "T3",
        "best_iterations": {"D1": 2, "D2": 2},
        "fixed_iterations": 2,
    }
    configurations = {
        "ML01-h01": {"alpha": 10000, "horizon": 1, "max_iter": 2000},
        "ML02-h01": {"model_id": "ML02", "candidate": "T3", "horizon": 1},
        "U01-q50": {"model_id": "U01", "candidate": "T3", "horizon": 1, "alpha": 0.5},
    }
    key = "U01-q50" if family == "U01" else family + "-h01"
    config = {
        "models": {
            key: {
                "configuration": configurations[key],
                "fixed_iterations": None if family == "ML01" else 2,
            }
        },
        "development_selection": {"ML02": inherited},
    }
    task = {
        "id": "toy-" + key,
        "purpose": "refit",
        "key": key,
        "model_id": family,
        "horizon": 1,
        "configuration": configurations[key],
        "iterations": None if family == "ML01" else 2,
        "feature_set": "F04",
        "fold": "B",
    }
    monkeypatch.setattr(fitting, "accepted_freeze", lambda: (config, tmp_path))
    monkeypatch.setattr(fitting, "tasks", lambda c: [task])
    monkeypatch.setattr(
        fitting,
        "panel_for",
        lambda purpose: (
            panel if purpose == "training" else pytest.fail("Evaluation input accessed by fitting")
        ),
    )
    monkeypatch.setattr(fitting, "B", fold)
    monkeypatch.setattr(
        fitting,
        "cache_paths",
        lambda p, r, h, s, e: cache_paths(p, r, h, s, e, legacy=tmp_path / "absent"),
    )
    destination = tmp_path / "execution"
    destination.mkdir()
    result = fitting.execute_refit(task, destination, tmp_path)
    assert result["roundtrip"]["max_absolute_difference"] == 0
    assert result["training_rows"] == 39 * 3
    assert (destination / "model/manifest.json").exists()
