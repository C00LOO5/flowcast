"""Rolling observations replayed causally; scoring targets stay outside models."""

from dataclasses import dataclass

import numpy as np

from flowcast.forecasting.data import Panel
from flowcast.forecasting.models import BaselineState, fit
from flowcast.forecasting.protocol import BOUNDS, schedule
from flowcast.forecasting.settings import MODELS


@dataclass
class Backtest:
    split: str
    horizon: int
    models: tuple
    target_indices: np.ndarray
    origin_indices: np.ndarray
    native: np.ndarray
    final: np.ndarray
    fallback: np.ndarray
    history_index: np.ndarray
    failed: np.ndarray
    exceptions: dict


def run_backtest(panel: Panel, split, horizon, alpha, models=MODELS) -> Backtest:
    planned = schedule(panel.times, split, horizon)
    if planned.empty:
        raise ValueError("Empty scheduled evaluation")
    targets = panel.times.get_indexer(planned.target_timestamp_utc)
    origins = panel.times.get_indexer(planned.origin_utc)
    training = (panel.times >= BOUNDS["training"][0]) & (panel.times < BOUNDS["training"][1])
    fitted = fit(panel.values[training], panel.times[training])
    state = BaselineState(fitted, alpha)
    shape = (len(models), len(targets), len(panel.zones))
    result = Backtest(
        split,
        horizon,
        tuple(models),
        targets,
        origins,
        np.full(shape, np.nan),
        np.full(shape, np.nan),
        np.zeros(shape, dtype=np.int8),
        np.full(shape, -1, dtype=np.int32),
        np.zeros(shape, dtype=bool),
        {},
    )
    rows = {origin: row for row, origin in enumerate(origins)}
    for index in range(int(origins[-1]) + 1):
        state.update(panel.times[index], panel.values[index])
        if index not in rows:
            continue
        row = rows[index]
        for m, model in enumerate(models):
            try:
                p = state.predict(model, panel.times[targets[row]])
            except Exception as error:
                # Preserve scheduled keys and failure identity; acceptance rejects failures.
                result.failed[m, row] = True
                result.exceptions[f"{m}/{row}"] = type(error).__name__
                continue
            result.native[m, row] = p.native
            result.final[m, row] = p.final
            result.fallback[m, row] = p.fallback
            result.history_index[m, row] = p.history_index
            result.failed[m, row] = p.failed
    return result


def coverage(result: Backtest, actual):
    target_available = np.isfinite(actual)
    rows = []
    for m, model in enumerate(result.models):
        native = np.isfinite(result.native[m])
        final = np.isfinite(result.final[m])
        rows.append(
            {
                "model_id": model,
                "scheduled": actual.size,
                "boundary_excluded": (result.horizon - 1) * actual.shape[1],
                "target_available": int(target_available.sum()),
                "target_unavailable": int((~target_available).sum()),
                "native": int(native.sum()),
                "final": int(final.sum()),
                "fallback": int((result.fallback[m] > 0).sum()),
                "failed": int(result.failed[m].sum()),
                "native_on_available_targets": int((native & target_available).sum()),
                "final_on_available_targets": int((final & target_available).sum()),
                "native_coverage": float(native.mean()),
                "final_coverage": float(final.mean()),
                "native_target_coverage": float(
                    (native & target_available).sum() / target_available.sum()
                )
                if target_available.any()
                else None,
                "final_target_coverage": float(
                    (final & target_available).sum() / target_available.sum()
                )
                if target_available.any()
                else None,
            }
        )
    return rows
