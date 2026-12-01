"""Training-only scales and declared-support count forecast metrics."""

import numpy as np
import pandas as pd

METRICS = ("mae", "rmse", "wape", "mase", "mean_signed_error")


def seasonal_scales(training: np.ndarray, lag=168) -> np.ndarray:
    """Only a complete regular UTC training array may enter this function."""
    delta = np.abs(training[lag:] - training[:-lag])
    valid = np.isfinite(delta)
    count = valid.sum(axis=0)
    scale = np.divide(
        np.where(valid, delta, 0).sum(axis=0),
        count,
        out=np.full(training.shape[1], np.nan),
        where=count > 0,
    )
    return np.where(scale > 0, scale, np.nan)


def common_support(actual, predictions):
    """Predictions have leading model/policy dimension; retain the base mask."""
    base = np.isfinite(actual)
    native_or_final = np.isfinite(predictions)
    return base & native_or_final.all(axis=0)


def _scores(actual, predicted, scales):
    n = len(actual)
    errors = predicted - actual
    absolute = np.abs(errors)
    scale_valid = np.isfinite(scales) & (scales > 0)
    numerators = {
        "mae": float(absolute.sum()),
        "rmse": float(np.square(errors).sum()),
        "wape": float(absolute.sum()),
        "mase": float((absolute[scale_valid] / scales[scale_valid]).sum()),
        "mean_signed_error": float(errors.sum()),
    }
    denominators = {
        "mae": n,
        "rmse": n,
        "wape": float(actual.sum()),
        "mase": int(scale_valid.sum()),
        "mean_signed_error": n,
    }
    rows = []
    for metric in METRICS:
        denominator = denominators[metric]
        reason = None
        if not n:
            reason = "empty_support"
        elif not denominator:
            reason = "zero_actual_sum" if metric == "wape" else "undefined_training_scale"
        value = numerators[metric] / denominator if reason is None else None
        if metric == "rmse" and value is not None:
            value = float(np.sqrt(value))
        rows.append(
            {
                "metric": metric,
                "value": value,
                "undefined_reason": reason,
                "numerator": numerators[metric],
                "denominator": denominator,
                "sample_count": int(scale_valid.sum()) if metric == "mase" else n,
            }
        )
    return rows


def summarize(actual, predicted, scales, zones, support=None) -> pd.DataFrame:
    """Pooled, per-zone and macro results, without silently changing support."""
    scales = np.asarray(scales, dtype=float)
    mask = np.isfinite(actual) & np.isfinite(predicted) if support is None else support
    if mask.shape != actual.shape or predicted.shape != actual.shape:
        raise ValueError("Metric shapes do not align")
    if np.any(mask & (~np.isfinite(actual) | ~np.isfinite(predicted))):
        raise ValueError("Declared support contains unavailable values")
    rows = []
    for z, zone in enumerate(zones):
        active = mask[:, z]
        scores = _scores(actual[active, z], predicted[active, z], np.full(active.sum(), scales[z]))
        rows.extend(
            {
                **r,
                "aggregation": "per_zone",
                "zone_id": int(zone),
                "zone_count": int(r["value"] is not None),
            }
            for r in scores
        )
    expanded_scales = np.broadcast_to(scales, actual.shape)
    scores = _scores(actual[mask], predicted[mask], expanded_scales[mask])
    for r in scores:
        valid_zones = mask.any(axis=0)
        if r["metric"] == "mase":
            valid_zones &= np.isfinite(scales) & (scales > 0)
        rows.append(
            {**r, "aggregation": "pooled", "zone_id": None, "zone_count": int(valid_zones.sum())}
        )
    per_zone = pd.DataFrame(rows)
    for metric in METRICS:
        subset = per_zone[(per_zone.aggregation == "per_zone") & (per_zone.metric == metric)]
        defined = subset.value.notna()
        rows.append(
            {
                "metric": metric,
                "value": float(subset.loc[defined, "value"].mean()) if defined.any() else None,
                "undefined_reason": None if defined.any() else "no_defined_zones",
                "numerator": float(subset.loc[defined, "value"].sum()),
                "denominator": int(defined.sum()),
                "sample_count": int(subset.loc[defined, "sample_count"].sum()),
                "zone_count": int(defined.sum()),
                "aggregation": "macro",
                "zone_id": None,
            }
        )
    return pd.DataFrame(rows)
