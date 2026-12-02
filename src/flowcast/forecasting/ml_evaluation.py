"""Declared supports, baseline controls and point-model diagnostics for Phase 04."""

import numpy as np
import pandas as pd

from flowcast.forecasting.metrics import seasonal_scales, summarize
from flowcast.forecasting.models import BaselineState, fit, mean_available


def activity(training):
    means = mean_available(training)
    return np.select(
        [~np.isfinite(means), means == 0, means <= 1, means <= 10],
        ["no_training_observation", "zero", "(0,1]", "(1,10]"],
        default=">10",
    )


def baseline_reference(panel, fold, horizon):
    train = (panel.times >= fold.fit_start) & (panel.times < fold.fit_end)
    fitted = fit(panel.values[train], panel.times[train])
    state = BaselineState(fitted, alpha=1.0)
    scales = seasonal_scales(panel.values[train])
    groups = activity(panel.values[train])
    targets = panel.times[
        (panel.times >= fold.fit_end + pd.Timedelta(hours=horizon - 1))
        & (panel.times < fold.evaluation_end)
    ]
    origins = targets - pd.Timedelta(hours=horizon)
    positions = {t: i for i, t in enumerate(origins)}
    models = [f"B{i:02}" for i in range(7)]
    native = np.empty((len(models), len(targets), len(panel.zones)))
    final = np.empty_like(native)
    failures = 0
    fallback = np.zeros(len(models), dtype=int)
    for t, values in zip(panel.times, panel.values, strict=True):
        if t > origins[-1]:
            break
        state.update(t, values)
        if t in positions:
            i = positions[t]
            for m, model in enumerate(models):
                p = state.predict(model, targets[i])
                native[m, i], final[m, i] = p.native, p.final
                failures += int(p.failed.sum())
                fallback[m] += int((p.fallback > 0).sum())
    if failures:
        raise ValueError("Statistical control failure blocks selection")
    ti = panel.times.get_indexer(targets)
    actual = panel.values[ti]
    frame = pd.MultiIndex.from_product(
        [targets, panel.zones], names=["target_timestamp_utc", "zone_id"]
    ).to_frame(index=False)
    frame["origin_utc"] = frame.target_timestamp_utc - pd.Timedelta(hours=horizon)
    frame["horizon_hours"] = np.int16(horizon)
    frame["actual"] = pd.array(actual.reshape(-1), dtype="Int64")
    frame["target_available"] = np.isfinite(actual).reshape(-1)
    frame["mase_scale"] = np.tile(scales, len(targets))
    frame["activity_group"] = np.tile(groups, len(targets))
    frame["common_final_support"] = (np.isfinite(actual) & np.isfinite(final).all(axis=0)).reshape(
        -1
    )
    frame["common_native_support"] = (
        np.isfinite(actual) & np.isfinite(native).all(axis=0)
    ).reshape(-1)
    for m, model in enumerate(models):
        frame[model] = final[m].reshape(-1)
        frame[model + "_native"] = native[m].reshape(-1)
    return frame, {
        "fallback_counts": dict(zip(models, fallback.tolist(), strict=True)),
        "failures": failures,
        "alpha": 1.0,
        "preselected_comparator": "B05",
    }


def assert_alignment(features, reference):
    columns = ["zone_id", "origin_utc", "target_timestamp_utc", "horizon_hours"]
    if len(features) != len(reference) or any(
        not np.array_equal(features[c], reference[c]) for c in columns
    ):
        raise ValueError("Evaluation keys do not align with declared common support")


def point_metrics(reference, prediction, *, native=False):
    column = "common_native_support" if native else "common_final_support"
    pred = np.asarray(prediction, dtype=float)
    support = reference[column].to_numpy(dtype=bool)
    if np.any(~np.isfinite(pred[reference.target_available])):
        raise ValueError("Unavailable candidate prediction; selection suspended")
    zones = np.sort(reference.zone_id.unique())
    actual = reference.actual.to_numpy(dtype=float, na_value=np.nan).reshape(-1, len(zones))
    values = pred.reshape(actual.shape)
    scales = reference.mase_scale.to_numpy()[: len(zones)]
    return summarize(actual, values, scales, zones, support.reshape(actual.shape))


def clipping_diagnostics(reference, prediction):
    raw = prediction.raw_prediction.to_numpy(dtype=float)
    rows = []
    for group in ["all", *sorted(reference.activity_group.unique())]:
        mask = (
            np.ones(len(raw), dtype=bool)
            if group == "all"
            else (reference.activity_group.to_numpy() == group)
        )
        negative = mask & np.isfinite(raw) & (raw < 0)
        count = int(mask.sum())
        rows.append(
            {
                "activity_group": group,
                "scheduled": count,
                "raw_negative_count": int(negative.sum()),
                "clipping_rate": float(negative.sum() / count) if count else None,
                "negative_magnitude_sum": float(-raw[negative].sum()),
                "negative_magnitude_max": float(-raw[negative].min()) if negative.any() else 0,
                "native_available": int(prediction.native_prediction_available[mask].sum()),
                "final_available": int(prediction.prediction_available[mask].sum()),
            }
        )
    return rows


def select_development(records):
    for fold in ("D1", "D2"):
        signatures = {
            (r["result"]["sample_count"], r["result"].get("support_sha256"))
            for r in records
            if r["task"]["fold"] == fold and "result" in r
        }
        if len(signatures) != 1:
            raise ValueError("Candidate supports differ within a fold")
    selections = {}
    for family in ("ML01", "ML02", "ML03"):
        candidates = {}
        for r in records:
            t = r["task"]
            if t["model_id"] == family:
                candidates.setdefault(t["candidate"], []).append(r)
        expected = {"R01", "R02", "R03"} if family == "ML01" else {"T1", "T2", "T3"}
        if set(candidates) != expected:
            raise ValueError("Incomplete development candidate registry")
        scores = []
        for name, items in candidates.items():
            if len(items) != 2 or {r["task"]["fold"] for r in items} != {"D1", "D2"}:
                raise ValueError("Both development folds are mandatory")
            if any(r["status"] != "completed" for r in items):
                raise ValueError("Failed candidate blocks selection")
            denominator = sum(r["result"]["sample_count"] for r in items)
            if not denominator:
                raise ValueError("Empty candidate selection support")
            scores.append(
                {
                    "candidate": name,
                    "mae": sum(r["result"]["absolute_error_sum"] for r in items) / denominator,
                    "sample_count": denominator,
                }
            )
        winner = min(scores, key=lambda r: (r["mae"], r["candidate"]))
        chosen = candidates[winner["candidate"]]
        selection = {
            "model_id": family,
            **winner,
            "candidates": scores,
            "feature_set": "F03",
            "horizon": 1,
        }
        if family != "ML01":
            best = {r["task"]["fold"]: r["result"]["selected_iteration"] for r in chosen}
            selection.update(
                {
                    "best_iterations": best,
                    "fixed_iterations": int(np.ceil(np.median(list(best.values())))),
                }
            )
        selections[family] = selection
    return selections
