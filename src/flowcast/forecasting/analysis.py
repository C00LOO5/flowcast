"""Declared-support summaries, validation selection and readable error figures."""

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from flowcast.forecasting.backtesting import coverage
from flowcast.forecasting.metrics import common_support, summarize
from flowcast.forecasting.settings import MODELS


def evaluate(result, actual, scales, zones, policy, shared=None):
    tables = []
    counts = pd.DataFrame(coverage(result, actual))
    for mode, predictions in (("native", result.native), ("fallback_assisted", result.final)):
        common = common_support(actual, predictions) if shared is None else shared[mode]
        counts[f"common_{mode}"] = int(common.sum())
        counts[f"lost_from_{mode}_intersection"] = int(np.isfinite(actual).sum() - common.sum())
        for m, model in enumerate(result.models):
            for name, support in (
                ("all_models" if shared is None else "paired_all_models", common),
                ("own_model", np.isfinite(actual) & np.isfinite(predictions[m])),
            ):
                table = summarize(actual, predictions[m], scales, zones, support)
                table = table.assign(model_id=model, scoring_mode=mode, support_id=name)
                tables.append(table)
    metadata = {
        "split": result.split,
        "horizon_hours": result.horizon,
        "input_policy": policy,
        "target_policy": "baseline",
    }
    return pd.concat(tables, ignore_index=True).assign(**metadata), counts.assign(**metadata)


def calendar_errors(result, panel, actual):
    common = common_support(actual, result.final)
    local = panel.local[result.target_indices]
    rows = []
    for m, model in enumerate(result.models):
        error = result.final[m] - actual
        data = pd.DataFrame(
            {
                "weekday": np.repeat(local.day_of_week, len(panel.zones)),
                "hour": np.repeat(local.hour, len(panel.zones)),
                "absolute_error": np.abs(error).ravel(),
                "signed_error": error.ravel(),
            }
        ).loc[common.ravel()]
        grouped = (
            data.groupby(["weekday", "hour"])
            .agg(
                sample_count=("absolute_error", "size"),
                mae=("absolute_error", "mean"),
                mean_signed_error=("signed_error", "mean"),
            )
            .reset_index()
        )
        rows.append(
            grouped.assign(
                model_id=model,
                split=result.split,
                horizon_hours=result.horizon,
                input_policy=panel.policy,
                target_policy="baseline",
            )
        )
    return pd.concat(rows, ignore_index=True)


def select_model(metrics):
    candidates = metrics[
        (metrics.split == "validation")
        & (metrics.horizon_hours == 1)
        & (metrics.input_policy == "baseline")
        & (metrics.aggregation == "pooled")
        & (metrics.scoring_mode == "fallback_assisted")
        & (metrics.support_id == "all_models")
        & (metrics.metric == "mae")
    ]
    if set(candidates.model_id) != set(MODELS) or candidates.value.isna().any():
        raise ValueError("Complete defined validation model selection required")
    return candidates.sort_values(["value", "model_id"]).iloc[0].model_id


def plot_metrics(metrics, destination):
    pooled = metrics[
        (metrics.input_policy == "baseline")
        & (metrics.aggregation == "pooled")
        & (metrics.scoring_mode == "fallback_assisted")
        & (metrics.support_id.isin(["all_models", "paired_all_models"]))
        & (metrics.metric == "mae")
    ]
    fig = Figure(figsize=(9, 5), layout="constrained")
    ax = fig.subplots()
    for model, group in pooled.groupby("model_id"):
        ax.plot(group.horizon_hours, group.value, marker="o", label=model)
    ax.set(
        xlabel="Elapsed UTC horizon (hours)",
        ylabel="Pooled MAE (pickups per zone-hour)",
        title="Recorded pickup forecasts: common support, fallback assisted",
        xticks=[1, 3, 6, 24],
    )
    ax.legend(ncol=4)
    fig.savefig(destination, dpi=160)
