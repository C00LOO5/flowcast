import numpy as np
import pytest
from test_ml_data import small_data

from flowcast.forecasting.trees import TreeConfig, fit_tree, load_tree


@pytest.mark.parametrize("family", ["ML02", "ML03"])
@pytest.mark.parametrize("candidate", ["T1", "T2", "T3"])
def test_native_objective_candidates_missing_categories_roundtrip(family, candidate, tmp_path):
    data, _, _ = small_data(feature_set="F03")
    model = fit_tree(data, TreeConfig(family, candidate), mode="pilot", iterations=3)
    prediction = model.predict(data.features)
    assert prediction.prediction_available.all() and not prediction.fallback_used.any()
    assert "[learning_rate: 0.05]" in model.fitting["native_defaults_before_first_update"]
    assert model.fitting["parameters"]["zero_as_missing"] is False
    if family == "ML03":
        assert (prediction.raw_prediction >= 0).all()
    path = tmp_path / "model"
    manifest = model.save(path, data.features)
    assert manifest["roundtrip"]["max_absolute_difference"] == 0
    loaded = load_tree(path)
    np.testing.assert_allclose(prediction.prediction, loaded.predict(data.features).prediction)
    unknown = data.features.copy()
    unknown["borough"] = "unseen"
    assert loaded.predict(unknown).attrs["unknown_categories"]["borough"] == len(unknown)
    with pytest.raises(FileExistsError):
        model.save(path, data.features)


def test_fixed_iterations_and_configuration_guards():
    data, _, _ = small_data(feature_set="F03")
    for args in [{"model_id": "XGBoost"}, {"candidate": "T4"}, {"horizon": 2}]:
        with pytest.raises(ValueError):
            TreeConfig(**args)
    for kwargs in [
        {},
        {"mode": "unknown"},
        {"mode": "pilot", "iterations": 101},
        {"mode": "development", "iterations": 5},
        {"mode": "development"},
    ]:
        with pytest.raises(ValueError):
            fit_tree(data, **kwargs)
    evidence = {"model_id": "ML02", "candidate": "T1", "best_iterations": {"D1": 2, "D2": 3}}
    with pytest.raises(ValueError, match="median"):
        fit_tree(data, iterations=2, selection=evidence)
    model = fit_tree(data, iterations=3, selection=evidence)
    assert model.fitting["selection_evidence"] == evidence
    with pytest.raises(ValueError, match="evidence"):
        fit_tree(data, iterations=3, selection={**evidence, "candidate": "T3"})
    f = data.features.copy()
    f["horizon_hours"] = 3
    with pytest.raises(ValueError, match="horizon"):
        model.predict(f)
    data.metadata["role"] = "evaluation"
    with pytest.raises(ValueError):
        fit_tree(data, mode="pilot", iterations=1)


def test_development_uses_declared_fold_support_and_failure_status(monkeypatch):
    training, _, _ = small_data(feature_set="F03")
    validation, _, _ = small_data("evaluation", feature_set="F03")
    for d in (training, validation):
        d.metadata["fold"] = "D1"
    mask = validation.labels.target_available.to_numpy()
    with pytest.raises(ValueError, match="support"):
        fit_tree(training, mode="development", validation=validation)
    model = fit_tree(
        training,
        mode="development",
        validation=validation,
        validation_support={"id": "synthetic-common", "mask": mask},
    )
    assert model.fitting["validation_support"]["sample_count"] == len(validation.features)
    assert model.fitting["validation_history"][0]["mae"] >= 0
    assert model.fitting["selected_iteration"] >= 1
    monkeypatch.setattr(
        model.booster, "predict", lambda *a, **k: np.full(len(validation.features), np.inf)
    )
    result = model.predict(validation.features)
    assert (result.prediction_status == "failed").all() and result.prediction.isna().all()
    import lightgbm as lgb

    def broken(*args, **kwargs):
        raise lgb.basic.LightGBMError("synthetic failure")

    monkeypatch.setattr(model.booster, "predict", broken)
    assert (model.predict(validation.features).failure_code == "estimator_exception").all()
