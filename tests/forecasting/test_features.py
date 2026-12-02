import numpy as np
import pandas as pd
import pytest

from flowcast.forecasting.data import Panel
from flowcast.forecasting.features import build_features, feature_contract, registry


def panel_at(start="2025-01-01T05:00Z", hours=700):
    times = pd.date_range(start, periods=hours, freq="h")
    local = times.tz_convert("America/New_York").tz_localize(None)
    ambiguous = np.repeat(local.duplicated(keep=False)[:, None], 3, axis=1)
    values = np.arange(hours * 3, dtype=float).reshape(hours, 3)
    values[ambiguous] = np.nan
    return Panel(
        times,
        local,
        np.array([1, 2, 3]),
        values,
        np.isfinite(values),
        np.ones_like(values, dtype=bool),
        ambiguous,
        "baseline",
        {},
        pd.DataFrame(
            {"Borough": ["A", "A", "N/A"], "service_zone": ["x", "x", "N/A"]}, index=[1, 2, 3]
        ),
    )


def test_hand_values_and_inclusive_history():
    p = panel_at()
    p.values[698, 0] = np.nan
    p.available[698, 0] = False
    p.coverage[698, 0] = False
    f = build_features(p, p.times[-1:], horizon=3).iloc[0]
    assert f.lag_origin_0 == 2097
    assert f.lag_missing_1 and f.rolling_n_3 == 2
    assert f.rolling_mean_3 == (2097 + 2091) / 2
    assert f.rolling_std_3 == 3
    assert f.seasonal_lag_24 == p.values[678, 0]
    assert f.seasonal_lag_168 == p.values[534, 0]
    assert f.seasonal_four_week_mean == np.mean(p.values[[534, 366, 198, 30], 0])
    assert f.seasonal_four_week_n == 4
    assert f.observation_age_hours == 0
    assert f.geo_borough_n_24 == 23 and f.geo_city_n_24 == 23
    assert f.geo_borough_lag_0 == p.values[-1, :2].sum()
    assert f.geo_city_lag_0 == p.values[-1].sum()
    p.values[:, 0] = np.nan
    p.available[:, 0] = False
    p.coverage[:, 0] = False
    p.values[28, 0] = 0
    p.available[28, 0] = p.coverage[28, 0] = True
    f = build_features(p, p.times[-1:]).iloc[0]
    assert f.observation_age_hours == 671 and not f.no_observation_672
    p.values[28, 0] = np.nan
    p.available[28, 0] = p.coverage[28, 0] = False
    f = build_features(p, p.times[-1:]).iloc[0]
    assert pd.isna(f.observation_age_hours) and f.no_observation_672
    assert pd.isna(f.geo_city_lag_0)  # Partial sum is not a complete aggregate.


@pytest.mark.parametrize("h", [1, 3, 6, 24])
def test_causal_batch_prefix_and_inference(h):
    p = panel_at()
    origins = p.times[[0, 3, 168, 671]]
    batch = build_features(p, origins, h)
    for origin in origins:
        one = build_features(p, [origin], h)
        pd.testing.assert_frame_equal(
            one.reset_index(drop=True), batch[batch.origin_utc == origin].reset_index(drop=True)
        )
    original = build_features(p, p.times[168:170], h)
    p.values[170:] = 999999
    pd.testing.assert_frame_equal(original, build_features(p, p.times[168:170], h))
    zero = batch.iloc[0]
    assert zero.lag_origin_0 == 0 and not zero.lag_missing_0
    assert pd.isna(zero.lag_origin_1) and zero.lag_missing_1
    assert zero.rolling_n_168 == 1 and zero.rolling_fraction_168 == np.float32(1 / 168)
    assert len(registry()) == 64
    assert feature_contract()["history_positions"] == 672


@pytest.mark.parametrize(
    "start", ["2025-03-08T05:00Z", "2025-11-01T04:00Z", "2025-01-31T05:00Z", "2025-12-31T05:00Z"]
)
def test_calendar_dst_partition_and_year(start):
    p = panel_at(start, 72)
    f = build_features(p, p.times, 24)
    assert (f.target_timestamp_utc - f.origin_utc == pd.Timedelta(hours=24)).all()
    assert (f.target_hour == f.target_timestamp_utc.dt.tz_convert("America/New_York").dt.hour).all()
    for i in [24, 48, 71]:
        row = f.iloc[i * 3]
        if p.available[i, 0]:
            assert row.seasonal_lag_24 == p.values[i, 0]
        else:
            assert pd.isna(row.seasonal_lag_24)


def test_rejections_and_registry_subsets():
    p = panel_at(hours=4)
    for origins, h in [
        ([], 1),
        ([pd.Timestamp("2025-01-01")], 1),
        (p.times, 2),
        (p.times[[1, 0]], 1),
        (p.times[[1, 1]], 1),
        ([p.times[-1] + pd.Timedelta(hours=1)], 1),
    ]:
        with pytest.raises(ValueError):
            build_features(p, origins, h)
    with pytest.raises(ValueError, match="completed"):
        build_features(p, p.times[:1], issued_at=p.times[0] + pd.Timedelta(minutes=59))
    assert len(build_features(p, p.times[:1], 1, "F01").columns) == 13
    with pytest.raises(ValueError):
        registry("F06")
    p.policy = "r3"
    with pytest.raises(ValueError, match="Baseline"):
        build_features(p, p.times)
    p.policy = "baseline"
    p.values[0, 0] = -1
    with pytest.raises(ValueError, match="mask"):
        build_features(p, p.times)
    p.values[0, 0] = 0
    p.geography.loc[1, "Borough"] = None
    with pytest.raises(ValueError, match="metadata"):
        build_features(p, p.times)
