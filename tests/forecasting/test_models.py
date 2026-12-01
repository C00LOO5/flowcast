import numpy as np
import pandas as pd
import pytest

from flowcast.forecasting.models import BaselineState, Fitted, fit, resolve_fallback


def history():
    times = pd.date_range("2025-03-01T05:00Z", periods=200, freq="h")
    values = np.tile(np.arange(200.0)[:, None], (1, 3))
    values[:, 1] = 0
    values[:, 2] = np.nan
    return times, values


def test_fitting_and_baselines():
    times, values = history()
    fitted = fit(values[:180], times[:180])
    assert fitted.zone_mean[0] == 89.5 and fitted.zone_mean[1] == 0
    assert np.isnan(fitted.zone_mean[2])
    state = BaselineState(fitted)
    with pytest.raises(ValueError, match="available"):
        state.predict("B00", times[-1])
    for t, y in zip(times[:190], values[:190], strict=True):
        state.update(t, y)
    target = state.origin + pd.Timedelta(hours=1)
    assert state.predict("B00", target).final.tolist() == [0, 0, 0]
    assert state.predict("B01", target).final[0] == 89.5
    assert state.predict("B02", target).final[0] == 189
    assert state.predict("B03", target).final[0] == 166
    assert state.predict("B04", target).final[0] == 22
    local = target.tz_convert("America/New_York")
    training_local = times[:180].tz_convert("America/New_York")
    mask = (training_local.day_of_week == local.weekday()) & (training_local.hour == local.hour)
    assert state.predict("B05", target).final[0] == values[:180, 0][mask].mean()
    state.update(times[190], np.array([np.nan, 0, np.nan]))
    persistence = state.predict("B02", times[191])
    assert persistence.native[0] == 189 and persistence.history_index[0] == 189
    assert (
        state.predict("B03", times[190] + pd.Timedelta(hours=24)).native[0]
        != state.predict("B03", times[191]).native[0]
    )
    with pytest.raises(ValueError):
        state.update(times[192], values[192])
    with pytest.raises(ValueError):
        state.update(times[191], [-1, 0, 0])
    with pytest.raises(ValueError):
        state.predict("B00", times[190])
    with pytest.raises(ValueError):
        state.predict("bad", times[191])
    with pytest.raises(ValueError):
        fit(values[:0], times[:0])


def test_nonrecursive_fallback_and_invalid_prediction():
    fitted = Fitted(
        np.array([2.0, 3.0, np.nan]), np.full((168, 3), np.nan), pd.Timestamp("2025-01-01T00:00Z")
    )
    target = pd.Timestamp("2025-01-02T00:00Z")
    indices = np.full(3, -1)
    p = resolve_fallback([np.nan, np.nan, np.nan], fitted, "B03", target, indices)
    np.testing.assert_equal(p.final, [2.0, 3.0, np.nan])
    assert p.fallback.tolist() == [2, 2, 0]
    fitted.calendar_mean[:, 0] = 4
    p = resolve_fallback([np.nan, np.nan, np.nan], fitted, "B04", target, indices)
    assert p.fallback.tolist() == [1, 2, 0]
    assert resolve_fallback([np.nan] * 3, fitted, "B05", target, indices).fallback.tolist() == [
        2,
        2,
        0,
    ]
    assert np.isnan(resolve_fallback([np.nan] * 3, fitted, "B01", target, indices).final).all()
    p = resolve_fallback([np.inf, -1, 0], fitted, "B02", target, indices)
    assert p.failed.tolist() == [True, True, False] and np.isnan(p.final[:2]).all()


def test_seasonal_missing_and_future_independence():
    times, values = history()
    values[190 - 24, 0] = np.nan
    state = BaselineState(fit(values[:180], times[:180]))
    for t, y in zip(times[:190], values[:190], strict=True):
        state.update(t, y)
    target = times[190]
    p = state.predict("B03", target)
    assert np.isnan(p.native[0]) and p.fallback[0] in (1, 2)
    saved = state.predict("B02", target).final.copy()
    values[190:] = 99999
    np.testing.assert_equal(state.predict("B02", target).final, saved)
    state.update(times[190], values[190])
    np.testing.assert_equal(p.final[1], 0)
