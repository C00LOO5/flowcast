import numpy as np
import pandas as pd
import pytest
from test_features import panel_at
from test_ml_data import small_data

from flowcast.forecasting.ml_data import Fold
from flowcast.forecasting.ml_evaluation import baseline_reference
from flowcast.forecasting.ml_reference import publish_validation_references
from flowcast.forecasting.ml_uncertainty import postprocess, uncertainty_metrics
from flowcast.forecasting.quantiles import QuantileConfig, fit_quantile, load_quantile


def test_one_statistical_fit_replay_matches_all_horizon_controls(tmp_path):
    p = panel_at(hours=80)
    fold = Fold("A", p.times[0], p.times[40], p.times[-1] + pd.Timedelta(hours=1))
    publish_validation_references(p, fold, tmp_path)
    for h in (1, 3, 6, 24):
        expected, _ = baseline_reference(p, fold, h)
        actual = pd.read_parquet(tmp_path / f"references/A-h{h:02}/reference.parquet")
        pd.testing.assert_frame_equal(expected, actual)
    publish_validation_references(p, fold, tmp_path)  # Reuse, never another statistical fit.


@pytest.mark.parametrize("alpha", [0.1, 0.5, 0.9])
def test_quantile_inheritance_native_serialization(alpha, tmp_path):
    data, _, _ = small_data(feature_set="F03")
    selection = {
        "model_id": "ML02",
        "candidate": "T1",
        "best_iterations": {"D1": 2, "D2": 3},
        "fixed_iterations": 3,
    }
    model = fit_quantile(data, QuantileConfig(alpha, "T1"), selection)
    model.save(tmp_path / "model", data.features)
    loaded = load_quantile(tmp_path / "model")
    np.testing.assert_allclose(
        model.predict(data.features).raw_prediction,
        loaded.predict(data.features).raw_prediction,
        atol=1e-6,
    )
    with pytest.raises(ValueError):
        fit_quantile(data, QuantileConfig(alpha, "T1"), {**selection, "fixed_iterations": 4})


def test_quantile_crossing_pinball_intervals_and_failures():
    reference = pd.DataFrame(
        {
            "actual": pd.array([0, 5], dtype="Int64"),
            "zone_id": [1, 2],
            "activity_group": ["zero", ">10"],
            "borough": ["N/A", "A"],
        }
    )
    raw = np.array([[3.0, -1.0, 2.0], [-1.0, 7.0, 5.0]])
    metrics, arrays = uncertainty_metrics(reference, raw)
    np.testing.assert_equal(arrays["final"], [[0, 2, 3], [0, 5, 7]])
    pooled = metrics[metrics.aggregation == "pooled"].iloc[0]
    assert pooled.coverage == 1 and pooled.mean_width == 5
    assert pooled.final_pinball_q10 == 0.25 and pooled.final_pinball_q50 == 0.5
    assert pooled.mean_pinball == pytest.approx(1 / 3)
    assert pooled.raw_crossing_count == 2 and pooled.raw_crossing_magnitude_mean == 3
    raw[0, 1] = np.inf
    _, arrays = uncertainty_metrics(reference, raw)
    assert not arrays["interval_available"][0] and np.isnan(arrays["final"][0]).all()
    with pytest.raises(ValueError):
        postprocess(np.zeros((2, 2)))
    with pytest.raises(ValueError):
        QuantileConfig(0.2, "T1")
