import numpy as np
import pandas as pd
import pytest

from flowcast.forecasting.backtesting import coverage, run_backtest
from flowcast.forecasting.data import Panel


def synthetic_panel(start="2025-08-20T04:00Z", end="2025-09-04T03:00Z"):
    times = pd.date_range(start, end, freq="h")
    values = np.tile(np.arange(len(times))[:, None], (1, 3)).astype(float)
    values[:, 1] = 0
    values[:, 2] = np.nan
    return Panel(
        times,
        times.tz_convert("America/New_York").tz_localize(None),
        np.array([1, 2, 3], dtype=np.int32),
        values,
        np.isfinite(values),
        np.isfinite(values),
        np.zeros_like(values, dtype=bool),
        "baseline",
        {},
        pd.DataFrame(),
    )


def test_rolling_origins_horizons_and_future_perturbations():
    panel = synthetic_panel()
    baseline = run_backtest(panel, "validation", 24, 0.5)
    assert len(baseline.target_indices) == 72 - 23
    first_origin = baseline.origin_indices[0]
    assert baseline.final[2, 0, 0] == panel.values[first_origin, 0]
    assert baseline.final[3, 0, 0] == panel.values[first_origin, 0]
    assert baseline.native[1, 0, 1] == 0
    assert np.isnan(baseline.native[1, :, 2]).all()
    assert np.all(baseline.history_index[2, :, 0] <= baseline.origin_indices)
    old = baseline.final[:, 0].copy()
    panel.values[first_origin + 1 :] = 1e8
    mutated = run_backtest(panel, "validation", 24, 0.5)
    np.testing.assert_equal(mutated.final[:, 0], old)
    np.testing.assert_equal(mutated.native[1], baseline.native[1])
    summary = coverage(baseline, panel.values[baseline.target_indices])
    assert summary[0]["boundary_excluded"] == 23 * 3
    assert summary[0]["native_coverage"] == 1
    assert summary[1]["native_coverage"] == pytest.approx(2 / 3)


def test_dst_missing_targets_and_model_exceptions(monkeypatch):
    from flowcast.forecasting.models import BaselineState

    panel = synthetic_panel(end="2025-11-03T08:00Z")
    missing = panel.local == pd.Timestamp("2025-11-02T01:00")
    panel.values[missing] = np.nan
    result = run_backtest(panel, "test", 1, 0.5)
    assert len(result.target_indices) == len(
        panel.times[panel.times >= pd.Timestamp("2025-11-01T04:00Z")]
    )
    assert coverage(result, panel.values[result.target_indices])[0]["target_unavailable"] >= 6
    original = BaselineState.predict

    def fail(self, model, target):
        if model == "B03":
            raise RuntimeError("synthetic model failure")
        return original(self, model, target)

    monkeypatch.setattr(BaselineState, "predict", fail)
    failed = run_backtest(panel, "test", 24, 0.5)
    assert failed.failed[3].all() and np.isnan(failed.final[3]).all()
    assert set(failed.exceptions.values()) == {"RuntimeError"}
    assert (
        coverage(failed, panel.values[failed.target_indices])[3]["failed"] == failed.final[3].size
    )
    with pytest.raises(ValueError, match="Empty"):
        run_backtest(synthetic_panel(), "test", 1, 0.5)
