"""Frozen marginal quantile rearrangement and explicitly denominated diagnostics."""

import numpy as np
import pandas as pd

QUANTILES = np.array([0.1, 0.5, 0.9])


def postprocess(raw):
    raw = np.asarray(raw, dtype=float)
    if raw.ndim != 2 or raw.shape[1] != 3:
        raise ValueError("Exactly three ordered quantile columns are required")
    valid = np.isfinite(raw).all(axis=1)
    constrained = np.where(np.isfinite(raw), np.maximum(0, raw), np.nan)
    rearranged = np.where(valid[:, None], np.sort(constrained, axis=1), np.nan)
    crossing = valid & ((raw[:, 0] > raw[:, 1]) | (raw[:, 1] > raw[:, 2]))
    magnitude = np.where(
        valid, np.maximum(raw[:, 0] - raw[:, 1], 0) + np.maximum(raw[:, 1] - raw[:, 2], 0), np.nan
    )
    return constrained, rearranged, valid, crossing, magnitude


def uncertainty_metrics(reference, raw):
    constrained, final, valid, crossing, magnitude = postprocess(raw)
    y = reference.actual.to_numpy(dtype=float, na_value=np.nan)
    available = np.isfinite(y)
    masks = [("pooled", "all", np.ones(len(y), dtype=bool))]
    for column, aggregation in (
        ("zone_id", "per_zone"),
        ("activity_group", "activity"),
        ("borough", "borough"),
    ):
        if column in reference:
            masks += [
                (aggregation, str(value), (reference[column] == value).to_numpy())
                for value in sorted(reference[column].unique())
            ]
    rows = []
    for aggregation, group, mask in masks:
        scored = mask & valid & available
        n = int(scored.sum())
        row = {
            "aggregation": aggregation,
            "group": group,
            "scheduled": int(mask.sum()),
            "interval_available": int((mask & valid).sum()),
            "sample_count": n,
            "coverage": float(
                ((final[scored, 0] <= y[scored]) & (y[scored] <= final[scored, 2])).mean()
            )
            if n
            else None,
            "mean_width": float((final[scored, 2] - final[scored, 0]).mean()) if n else None,
            "raw_crossing_count": int((scored & crossing).sum()),
            "raw_crossing_rate": float(crossing[scored].mean()) if n else None,
            "raw_crossing_magnitude_mean": float(magnitude[scored].mean()) if n else None,
            "postprocessed_crossing_count": 0,
            "undefined_reason": None if n else "empty_scoring_support",
        }
        for i, quantile in enumerate(QUANTILES):
            name = f"q{int(quantile * 100):02}"
            for label, prediction in (("raw", raw), ("final", final)):
                residual = y[scored] - prediction[scored, i]
                loss = residual * (quantile - (residual < 0))
                row[f"{label}_pinball_{name}"] = float(loss.mean()) if n else None
            negative = mask & np.isfinite(raw[:, i]) & (raw[:, i] < 0)
            row[f"negative_{name}"] = int(negative.sum())
            row[f"available_{name}"] = int((mask & np.isfinite(raw[:, i])).sum())
        row["mean_pinball"] = (
            float(np.mean([row[f"final_pinball_q{int(q * 100):02}"] for q in QUANTILES]))
            if n
            else None
        )
        rows.append(row)
    frame = pd.DataFrame(rows)
    zones = frame[(frame.aggregation == "per_zone") & frame.sample_count.gt(0)]
    if not zones.empty:
        macro = {
            "aggregation": "macro",
            "group": "defined_zones",
            "sample_count": int(zones.sample_count.sum()),
            "zone_count": len(zones),
            "coverage": float(zones.coverage.mean()),
            "mean_width": float(zones.mean_width.mean()),
            "mean_pinball": float(zones.mean_pinball.mean()),
        }
        frame = pd.concat([frame, pd.DataFrame([macro])], ignore_index=True)
    return frame, {
        "raw": raw,
        "constrained": constrained,
        "final": final,
        "interval_available": valid,
        "raw_crossing": crossing,
        "raw_crossing_magnitude": magnitude,
    }
