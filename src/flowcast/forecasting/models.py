"""Small fitted baselines and an observation-bounded state, without storage access."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from flowcast.forecasting.protocol import TIMEZONE
from flowcast.forecasting.settings import ALPHAS


def mean_available(values, axis=0):
    count = np.isfinite(values).sum(axis=axis)
    return np.divide(
        np.nansum(values, axis=axis),
        count,
        out=np.full(np.shape(count), np.nan),
        where=count > 0,
    )


def calendar_bucket(timestamp):
    local = timestamp.tz_convert(TIMEZONE)
    return local.weekday() * 24 + local.hour


@dataclass(frozen=True)
class Fitted:
    zone_mean: np.ndarray
    calendar_mean: np.ndarray
    training_end: pd.Timestamp


def fit(training, times) -> Fitted:
    if not len(times) or len(training) != len(times):
        raise ValueError("Nonempty aligned training data required")
    local = times.tz_convert(TIMEZONE)
    buckets = local.day_of_week * 24 + local.hour
    return Fitted(
        mean_available(training),
        np.stack([mean_available(training[buckets == b]) for b in range(168)]),
        times[-1],
    )


@dataclass
class Prediction:
    native: np.ndarray
    final: np.ndarray
    fallback: np.ndarray  # 0 none, 1 B05, 2 B01
    history_index: np.ndarray  # -1 no native observation history
    failed: np.ndarray


def resolve_fallback(native, fitted, model, target, history_index):
    native = np.asarray(native, dtype=float)
    failed = np.isinf(native) | (native < 0)
    native = np.where(failed, np.nan, native)
    final = native.copy()
    fallback = np.zeros(len(native), dtype=np.int8)
    if model not in ("B00", "B01"):
        if model != "B05":
            lookup = fitted.calendar_mean[calendar_bucket(target)]
            use = np.isnan(final) & np.isfinite(lookup) & ~failed
            final[use], fallback[use] = lookup[use], 1
        use = np.isnan(final) & np.isfinite(fitted.zone_mean) & ~failed
        final[use], fallback[use] = fitted.zone_mean[use], 2
    return Prediction(native, final, fallback, history_index, failed)


class BaselineState:
    """Observations enter one completed UTC hour at a time; predictions cannot advance state."""

    def __init__(self, fitted: Fitted, alpha=0.3):
        if not np.isfinite(alpha) or not 0 < alpha <= 1:
            raise ValueError("SES alpha must be finite and in (0,1]")
        self.fitted = fitted
        self.alpha = alpha
        self.origin = None
        self.history = []
        self.start = None
        self.latest = np.full(len(fitted.zone_mean), np.nan)
        self.latest_index = np.full(len(fitted.zone_mean), -1, dtype=np.int32)
        self.level = np.full(len(fitted.zone_mean), np.nan)
        self.level_index = self.latest_index.copy()

    def update(self, timestamp, observation):
        if self.origin is not None and timestamp != self.origin + pd.Timedelta(hours=1):
            raise ValueError("Observation updates must follow the regular UTC grid")
        values = np.asarray(observation, dtype=float)
        if values.shape != self.latest.shape or np.any(np.isinf(values) | (values < 0)):
            raise ValueError("Invalid observation")
        self.origin = timestamp
        if self.start is None:
            self.start = timestamp
        self.history.append(values.copy())
        valid = np.isfinite(values)
        self.latest[valid] = values[valid]
        self.latest_index[valid] = len(self.history) - 1
        initialized = np.isfinite(self.level)
        update = valid & initialized
        self.level[update] += self.alpha * (values[update] - self.level[update])
        seed = valid & ~initialized & (timestamp <= self.fitted.training_end)
        self.level[seed] = values[seed]
        self.level_index[update | seed] = len(self.history) - 1

    def predict(self, model, target):
        if self.origin is None or self.origin < self.fitted.training_end:
            raise ValueError("Training fit is not available at origin")
        if target - self.origin not in tuple(pd.Timedelta(hours=h) for h in (1, 3, 6, 24)):
            raise ValueError("Unsupported elapsed horizon")
        history_index = np.full(len(self.latest), -1, dtype=np.int32)
        match model:
            case "B00":
                native = np.zeros_like(self.latest)
            case "B01":
                native = self.fitted.zone_mean.copy()
            case "B02":
                native, history_index = self.latest.copy(), self.latest_index.copy()
            case "B03" | "B04":
                lag = 24 if model == "B03" else 168
                reference = target - pd.Timedelta(hours=lag)
                offset = int((reference - self.start) / pd.Timedelta(hours=1))
                native = np.full_like(self.latest, np.nan)
                if 0 <= offset < len(self.history):
                    native = self.history[offset].copy()
                    history_index[np.isfinite(native)] = offset
            case "B05":
                native = self.fitted.calendar_mean[calendar_bucket(target)].copy()
            case "B06":
                native, history_index = self.level.copy(), self.level_index.copy()
            case _:
                raise ValueError(f"Unknown model: {model}")
        return resolve_fallback(native, self.fitted, model, target, history_index)


def select_alpha(training, training_times, validation, validation_times):
    """Fixed global validation search; this API rejects test-period timestamps."""
    from flowcast.forecasting.protocol import BOUNDS

    if not len(validation_times) or not (
        training_times[-1] < BOUNDS["training"][1]
        and training_times[0] >= BOUNDS["training"][0]
        and validation_times[0] >= BOUNDS["validation"][0]
        and validation_times[-1] < BOUNDS["validation"][1]
    ):
        raise ValueError("Alpha selection requires training and validation only")
    fitted = fit(training, training_times)
    states = [BaselineState(fitted, a) for a in ALPHAS]
    for t, y in zip(training_times, training, strict=True):
        for state in states:
            state.update(t, y)
    sums = np.zeros(len(ALPHAS))
    count = 0
    for t, actual in zip(validation_times, validation, strict=True):
        predictions = np.stack([s.predict("B06", t).final for s in states])
        support = np.isfinite(actual) & np.isfinite(predictions).all(axis=0)
        sums += np.abs(predictions[:, support] - actual[support]).sum(axis=1)
        count += int(support.sum())
        for state in states:
            state.update(t, actual)
    if count == 0:
        raise ValueError("Empty alpha selection support")
    candidates = [
        {"alpha": a, "mae": float(s / count), "sample_count": count}
        for a, s in zip(ALPHAS, sums, strict=True)
    ]
    return {
        "selected_alpha": min(candidates, key=lambda r: (r["mae"], r["alpha"]))["alpha"],
        "candidates": candidates,
    }
