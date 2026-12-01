import numpy as np
import pytest
from test_backtesting import synthetic_panel

from flowcast.forecasting.analysis import calendar_errors, evaluate, plot_metrics, select_model
from flowcast.forecasting.backtesting import run_backtest


def test_analysis_support_selection_and_figure(tmp_path):
    panel = synthetic_panel()
    result = run_backtest(panel, "validation", 1, 1.0)
    actual = panel.values[result.target_indices]
    metrics, counts = evaluate(
        result, actual, np.array([168.0, np.nan, np.nan]), panel.zones, "baseline"
    )
    assert select_model(metrics) == "B02"
    assert counts.common_native.iloc[0] == actual.shape[0] * 2
    assert counts.lost_from_native_intersection.iloc[0] == 0
    table = calendar_errors(result, panel, actual)
    assert table[table.model_id == "B02"].mae.mean() == 0.5
    plot_metrics(metrics, tmp_path / "plot.png")
    assert (tmp_path / "plot.png").stat().st_size > 1000
    support = np.isfinite(actual)
    paired, _ = evaluate(
        result,
        actual,
        np.array([168.0, np.nan, np.nan]),
        panel.zones,
        "r3",
        shared={"native": support, "fallback_assisted": support},
    )
    assert "paired_all_models" in paired.support_id.tolist()
    with pytest.raises(ValueError):
        select_model(metrics.assign(split="test"))
