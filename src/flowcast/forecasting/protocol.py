"""Hourly labels, half-open target splits and information boundaries."""

import pandas as pd

from flowcast.forecasting.settings import HORIZONS

TIMEZONE = "America/New_York"


def boundary(local_date: str) -> pd.Timestamp:
    return pd.Timestamp(local_date, tz=TIMEZONE).tz_convert("UTC")


BOUNDS = {
    "training": (boundary("2025-01-01"), boundary("2025-09-01")),
    "validation": (boundary("2025-09-01"), boundary("2025-11-01")),
    "test": (boundary("2025-11-01"), boundary("2026-01-01")),
}


def split_for(timestamp: pd.Timestamp) -> str | None:
    if timestamp.tzinfo is None:
        raise ValueError("UTC-aware target timestamp required")
    for name, (start, end) in BOUNDS.items():
        if start <= timestamp < end:
            return name
    return None


def schedule(times: pd.DatetimeIndex, split: str, horizon: int) -> pd.DataFrame:
    if split not in ("validation", "test") or horizon not in HORIZONS:
        raise ValueError("Expected evaluation split and approved horizon")
    start, end = BOUNDS[split]
    targets = times[(times >= start + pd.Timedelta(hours=horizon - 1)) & (times < end)]
    origins = targets - pd.Timedelta(hours=horizon)
    if not origins.isin(times).all():
        raise ValueError("Missing origin context in complete UTC grid")
    return pd.DataFrame({"origin_utc": origins, "target_timestamp_utc": targets})
