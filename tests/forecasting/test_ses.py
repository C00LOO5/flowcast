import numpy as np
import pandas as pd
import pytest

from flowcast.forecasting.models import BaselineState, fit, select_alpha
from flowcast.forecasting.resources import memory_snapshot


def test_ses_hand_calculation_and_no_late_initialization():
    times = pd.date_range("2025-08-31T23:00Z", periods=8, freq="h")
    values = np.array(
        [
            [2, np.nan],
            [4, np.nan],
            [np.nan, np.nan],
            [8, np.nan],
            [10, np.nan],
            [14, 9],
            [np.nan, 2],
            [0, 1],
        ],
        dtype=float,
    )
    fitted = fit(values[:5], times[:5])
    state = BaselineState(fitted, 0.5)
    for t, y in zip(times[:5], values[:5], strict=True):
        state.update(t, y)
    assert state.level[0] == 7.75
    assert np.isnan(state.level[1])
    old = state.predict("B06", times[5])
    state.update(times[5], values[5])
    assert state.level[0] == 10.875 and np.isnan(state.level[1])
    assert old.native[0] == 7.75
    state.update(times[6], values[6])
    assert state.level[0] == 10.875 and state.level_index[0] == 5
    for h in (1, 3, 6, 24):
        assert state.predict("B06", times[6] + pd.Timedelta(hours=h)).native[0] == 10.875
    for alpha in (0, -1, 1.1, np.nan):
        with pytest.raises(ValueError):
            BaselineState(fitted, alpha)


def test_alpha_selection_fixed_grid_ties_and_test_rejection():
    train_times = pd.date_range("2025-08-31T00:00Z", "2025-09-01T03:00Z", freq="h")
    val_times = pd.date_range("2025-09-01T04:00Z", periods=3, freq="h")
    train = np.full((len(train_times), 2), 2.0)
    validation = np.full((3, 2), 2.0)
    result = select_alpha(train, train_times, validation, val_times)
    assert result["selected_alpha"] == 0.1
    assert len(result["candidates"]) == 6
    assert all(c["mae"] == 0 and c["sample_count"] == 6 for c in result["candidates"])
    train[-1, 0] = 10
    validation[:, 0] = 10
    result = select_alpha(train, train_times, validation, val_times)
    assert result["selected_alpha"] == 1
    with pytest.raises(ValueError, match="training and validation"):
        select_alpha(train, train_times, validation, val_times + pd.Timedelta(days=70))
    with pytest.raises(ValueError, match="Empty"):
        select_alpha(train, train_times, validation * np.nan, val_times)


def test_process_memory_measurement():
    assert memory_snapshot()["peak_rss_bytes"] > 0
