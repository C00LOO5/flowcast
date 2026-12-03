"""Frozen A/B evaluation and descriptive error diagnostics, without model selection."""

import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.metrics import summarize
from flowcast.forecasting.ml_data import source_identity, verify_identity
from flowcast.forecasting.ml_evaluation import assert_alignment, clipping_diagnostics
from flowcast.forecasting.ml_inference import frozen_model, load_model, read_publication
from flowcast.forecasting.ml_stage_c_contracts import (
    EVALUATION,
    PREDICTION,
    scoring_rows,
    write_rows,
)
from flowcast.forecasting.ml_stage_c_data import (
    FREEZE_HASH,
    ROOT,
    STAGE_B,
    A,
    B,
    accepted_freeze,
    cache_paths,
    materialize,
    panel_for,
)
from flowcast.forecasting.ml_stage_c_ledger import tasks
from flowcast.forecasting.ml_stage_c_reference import (
    generalization_references,
    historical_reference,
)
from flowcast.forecasting.ml_uncertainty import uncertainty_metrics
from flowcast.preprocessing.storage import file_digest


def publish_refitted_models(root=ROOT):
    root = Path(root)
    config, _ = accepted_freeze()
    ledger = json.loads((STAGE_B / "fit-ledger.json").read_text())
    models = {}
    for task in tasks(config):
        entry = ledger["entries"][task["id"]]
        if entry["status"] != "completed" or entry["task"] != task:
            raise ValueError("Every frozen full-year refit must be complete")
        path = root / "fits" / task["id"] / "execution"
        read_publication(path)
        result = json.loads((path / "result.json").read_text())
        if (
            result != entry["result"]
            or file_digest(path / "model/manifest.json") != result["model_manifest_sha256"]
        ):
            raise ValueError("Refit result/ledger/model identity mismatch")
        model = load_model(path / "model", Path("data/raw/taxi_zone_lookup.csv"))
        fitted = model.manifest["fitting"]["dataset"]
        scopes = fitted["input_provenance"]["publications"]
        if (
            model.manifest["configuration"] != task["configuration"]
            or fitted["role"] != "training"
            or fitted["feature_contract"] != config["feature_contract"]
            or pd.Timestamp(fitted["fit_end"]) != B.fit_end
            or pd.Timestamp(fitted["fit_start"]) != B.fit_start
            or len(scopes) != 1
            or scopes[0]["periods"] != [f"2025-{month:02}" for month in range(1, 13)]
            or scopes[0]["manifest_sha256"]
            != config["input_provenance"]["publications"][0]["manifest_sha256"]
        ):
            raise ValueError("Full-year fitted scope/configuration mismatch")
        if task["model_id"] == "ML01":
            verify_identity(model.manifest["fitting"]["training_engine_source_identity"])
        models[task["key"]] = {
            "path": (path / "model").relative_to(root).as_posix(),
            "manifest_sha256": model.digest,
            "configuration": task["configuration"],
            "transform_sha256": model.manifest["artifact_hashes"]["transform.json"],
        }
    destination = root / "refitted-models-v1"
    destination.mkdir(exist_ok=False)
    write_json(
        destination / "models.json",
        {
            "version": "phase04-refitted-models-v1",
            "models": models,
            "freeze_sha256": FREEZE_HASH,
            "fit_end": str(B.fit_end),
        },
    )
    (destination / "fit-ledger.json").write_bytes((STAGE_B / "fit-ledger.json").read_bytes())
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-refitted-models-v1",
            "completed_at_utc": now(),
            "freeze_sha256": FREEZE_HASH,
            "source_identity": source_identity(
                [
                    "src/flowcast/forecasting/ml_stage_c_evaluation.py",
                    "src/flowcast/forecasting/ml_stage_c_data.py",
                    "src/flowcast/forecasting/ml_stage_c_ledger.py",
                ]
            ),
            "artifact_hashes": {
                n: file_digest(destination / n) for n in ("models.json", "fit-ledger.json")
            },
        },
    )
    return models


def predict_batches(model, features):
    return pd.concat(
        [
            model.estimator.predict(features.iloc[i : i + 65536])
            for i in range(0, len(features), 65536)
        ],
        ignore_index=True,
    )


def score_horizon(reference, predictions, horizon, metadata):
    metrics, coverage, clipping, paired, diagnostics = [], [], [], [], []
    for prediction in predictions.values():
        assert_alignment(prediction, reference)
        if not prediction.prediction_available.all():
            raise ValueError("ML prediction failure blocks evaluation acceptance")
    target = reference.target_available.to_numpy()
    zones = np.sort(reference.zone_id.unique())
    actual = reference.actual.to_numpy(dtype=float, na_value=np.nan)
    scales = reference.mase_scale.to_numpy()[: len(zones)]
    scores = {}
    for model in [*[f"B{i:02}" for i in range(7)], "ML01", "ML02", "ML03"]:
        statistical = model.startswith("B")
        final = (
            reference[model].to_numpy() if statistical else predictions[model].prediction.to_numpy()
        )
        native = (
            reference[model + "_native"].to_numpy()
            if statistical
            else predictions[model].native_prediction.to_numpy()
        )
        for mode, value, mask in (
            ("final_common", final, reference.common_final_support.to_numpy()),
            ("native_common", native, reference.common_native_support.to_numpy()),
            ("final_own", final, target & np.isfinite(final)),
            ("native_own", native, target & np.isfinite(native)),
        ):
            table = summarize(
                actual.reshape(-1, len(zones)),
                value.reshape(-1, len(zones)),
                scales,
                zones,
                mask.reshape(-1, len(zones)),
            )
            metrics.append(table.assign(model_id=model, horizon=horizon, scoring_mode=mode))
        native_available, final_available = np.isfinite(native), np.isfinite(final)
        common = reference.common_final_support.to_numpy()
        scores[model] = float(np.abs(final[common] - actual[common]).mean())
        coverage.append(
            {
                "model_id": model,
                "horizon": horizon,
                "scheduled": len(reference),
                "target_available": int(target.sum()),
                "native_available": int(native_available.sum()),
                "final_available": int(final_available.sum()),
                "native_coverage": float(native_available.mean()),
                "final_coverage": float(final_available.mean()),
                "native_target_available": int((native_available & target).sum()),
                "final_target_available": int((final_available & target).sum()),
                "model_failures": 0,
                "fallback_count": metadata["fallback_counts"][int(model[1:])] if statistical else 0,
                "common_final_count": int(common.sum()),
                "common_native_count": int(reference.common_native_support.sum()),
                "boundary_excluded_keys": (horizon - 1) * len(zones),
            }
        )
        if not statistical:
            raw = predictions[model].raw_prediction.to_numpy()
            for row in clipping_diagnostics(reference, predictions[model]):
                group = row["activity_group"]
                mask = (
                    target
                    if group == "all"
                    else target & reference.activity_group.eq(group).to_numpy()
                )
                negatives = mask & np.isfinite(raw) & (raw < 0)
                clipping.append(
                    {
                        **row,
                        "model_id": model,
                        "horizon": horizon,
                        "target_available_denominator": int(mask.sum()),
                        "target_available_negative_count": int(negatives.sum()),
                        "target_available_clipping_rate": float(negatives.sum() / mask.sum())
                        if mask.any()
                        else None,
                    }
                )
        local = reference.target_timestamp_utc.dt.tz_convert("America/New_York")
        rows = pd.DataFrame(
            {
                "activity_group": reference.activity_group,
                "borough": reference.borough,
                "month": local.dt.strftime("%Y-%m"),
                "weekday": local.dt.day_of_week,
                "hour": local.dt.hour,
                "error": final - actual,
                "absolute_error": np.abs(final - actual),
                "squared_error": (final - actual) ** 2,
                "actual": actual,
            }
        ).loc[common]
        for columns in (["activity_group"], ["borough"], ["month"], ["weekday", "hour"]):
            summary = (
                rows.groupby(columns, dropna=False)
                .agg(
                    sample_count=("error", "size"),
                    mae=("absolute_error", "mean"),
                    mean_signed_error=("error", "mean"),
                    mean_squared_error=("squared_error", "mean"),
                    actual_sum=("actual", "sum"),
                    absolute_error_sum=("absolute_error", "sum"),
                )
                .reset_index()
            )
            summary["rmse"] = np.sqrt(summary.mean_squared_error)
            summary["wape"] = summary.absolute_error_sum / summary.actual_sum.replace(0, np.nan)
            diagnostics.append(
                summary.assign(model_id=model, horizon=horizon, aggregation="_".join(columns))
            )
    for model in ("ML01", "ML02", "ML03"):
        for control in [f"B{i:02}" for i in range(7)]:
            difference = scores[control] - scores[model]
            paired.append(
                {
                    "model_id": model,
                    "horizon": horizon,
                    "control": control,
                    "absolute_mae_improvement": difference,
                    "relative_mae_improvement": difference / scores[control]
                    if scores[control] > 0
                    else None,
                    "undefined_reason": None if scores[control] > 0 else "zero_control_mae",
                    "sample_count": int(reference.common_final_support.sum()),
                }
            )
    return {
        "metrics": pd.concat(metrics, ignore_index=True),
        "coverage": pd.DataFrame(coverage),
        "clipping": pd.DataFrame(clipping),
        "paired": pd.DataFrame(paired),
        "diagnostics": pd.concat(diagnostics, ignore_index=True),
    }


def evaluate_experiment(experiment, root=ROOT):
    if experiment not in ("A", "B"):
        raise ValueError("Unknown frozen experiment")
    root = Path(root)
    config, model_root = accepted_freeze()
    destination = root / ("historical-comparison-v1" if experiment == "A" else "generalization-v1")
    destination.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    panel = panel_for(experiment)
    fold = A if experiment == "A" else B
    start = pd.Timestamp("2025-11-01T04:00Z") if experiment == "A" else B.fit_end
    if experiment == "B":
        read_publication(root / "refitted-models-v1")
        fitted = json.loads((root / "refitted-models-v1/models.json").read_text())["models"]
        references, metadata = generalization_references(panel, root)
    else:
        references, metadata = {}, {}

    def get_model(key):
        if experiment == "A":
            return frozen_model(config, model_root, key, Path("data/raw/taxi_zone_lookup.csv"))
        item = fitted[key]
        model_path = (root / item["path"]).resolve()
        if not model_path.is_relative_to(root.resolve()):
            raise ValueError("Refitted model path must remain inside its publication")
        model = load_model(model_path, Path("data/raw/taxi_zone_lookup.csv"))
        if (
            model.digest != item["manifest_sha256"]
            or model.manifest["configuration"] != item["configuration"]
        ):
            raise ValueError("Refitted bundle identity mismatch")
        return model

    tables = {name: [] for name in ("metrics", "coverage", "clipping", "paired", "diagnostics")}
    model_hashes = {}
    for h in (1, 3, 6, 24):
        paths = cache_paths(panel, root, h, start, fold.evaluation_end)
        data = materialize(panel, paths, fold, "evaluation", h, evaluation_start=start)
        if experiment == "A":
            references[h], metadata[h] = historical_reference(panel, h)
        ref = references[h]
        assert_alignment(data.features, ref)
        if not np.array_equal(
            data.labels.actual.to_numpy(dtype=float, na_value=np.nan),
            ref.actual.to_numpy(dtype=float, na_value=np.nan),
            equal_nan=True,
        ):
            raise ValueError("Scoring targets differ from causal-dataset labels")
        predictions = {}
        for family in ("ML01", "ML02", "ML03"):
            key = f"{family}-h{h:02}"
            model = get_model(key)
            prediction = predict_batches(model, data.features)
            prediction["model_id"], prediction["experiment_id"] = family, experiment
            prediction["model_bundle_sha256"] = model.digest
            prediction["freeze_sha256"] = FREEZE_HASH
            prediction["target_policy"] = "baseline"
            prediction["input_policy"] = "baseline"
            prediction["schema_version"] = "phase04-predictions-v1"
            prediction["split"] = "historical_comparison" if experiment == "A" else "generalization"
            write_rows(
                prediction, destination / f"predictions-h{h:02}-{family}.parquet", PREDICTION
            )
            write_rows(
                scoring_rows(prediction, ref),
                destination / f"evaluation-h{h:02}-{family}.parquet",
                EVALUATION,
            )
            predictions[family] = prediction
            model_hashes[key] = model.digest
        ref.to_parquet(destination / f"reference-h{h:02}.parquet", index=False)
        scores = score_horizon(ref, predictions, h, metadata[h])
        for name, value in scores.items():
            tables[name].append(value)
        if h == 1:
            raw = []
            for q in (10, 50, 90):
                model = get_model(f"U01-q{q:02}")
                prediction = predict_batches(model, data.features)
                assert_alignment(prediction, ref)
                raw.append(prediction.raw_prediction.to_numpy())
                model_hashes[f"U01-q{q:02}"] = model.digest
            metrics, arrays = uncertainty_metrics(ref, np.column_stack(raw))
            per_zone = metrics[(metrics.aggregation == "per_zone") & metrics.sample_count.gt(0)]
            for column in [c for c in metrics if c.startswith(("raw_pinball_", "final_pinball_"))]:
                metrics.loc[metrics.aggregation == "macro", column] = per_zone[column].mean()
            metrics.to_parquet(destination / "uncertainty-metrics.parquet", index=False)
            finite = arrays["interval_available"]
            crossed = arrays["raw_crossing"]
            write_json(
                destination / "uncertainty-populations.json",
                {
                    "scheduled": len(ref),
                    "finite_triples": int(finite.sum()),
                    "raw_crossed_finite_triples": int(crossed.sum()),
                    "raw_crossing_rate_all_finite": float(crossed.sum() / finite.sum())
                    if finite.any()
                    else None,
                    "scoring_triples": int((finite & ref.target_available.to_numpy()).sum()),
                    "final_crossing_count": int(
                        (
                            (arrays["final"][:, 0] > arrays["final"][:, 1])
                            | (arrays["final"][:, 1] > arrays["final"][:, 2])
                        ).sum()
                    ),
                    "calibration": (
                        "none; clipping then ascending rearrangement; marginal intervals only"
                    ),
                },
            )
            interval = ref[
                ["zone_id", "origin_utc", "target_timestamp_utc", "actual", "activity_group"]
            ].copy()
            for name, array in arrays.items():
                if array.ndim == 2:
                    for i, q in enumerate((10, 50, 90)):
                        interval[f"{name}_q{q:02}"] = array[:, i]
                else:
                    interval[name] = array
            interval.to_parquet(destination / "quantile-intervals.parquet", index=False)
        print(f"Experiment {experiment} horizon {h} complete", flush=True)
    for name, value in tables.items():
        pd.concat(value, ignore_index=True).to_parquet(destination / f"{name}.parquet", index=False)
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-evaluation-v1",
            "experiment": experiment,
            "completed_at_utc": now(),
            "seconds": perf_counter() - started,
            "freeze_sha256": FREEZE_HASH,
            "input_provenance": panel.provenance,
            "statistical_metadata": metadata,
            "model_hashes": model_hashes,
            "primary_model": "ML03",
            "preselected_statistical_comparator": "B05",
            "no_reselection": True,
            "source_identity": source_identity(
                [
                    "src/flowcast/forecasting/ml_stage_c_evaluation.py",
                    "src/flowcast/forecasting/ml_stage_c_reference.py",
                ]
            ),
            "artifact_hashes": {
                p.name: file_digest(p) for p in destination.iterdir() if p.is_file()
            },
        },
    )
    return destination
