"""One comprehensive local Phase04 verification; no training or selection."""

import copy
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.ml_data import verify_identity
from flowcast.forecasting.ml_inference import (
    frozen_model,
    inference_features,
    load_model,
    read_publication,
)
from flowcast.forecasting.ml_stage_c_contracts import EVALUATION, PREDICTION
from flowcast.forecasting.ml_stage_c_data import (
    FREEZE_HASH,
    ROOT,
    STAGE_B,
    accepted_freeze,
    panel_for,
)
from flowcast.forecasting.ml_stage_c_ledger import tasks
from flowcast.preprocessing.storage import file_digest


def close(actual, expected, label):
    if not np.isclose(actual, expected, rtol=1e-10, atol=1e-10, equal_nan=True):
        raise ValueError(f"Independent numerical control failed: {label}: {actual} != {expected}")


def manual_scores(ref, pred, mask):
    y = ref.actual.to_numpy(dtype=float, na_value=np.nan)[mask]
    p = np.asarray(pred)[mask]
    scale = ref.mase_scale.to_numpy()[mask]
    error = p - y
    usable = np.isfinite(scale) & (scale > 0)
    return {
        "mae": np.abs(error).mean(),
        "rmse": np.sqrt(np.mean(error**2)),
        "wape": np.abs(error).sum() / y.sum() if y.sum() > 0 else np.nan,
        "mase": np.mean(np.abs(error[usable]) / scale[usable]) if usable.any() else np.nan,
        "mean_signed_error": error.mean(),
    }


def main():
    start = perf_counter()
    config, model_root = accepted_freeze()
    ledger = json.loads((STAGE_B / "fit-ledger.json").read_text())
    original = json.loads((STAGE_B / "experiment-freeze-v1/fit-ledger.json").read_text())
    if len(ledger["entries"]) != 52 or ledger["stage_a_completed"] != 3:
        raise ValueError("Exactly55 total experimental attempts required at this completion")
    if any(v["status"] != "completed" for v in ledger["entries"].values()):
        raise ValueError("Unresolved experimental attempt")
    if any(ledger["entries"][k] != v for k, v in original["entries"].items()):
        raise ValueError("Accepted Stage B ledger evidence changed")
    planned = tasks(config)
    fit_results = []
    for task in planned:
        entry = ledger["entries"][task["id"]]
        if entry["task"] != task:
            raise ValueError("Refit task differs from frozen registry")
        path = ROOT / "fits" / task["id"] / "execution"
        m = read_publication(path)
        verify_identity(m["source_identity"])
        if json.loads((path.parent / "task.json").read_text()) != task:
            raise ValueError("Worker task publication differs from ledger")
        r = entry["result"]
        if (
            r != json.loads((path / "result.json").read_text())
            or r["memory"]["peak_rss_bytes"] > 8 * 1024**3
            or entry["wall_seconds"] > 3600
        ):
            raise ValueError("Refit result/resource contract violated")
        if r["roundtrip"]["max_absolute_difference"] > 1e-6:
            raise ValueError("Serialization mismatch")
        fit_results.append(
            {
                "key": task["key"],
                "rows": r["training_rows"],
                "fit_seconds": r["fit_seconds"],
                "wall_seconds": entry["wall_seconds"],
                "memory": r["memory"],
                "iterations": r["selected_iteration"],
            }
        )
    if sum(v.get("wall_seconds", 0) for v in ledger["entries"].values()) > 24 * 3600:
        raise ValueError("Cumulative fitting resource envelope exceeded")
    protected = []
    for root in (
        Path("data/processed/phase02-remediation-2025-v1"),
        Path("data/processed/phase03-test-v1"),
        Path("data/processed/phase04-baseline-2026-q1-v1"),
    ):
        m = read_publication(root)
        protected.append(
            {
                "path": str(root),
                "artifacts": len(m["artifact_hashes"]),
                "manifest_sha256": file_digest(root / "manifest.json"),
            }
        )
        if "months" in m:
            if file_digest(Path(m["reference"]["path"])) != m["reference"]["sha256"]:
                raise ValueError("Reference changed")
            for month in m["months"]:
                if file_digest(Path(month["source"])) != month["sha256"]:
                    raise ValueError("Retained raw source changed")
    read_publication(ROOT / "refitted-models-v1")
    fitted = json.loads((ROOT / "refitted-models-v1/models.json").read_text())["models"]
    numerical = []
    inference = []
    summaries = {}
    for experiment, name in (("A", "historical-comparison-v1"), ("B", "generalization-v1")):
        root = ROOT / name
        manifest = read_publication(root)
        verify_identity(manifest["source_identity"], ROOT / "code-snapshots" / experiment)
        if (
            manifest["freeze_sha256"] != FREEZE_HASH
            or manifest["primary_model"] != "ML03"
            or manifest["preselected_statistical_comparator"] != "B05"
        ):
            raise ValueError("Evaluation changed frozen selection")
        panel = panel_for(experiment)
        cutoff = pd.Timestamp("2025-09-01T04:00Z" if experiment == "A" else "2026-01-01T05:00Z")
        evaluation_start = pd.Timestamp(
            "2025-11-01T04:00Z" if experiment == "A" else "2026-01-01T05:00Z"
        )
        evaluation_end = pd.Timestamp(
            "2026-01-01T05:00Z" if experiment == "A" else "2026-04-01T04:00Z"
        )
        training = panel.values[panel.times < cutoff]
        metrics = pd.read_parquet(root / "metrics.parquet")
        for h in (1, 3, 6, 24):
            ref = pd.read_parquet(root / f"reference-h{h:02}.parquet")
            expected_times = pd.date_range(
                evaluation_start + pd.Timedelta(hours=h - 1),
                evaluation_end,
                freq="h",
                inclusive="left",
            )
            expected = pd.MultiIndex.from_product(
                [expected_times, panel.zones], names=["target_timestamp_utc", "zone_id"]
            )
            if (
                not ref.set_index(["target_timestamp_utc", "zone_id"]).index.equals(expected)
                or not (ref.origin_utc == ref.target_timestamp_utc - pd.Timedelta(hours=h)).all()
            ):
                raise ValueError("Evaluation schedule/context keys differ")
            target = ref.target_available.to_numpy()
            for suffix, label in (("", "final"), ("_native", "native")):
                mask = (
                    target
                    & np.isfinite(ref[[f"B{i:02}{suffix}" for i in range(7)]])
                    .all(axis=1)
                    .to_numpy()
                )
                if not np.array_equal(mask, ref[f"common_{label}_support"]):
                    raise ValueError("Common support reconstruction differs")
            # Independent per-zone seasonal scale calculation on representative zones.
            for index in (0, 100, 262):
                y = training[:, index]
                valid = np.isfinite(y[168:]) & np.isfinite(y[:-168])
                scale = np.abs(y[168:][valid] - y[:-168][valid]).mean() if valid.any() else np.nan
                if scale == 0:
                    scale = np.nan
                close(ref.mase_scale.iloc[index], scale, f"{experiment} scale zone{index + 1}")
            for family in ("ML01", "ML02", "ML03"):
                path = root / f"predictions-h{h:02}-{family}.parquet"
                if (
                    pq.read_schema(path).remove_metadata() != PREDICTION
                    or pq.read_schema(
                        root / f"evaluation-h{h:02}-{family}.parquet"
                    ).remove_metadata()
                    != EVALUATION
                ):
                    raise ValueError("Typed prediction/evaluation schema changed")
                prediction = pd.read_parquet(path)
                if not prediction[
                    ["zone_id", "origin_utc", "target_timestamp_utc", "horizon_hours"]
                ].equals(ref[["zone_id", "origin_utc", "target_timestamp_utc", "horizon_hours"]]):
                    raise ValueError("Prediction/reference keys differ")
                if (
                    prediction.fallback_used.any()
                    or not prediction.prediction_available.all()
                    or not np.array_equal(
                        prediction.prediction, np.maximum(0, prediction.raw_prediction)
                    )
                    or not np.array_equal(prediction.clipped, prediction.raw_prediction < 0)
                ):
                    raise ValueError("Point prediction/raw/clipping/fallback contract changed")
                if h in (1, 24):
                    for mode, column, mask in (
                        ("final_common", "prediction", ref.common_final_support.to_numpy()),
                        (
                            "native_common",
                            "native_prediction",
                            ref.common_native_support.to_numpy(),
                        ),
                    ):
                        expected_scores = manual_scores(ref, prediction[column], mask)
                        selected = metrics[
                            (metrics.model_id == family)
                            & (metrics.horizon == h)
                            & (metrics.scoring_mode == mode)
                            & (metrics.aggregation == "pooled")
                        ].set_index("metric")
                        for metric, value in expected_scores.items():
                            close(
                                selected.loc[metric, "value"],
                                value,
                                f"{experiment}/{family}/h{h}/{mode}/{metric}",
                            )
                        numerical.append(
                            {
                                "experiment": experiment,
                                "model": family,
                                "horizon": h,
                                "mode": mode,
                                "metrics_checked": 5,
                            }
                        )
                key = f"{family}-h{h:02}"
                model = (
                    frozen_model(config, model_root, key, Path("data/raw/taxi_zone_lookup.csv"))
                    if experiment == "A"
                    else load_model(
                        ROOT / fitted[key]["path"], Path("data/raw/taxi_zone_lookup.csv")
                    )
                )
                origin = ref.origin_utc.iloc[0]
                features = inference_features(
                    model, panel, origin, issued_at=origin + pd.Timedelta(hours=1)
                )
                raw = model.estimator.predict(features).raw_prediction.to_numpy()
                if not np.allclose(
                    raw, prediction.raw_prediction.iloc[: len(panel.zones)], atol=1e-6, rtol=1e-6
                ):
                    raise ValueError("Inference and published prediction differ")
                if experiment == "B":
                    expected_rows = int(
                        panel.available[
                            (panel.times >= panel.times[0] + pd.Timedelta(hours=h))
                            & (panel.times < cutoff)
                        ].sum()
                    )
                    if model.manifest["fitting"]["samples"] != expected_rows:
                        raise ValueError("Full eligible2025 training population changed")
                inference.append(
                    {
                        "experiment": experiment,
                        "key": key,
                        "rows": len(raw),
                        "max_abs_difference": float(
                            np.max(
                                np.abs(raw - prediction.raw_prediction.iloc[: len(raw)].to_numpy())
                            )
                        ),
                    }
                )
                if h == 1 and family == "ML03":
                    perturbed = copy.copy(panel)
                    perturbed.values = panel.values.copy()
                    future = panel.times > origin
                    perturbed.values[future] = np.where(
                        np.isfinite(perturbed.values[future]),
                        perturbed.values[future] + 10000,
                        np.nan,
                    )
                    pd.testing.assert_frame_equal(
                        features,
                        inference_features(
                            model, perturbed, origin, issued_at=origin + pd.Timedelta(hours=1)
                        ),
                    )
            if h in (1, 24):
                expected_scores = manual_scores(ref, ref.B05, ref.common_final_support.to_numpy())
                selected = metrics[
                    (metrics.model_id == "B05")
                    & (metrics.horizon == h)
                    & (metrics.scoring_mode == "final_common")
                    & (metrics.aggregation == "pooled")
                ].set_index("metric")
                for metric, value in expected_scores.items():
                    close(selected.loc[metric, "value"], value, f"{experiment}/B05/h{h}/{metric}")
        q = pd.read_parquet(root / "quantile-intervals.parquet")
        qmetrics = (
            pd.read_parquet(root / "uncertainty-metrics.parquet")
            .query("aggregation=='pooled'")
            .iloc[0]
        )
        raw = q[[f"raw_q{x}" for x in (10, 50, 90)]].to_numpy()
        final = np.sort(np.maximum(raw, 0), axis=1)
        finite = np.isfinite(raw).all(axis=1)
        final[~finite] = np.nan
        np.testing.assert_array_equal(final, q[[f"final_q{x}" for x in (10, 50, 90)]].to_numpy())
        y = q.actual.to_numpy(dtype=float, na_value=np.nan)
        mask = finite & np.isfinite(y)
        for i, alpha in enumerate((0.1, 0.5, 0.9)):
            for label, values in (("raw", raw), ("final", final)):
                residual = y[mask] - values[mask, i]
                close(
                    qmetrics[f"{label}_pinball_q{int(alpha * 100)}"],
                    np.mean(residual * (alpha - (residual < 0))),
                    f"{experiment} pinball {label}/{alpha}",
                )
            key = f"U01-q{int(alpha * 100):02}"
            model = (
                frozen_model(config, model_root, key, Path("data/raw/taxi_zone_lookup.csv"))
                if experiment == "A"
                else load_model(ROOT / fitted[key]["path"], Path("data/raw/taxi_zone_lookup.csv"))
            )
            origin = q.origin_utc.iloc[0]
            features = inference_features(
                model, panel, origin, issued_at=origin + pd.Timedelta(hours=1)
            )
            np.testing.assert_allclose(
                model.estimator.predict(features).raw_prediction,
                raw[: len(panel.zones), i],
                rtol=1e-6,
                atol=1e-6,
            )
        coverage = np.mean((final[mask, 0] <= y[mask]) & (y[mask] <= final[mask, 2]))
        width = np.mean(final[mask, 2] - final[mask, 0])
        close(qmetrics.coverage, coverage, f"{experiment} interval coverage")
        close(qmetrics.mean_width, width, f"{experiment} interval width")
        summaries[experiment] = {
            "interval_coverage": coverage,
            "mean_width": width,
            "targets": int(mask.sum()),
        }
    record = {
        "version": "phase04-local-verification-v1",
        "completed_at_utc": now(),
        "seconds": perf_counter() - start,
        "freeze_sha256": FREEZE_HASH,
        "total_experimental_calls": 55,
        "stage_C_completed": 15,
        "protected_publications": protected,
        "refit_resources": fit_results,
        "independent_metric_controls": numerical,
        "inference_checks": inference,
        "uncertainty": summaries,
        "future_perturbation_checks": 2,
        "method": (
            "Independent numpy losses/scales/order/coverage; "
            "exact keys/schemas/hashes/source snapshots; no training"
        ),
    }
    write_json(Path("data/tmp/phase04-stage-c/local-verification.json"), record)
    print(
        json.dumps(
            {
                "status": "passed",
                "seconds": record["seconds"],
                "inference_checks": len(inference),
                "metric_controls": len(numerical),
                "total_experimental_calls": 55,
            }
        )
    )


if __name__ == "__main__":
    main()
