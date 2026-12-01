import numpy as np
import pytest

from flowcast.forecasting.metrics import common_support, seasonal_scales, summarize


def value(table, metric, aggregation="pooled", zone=None):
    rows = table[(table.metric == metric) & (table.aggregation == aggregation)]
    if zone is not None:
        rows = rows[rows.zone_id == zone]
    return rows.iloc[0]


def test_known_formulas_and_aggregation():
    actual = np.array([[0.0, 2.0], [0.0, 4.0]])
    predicted = np.array([[1.0, 4.0], [1.0, 2.0]])
    table = summarize(actual, predicted, np.array([np.nan, 2.0]), [1, 2])
    assert value(table, "mae").value == 1.5
    assert value(table, "rmse").value == pytest.approx(np.sqrt(2.5))
    assert value(table, "wape").value == 1
    assert value(table, "mase").value == 1
    assert value(table, "mase").sample_count == 2
    assert value(table, "mase").zone_count == 1
    assert value(table, "mean_signed_error").value == 0.5
    assert value(table, "wape", "per_zone", 1).undefined_reason == "zero_actual_sum"
    assert value(table, "wape", "macro").value == pytest.approx(4 / 6)
    assert value(table, "wape", "macro").zone_count == 1
    assert value(table, "mase", "per_zone", 1).undefined_reason == "undefined_training_scale"
    assert value(table, "rmse", "macro").value == 1.5


def test_training_only_scales_and_missing_elapsed_lags():
    training = np.tile(np.arange(340.0)[:, None], (1, 3))
    training[:, 1] = 0
    training[:, 2] = np.nan
    training[168, 0] = np.nan
    scales = seasonal_scales(training)
    assert scales[0] == 168 and np.isnan(scales[1:]).all()
    full = np.vstack([training, np.full((5, 3), 1e9)])
    np.testing.assert_equal(seasonal_scales(full[:340]), scales)
    assert np.isnan(seasonal_scales(training[:2])).all()


def test_common_support_failure_and_empty_metrics():
    actual = np.array([[0.0, 2.0], [np.nan, 4.0]])
    predictions = np.array([[[0.0, 2.0], [3.0, 4.0]], [[0.0, np.nan], [3.0, 4.0]]])
    support = common_support(actual, predictions)
    assert support.tolist() == [[True, False], [False, True]]
    table = summarize(actual, predictions[0], [1.0, 1.0], [1, 2], support)
    assert value(table, "mae").sample_count == 2
    assert value(table, "mae").value == 0
    table = summarize(actual, predictions[1], [np.nan, np.nan], [1, 2], np.zeros_like(support))
    assert table.value.isna().all()
    assert value(table, "mae").undefined_reason == "empty_support"
    assert value(table, "mae", "macro").undefined_reason == "no_defined_zones"
    with pytest.raises(ValueError, match="unavailable"):
        summarize(actual, predictions[1], [1.0, 1.0], [1, 2], np.ones_like(support))
    with pytest.raises(ValueError, match="shapes"):
        summarize(actual, predictions[1][:1], [1.0, 1.0], [1, 2])
