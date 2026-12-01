"""Paired retrospective input-policy experiment with an invariant scoring target."""

import numpy as np
import pandas as pd

from flowcast.forecasting.analysis import evaluate
from flowcast.forecasting.backtesting import run_backtest
from flowcast.forecasting.data import require_alignment
from flowcast.forecasting.metrics import common_support, seasonal_scales
from flowcast.forecasting.protocol import BOUNDS


def paired_results(baseline, r3, split, horizon, alpha):
    require_alignment(baseline, r3)
    left = run_backtest(baseline, split, horizon, alpha)
    right = run_backtest(r3, split, horizon, alpha)
    actual = baseline.values[left.target_indices]
    shared = {
        mode: common_support(actual, np.concatenate([getattr(left, field), getattr(right, field)]))
        for mode, field in (("native", "native"), ("fallback_assisted", "final"))
    }
    training = baseline.times < BOUNDS["training"][1]
    scales = seasonal_scales(baseline.values[training])
    metrics = []
    coverage = []
    for panel, result in ((baseline, left), (r3, right)):
        table, counts = evaluate(
            result, actual, scales, baseline.zones, panel.policy, shared=shared
        )
        metrics.append(table)
        coverage.append(counts)
    return (
        left,
        right,
        shared,
        pd.concat(metrics, ignore_index=True),
        pd.concat(coverage, ignore_index=True),
    )
