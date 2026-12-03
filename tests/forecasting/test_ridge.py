import json

import numpy as np
import pytest
from test_ml_data import small_data

from flowcast.forecasting.ml_common import Transform, predictions, verify_roundtrip
from flowcast.forecasting.ridge import RidgeConfig, fit_ridge, load_ridge


@pytest.mark.parametrize("alpha", [1, 100, 10000])
def test_ridge_sparse_fit_roundtrip_and_training_scope(alpha, tmp_path):
    data, _, _ = small_data(feature_set="F03")
    model = fit_ridge(data, RidgeConfig(alpha=alpha))
    result = model.predict(data.features)
    assert result.prediction_available.all() and not result.fallback_used.any()
    assert model.fitting["iterations"][0] < 2000
    assert model.fitting["matrix_shape"][1] > len(data.features.columns)
    path = tmp_path / "ridge"
    manifest = model.save(path, data.features)
    restored = load_ridge(path)
    assert manifest["roundtrip"]["max_absolute_difference"] == 0
    np.testing.assert_allclose(result.prediction, restored.predict(data.features).prediction)
    before = model.transform.means.copy()
    altered = data.features.copy()
    altered["lag_origin_0"] = np.float32(999999)
    model.predict(altered)
    assert model.transform.means == before
    data.metadata["role"] = "evaluation"
    with pytest.raises(ValueError):
        fit_ridge(data)


def test_missing_imputation_unknown_category_clipping_failures(tmp_path):
    data, _, _ = small_data(feature_set="F03")
    data.features["lag_origin_1"] = np.float32(np.nan)
    model = fit_ridge(data)
    assert 0 in model.transform.medians
    f = data.features.copy()
    f["borough"] = "unseen"
    result = model.predict(f)
    assert result.attrs["unknown_categories"]["borough"] == len(f)
    assert result.prediction_available.all()
    model.coef[:] = 0
    model.intercept = -2
    assert model.predict(f).clipped.all() and (model.predict(f).prediction == 0).all()
    model.intercept = np.inf
    bad = model.predict(f)
    assert (bad.prediction_status == "failed").all() and bad.prediction.isna().all()
    assert (bad.failure_code == "nonfinite_output").all()
    with pytest.raises(ValueError, match="round-trip"):
        verify_roundtrip(bad, bad)
    with pytest.raises(ValueError, match="shape"):
        predictions(f, np.zeros(2))
    f["zone_id"] = 264
    with pytest.raises(ValueError, match="reference"):
        model.predict(f)


def test_configuration_and_input_rejections(tmp_path, monkeypatch):
    for args in [{"alpha": 3}, {"horizon": 2}, {"max_iter": 1}]:
        with pytest.raises(ValueError):
            RidgeConfig(**args)
    data, _, _ = small_data(feature_set="F01")
    with pytest.raises(ValueError, match="iteration mode"):
        fit_ridge(data, RidgeConfig(max_iter=200))
    model = fit_ridge(data, RidgeConfig(max_iter=200), pilot=True)
    f = data.features.copy()
    f["horizon_hours"] = 3
    with pytest.raises(ValueError, match="horizon"):
        model.predict(f)
    f = data.features.copy()
    f["hour_sin"] = np.float32(np.inf)
    with pytest.raises(ValueError, match="Infinite"):
        model.predict(f)
    f = data.features.copy()
    f["target_timestamp_utc"] += __import__("pandas").Timedelta(hours=1)
    with pytest.raises(ValueError, match="horizon"):
        model.predict(f)
    path = tmp_path / "bundle"
    model.save(path, data.features)
    (path / "ridge.npz").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="digest"):
        load_ridge(path)
    m = json.loads((path / "manifest.json").read_text())
    m["versions"]["numpy"] = "wrong"
    (path / "manifest.json").write_text(json.dumps(m))
    with pytest.raises(ValueError, match="dependency"):
        load_ridge(path)
    with pytest.raises(FileExistsError):
        model.save(path, data.features)
    monkeypatch.setattr("flowcast.forecasting.ridge.Ridge.fit", lambda *a: None)
    # Production catches no exception as success; an unusable fitted estimator cannot publish.
    with pytest.raises(AttributeError):
        fit_ridge(data)


def test_tree_codes_are_explicit_not_numeric_zone_measurements():
    data, _, _ = small_data(feature_set="F05")
    transform = Transform.fit(data)
    x = transform.tree_matrix(data.features)
    assert x.zone_id.dtype == np.int32 and set(x.zone_id) == {0, 1, 2}
    assert x.seasonal_lag_168.isna().all()
    altered = data.features.copy()
    altered["rolling_mean_3"] = np.float32(np.inf)
    with pytest.raises(ValueError, match="Infinite"):
        transform.tree_matrix(altered)
