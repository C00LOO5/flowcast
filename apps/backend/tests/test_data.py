import pandas as pd
import pytest
from flowcast_app.data import Observations, bounded, hour
from flowcast_app.errors import AppError


def test_missing_zero_and_cross_year(historical):
    c, r = historical
    o = Observations(c, r)
    rows, ids = o.query("2025-12-31T23:00:00Z", "2026-01-01T07:00:00Z", 1)
    assert len(rows) == 8 and all(v["pickup_count"] == 0 for v in rows)
    assert ids == ["observations-2025-12", "observations-2026-01"]
    missing, _ = o.query("2025-12-20T05:00:00Z", "2025-12-20T06:00:00Z", 1)
    assert missing[0]["pickup_count"] is None and not missing[0]["target_available"]
    panel, ids = o.history("2026-01-01T06:00:00Z")
    assert panel.values.shape == (672, 263) and panel.times[-1] == pd.Timestamp(
        "2026-01-01T06:00:00Z"
    )
    assert panel.geography.index.tolist() == list(range(1, 264))


def test_dst_and_aggregation(historical):
    o = Observations(*historical)
    fall, _ = o.query("2025-11-02T05:00:00Z", "2025-11-02T07:00:00Z", 2)
    assert all(row["dst_ambiguous"] and row["pickup_count"] is None for row in fall)
    assert fall[0]["timestamp_local"] != fall[1]["timestamp_local"]
    aggregate, _ = o.query("2025-11-02T04:00:00Z", "2025-11-03T05:00:00Z", 2, "day")
    assert aggregate[0]["expected_hours"] == 25
    assert aggregate[0]["available_hours"] == 23 and aggregate[0]["pickup_count"] is None
    assert aggregate[0]["available_pickup_sum"] == 23 * 7
    spring, _ = o.query("2026-03-08T05:00:00Z", "2026-03-09T04:00:00Z", 2, "day")
    assert spring[0]["expected_hours"] == 23 and spring[0]["pickup_count"] == 23 * 7
    december, _ = o.query("2025-12-04T05:00:00Z", "2025-12-05T05:00:00Z", 1, "day")
    assert december[0]["pickup_count"] == 0


@pytest.mark.parametrize(
    "value", ["2026-01-01", "2026-01-01T00:01:00Z", "2026-01-01T01:00:00+01:00", "NaT"]
)
def test_invalid_hours(value):
    with pytest.raises(AppError):
        hour(value)


def test_limits_precede_file_access(historical, monkeypatch):
    c, r = historical
    o = Observations(c, r)
    monkeypatch.setattr(o, "parts", lambda *args: pytest.fail("Rejected query accessed data"))
    for start, end in [
        ("2025-12-01T05:00:00Z", "2026-01-01T05:00:00Z"),
        ("2025-12-01T05:00:00Z", "2026-02-01T05:00:00Z"),
    ]:
        with pytest.raises(AppError) as error:
            o.query(start, end)
        assert error.value.status == 422
    with pytest.raises(AppError):
        bounded(hour("2026-01-01T00:00:00Z"), hour("2026-01-01T00:00:00Z"), 0, c.settings)


def test_bad_context_and_calendar_bounds(historical):
    o = Observations(*historical)
    for args in [
        ("2025-12-01T05:00:00Z", "2025-12-01T06:00:00Z", 1, "day"),
        ("2024-12-31T05:00:00Z", "2025-01-01T05:00:00Z", 1, "hour"),
    ]:
        with pytest.raises(AppError):
            o.query(*args)
    with pytest.raises(AppError):
        o.history("2026-04-01T04:00:00Z")
    with pytest.raises(AppError, match="incomplete"):
        o.history("2025-12-03T05:00:00Z")
