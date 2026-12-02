"""One statistical fit and causal replay shared across final-validation horizons."""

from pathlib import Path

import numpy as np
import pandas as pd

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.metrics import seasonal_scales
from flowcast.forecasting.ml_evaluation import activity, point_metrics
from flowcast.forecasting.models import BaselineState, fit
from flowcast.forecasting.protocol import boundary
from flowcast.preprocessing.storage import file_digest


def publish_validation_references(panel, fold, root):
    root = Path(root) / "references"
    statistics = root / "A-statistics-v1"
    if (statistics / "manifest.json").exists():
        return
    if fold.name != "A" or fold.evaluation_end > boundary("2025-11-01"):
        raise ValueError("Only approved historical validation may be published")
    statistics.mkdir(parents=True, exist_ok=False)
    training = (panel.times >= fold.fit_start) & (panel.times < fold.fit_end)
    fitted = fit(panel.values[training], panel.times[training])
    scales, groups = seasonal_scales(panel.values[training]), activity(panel.values[training])
    np.savez(
        statistics / "statistics.npz",
        zone_mean=fitted.zone_mean,
        calendar_mean=fitted.calendar_mean,
        mase_scales=scales,
        activity=groups,
        zones=panel.zones,
    )
    state = BaselineState(fitted, 1.0)
    schedules, native, final = {}, {}, {}
    fallback = {h: np.zeros(7, dtype=int) for h in (1, 3, 6, 24)}
    for h in fallback:
        schedules[h] = panel.times[
            (panel.times >= fold.fit_end + pd.Timedelta(hours=h - 1))
            & (panel.times < fold.evaluation_end)
        ]
        shape = (7, len(schedules[h]), len(panel.zones))
        native[h], final[h] = np.full(shape, np.nan), np.full(shape, np.nan)
    first_origin = fold.fit_end - pd.Timedelta(hours=1)
    for timestamp, observation in zip(panel.times, panel.values, strict=True):
        if timestamp > fold.evaluation_end - pd.Timedelta(hours=2):
            break
        state.update(timestamp, observation)
        if timestamp < first_origin:
            continue
        i = int((timestamp - first_origin) / pd.Timedelta(hours=1))
        for h in fallback:
            if i >= len(schedules[h]):
                continue
            for m in range(7):
                p = state.predict(f"B{m:02}", schedules[h][i])
                if p.failed.any():
                    raise ValueError("Baseline failure blocks comparison")
                native[h][m, i], final[h][m, i] = p.native, p.final
                fallback[h][m] += (p.fallback > 0).sum()
    for h, targets in schedules.items():
        actual = panel.values[panel.times.get_indexer(targets)]
        frame = pd.MultiIndex.from_product(
            [targets, panel.zones], names=["target_timestamp_utc", "zone_id"]
        ).to_frame(index=False)
        frame["origin_utc"] = frame.target_timestamp_utc - pd.Timedelta(hours=h)
        frame["horizon_hours"] = np.int16(h)
        frame["actual"] = pd.array(actual.reshape(-1), dtype="Int64")
        frame["target_available"] = np.isfinite(actual).reshape(-1)
        frame["mase_scale"] = np.tile(scales, len(targets))
        frame["activity_group"] = np.tile(groups, len(targets))
        frame["common_final_support"] = (
            np.isfinite(actual) & np.isfinite(final[h]).all(axis=0)
        ).reshape(-1)
        frame["common_native_support"] = (
            np.isfinite(actual) & np.isfinite(native[h]).all(axis=0)
        ).reshape(-1)
        for m in range(7):
            frame[f"B{m:02}"] = final[h][m].reshape(-1)
            frame[f"B{m:02}_native"] = native[h][m].reshape(-1)
        destination = root / f"A-h{h:02}"
        destination.mkdir(exist_ok=False)
        frame.to_parquet(destination / "reference.parquet", index=False)
        metrics = pd.concat(
            [point_metrics(frame, frame[f"B{m:02}"]).assign(model_id=f"B{m:02}") for m in range(7)],
            ignore_index=True,
        )
        metrics.to_parquet(destination / "metrics.parquet", index=False)
        write_json(
            destination / "manifest.json",
            {
                "version": "phase04-reference-v1",
                "fold": "A",
                "horizon": h,
                "input_provenance": panel.provenance,
                "metadata": {
                    "alpha": 1.0,
                    "preselected_comparator": "B05",
                    "fallback_counts": fallback[h].tolist(),
                },
                "artifact_hashes": {
                    n: file_digest(destination / n)
                    for n in ("reference.parquet", "metrics.parquet")
                },
            },
        )
    write_json(
        statistics / "manifest.json",
        {
            "version": "phase04-statistics-v1",
            "completed_at_utc": now(),
            "fit_start": str(fold.fit_start),
            "fit_end": str(fold.fit_end),
            "training_end_label": str(fitted.training_end),
            "input_provenance": panel.provenance,
            "alpha": 1.0,
            "preselected_comparator": "B05",
            "statistics_sha256": file_digest(statistics / "statistics.npz"),
        },
    )
