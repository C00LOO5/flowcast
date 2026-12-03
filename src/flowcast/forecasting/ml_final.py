"""Final validation readback, deterministic ranking and immutable experiment freeze."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from flowcast.config import PROJECT_ROOT
from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.features import feature_contract
from flowcast.forecasting.metrics import summarize
from flowcast.forecasting.ml_analysis import ridge_coefficients
from flowcast.forecasting.ml_data import FOLDS, source_identity
from flowcast.forecasting.ml_evaluation import assert_alignment, clipping_diagnostics
from flowcast.forecasting.ml_inference import load_model, read_publication
from flowcast.forecasting.ml_selection import verified_records
from flowcast.forecasting.ridge import load_ridge
from flowcast.preprocessing.storage import file_digest


def point_records(root):
    read_publication(Path(root) / "ablation-selection-v1")
    selected = json.loads((Path(root) / "ablation-selection-v1/selection.json").read_text())
    ablation = [
        r
        for r in verified_records(root, "ablation")
        if r["task"]["feature_set"] == selected["feature_set"]
    ]
    records = verified_records(root, "point") + ablation
    keys = [(r["task"]["model_id"], r["task"]["horizon"]) for r in records]
    expected = {(m, h) for m in ("ML01", "ML02", "ML03") for h in (1, 3, 6, 24)}
    if len(keys) != 12 or set(keys) != expected:
        raise ValueError("Exactly twelve final point artifacts required, including ablation reuse")
    if any(r["task"]["feature_set"] != selected["feature_set"] for r in records):
        raise ValueError("Final models must share the selected feature set")
    return records


def rank_models(rows):
    primary = rows[(rows.horizon == 1) & (rows["mode"] == "final_common")]
    primary = primary[(primary.aggregation == "pooled") & (primary.metric == "mae")]
    scores = primary.set_index("model_id").value.to_dict()
    if set(scores) != {f"B{i:02}" for i in range(7)} | {"ML01", "ML02", "ML03"}:
        raise ValueError("Complete finite primary validation registry required")
    if not all(np.isfinite(v) for v in scores.values()):
        raise ValueError("Undefined score blocks final selection")
    ordering = sorted(scores, key=lambda m: (scores[m], m))
    return {
        "overall_winner": ordering[0],
        "ml_winner": next(m for m in ordering if m.startswith("ML")),
        "primary_horizon": 1,
        "primary_scores": scores,
        "ranking": ordering,
        "preselected_statistical_comparator": "B05",
        "rule": "Lowest pooled constrained final h1 common-support MAE; exact ties by model ID",
    }


def validation_tables(root, records):
    metrics, coverage, clipping, paired, supports = [], [], [], [], {}
    for h in (1, 3, 6, 24):
        reference_path = Path(root) / f"references/A-h{h:02}"
        ref_manifest = read_publication(reference_path)
        reference = pd.read_parquet(reference_path / "reference.parquet")
        predictions = {}
        for r in records:
            if r["task"]["horizon"] == h:
                p = pd.read_parquet(Path(r["artifact_path"]) / "predictions.parquet")
                assert_alignment(p, reference)
                predictions[r["task"]["model_id"]] = p
        zones = np.sort(reference.zone_id.unique())
        actual = reference.actual.to_numpy(dtype=float, na_value=np.nan)
        target = reference.target_available.to_numpy()
        scales = reference.mase_scale.to_numpy()[: len(zones)]
        supports[h] = reference[
            [
                "zone_id",
                "origin_utc",
                "target_timestamp_utc",
                "common_native_support",
                "common_final_support",
            ]
        ].copy()
        model_scores = {}
        for model in [*[f"B{i:02}" for i in range(7)], "ML01", "ML02", "ML03"]:
            statistical = model.startswith("B")
            final = (
                reference[model].to_numpy()
                if statistical
                else predictions[model].prediction.to_numpy()
            )
            native = (
                reference[model + "_native"].to_numpy()
                if statistical
                else predictions[model].native_prediction.to_numpy()
            )
            for mode, values, support in (
                ("final_common", final, reference.common_final_support.to_numpy()),
                ("native_common", native, reference.common_native_support.to_numpy()),
                ("final_own", final, target & np.isfinite(final)),
                ("native_own", native, target & np.isfinite(native)),
            ):
                summary = summarize(
                    actual.reshape(-1, len(zones)),
                    values.reshape(-1, len(zones)),
                    scales,
                    zones,
                    support.reshape(-1, len(zones)),
                ).assign(model_id=model, horizon=h, mode=mode)
                metrics.append(summary)
            available_final, available_native = np.isfinite(final), np.isfinite(native)
            metadata = ref_manifest["metadata"]
            fallback = metadata["fallback_counts"][int(model[1:])] if statistical else 0
            coverage.append(
                {
                    "model_id": model,
                    "horizon": h,
                    "scheduled": len(final),
                    "target_available": int(target.sum()),
                    "native_available": int(available_native.sum()),
                    "final_available": int(available_final.sum()),
                    "native_target_available": int((available_native & target).sum()),
                    "final_target_available": int((available_final & target).sum()),
                    "native_coverage": float(available_native.mean()),
                    "final_coverage": float(available_final.mean()),
                    "fallback_count": int(fallback),
                    "boundary_excluded_keys": (h - 1) * len(zones),
                    "common_final_count": int(reference.common_final_support.sum()),
                    "common_native_count": int(reference.common_native_support.sum()),
                }
            )
            if not statistical:
                clipping.extend(
                    {**r, "model_id": model, "horizon": h}
                    for r in clipping_diagnostics(reference, predictions[model])
                )
            support = reference.common_final_support.to_numpy()
            model_scores[model] = float(np.abs(final[support] - actual[support]).mean())
        for model in ("ML01", "ML02", "ML03"):
            for control in [f"B{i:02}" for i in range(7)]:
                difference = model_scores[control] - model_scores[model]
                paired.append(
                    {
                        "model_id": model,
                        "horizon": h,
                        "control": control,
                        "absolute_mae_improvement": difference,
                        "relative_mae_improvement": difference / model_scores[control]
                        if model_scores[control] > 0
                        else None,
                        "undefined_reason": None
                        if model_scores[control] > 0
                        else "zero_control_mae",
                        "sample_count": int(reference.common_final_support.sum()),
                    }
                )
    return (
        pd.concat(metrics, ignore_index=True),
        pd.DataFrame(coverage),
        pd.DataFrame(clipping),
        pd.DataFrame(paired),
        supports,
    )


def publish_validation(root):
    root = Path(root)
    records = point_records(root)
    metrics, coverage, clipping, paired, supports = validation_tables(root, records)
    selection = rank_models(metrics)
    destination = root / "final-validation-v1"
    destination.mkdir(exist_ok=False)
    for name, frame in (
        ("metrics", metrics),
        ("coverage", coverage),
        ("clipping", clipping),
        ("paired", paired),
    ):
        frame.to_parquet(destination / f"{name}.parquet", index=False)
    for h, frame in supports.items():
        frame.to_parquet(destination / f"support-h{h:02}.parquet", index=False)
    ridge = next(
        r for r in records if r["task"]["model_id"] == "ML01" and r["task"]["horizon"] == 1
    )
    coefficients, context = ridge_coefficients(load_ridge(Path(ridge["artifact_path"]) / "model"))
    coefficients.to_csv(destination / "ridge-final-coefficients.csv", index=False)
    write_json(destination / "ridge-context.json", context)
    write_json(destination / "selection.json", selection)
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-final-validation-v1",
            "completed_at_utc": now(),
            "source_identity": source_identity(["src/flowcast/forecasting/ml_final.py"]),
            "model_hashes": [r["result"]["model_manifest_sha256"] for r in records],
            "artifact_hashes": {
                p.name: file_digest(p) for p in destination.iterdir() if p.is_file()
            },
        },
    )
    return selection


def publish_freeze(root):
    root = Path(root).resolve()
    for name in (
        "development-selection-v1",
        "ablation-selection-v1",
        "final-validation-v1",
        "uncertainty-validation-v1",
        "interpretability-validation-v1",
    ):
        read_publication(root / name)
    point = point_records(root)
    quantile = verified_records(root, "quantile")
    if len(quantile) != 3 or {r["task"]["alpha"] for r in quantile} != {0.1, 0.5, 0.9}:
        raise ValueError("Exactly three inherited quantile models required")
    models = {}
    for r in [*point, *quantile]:
        path, task = Path(r["artifact_path"]).resolve() / "model", r["task"]
        loaded = load_model(path)
        m = loaded.manifest
        key = (
            f"U01-q{int(task['alpha'] * 100):02}"
            if task["model_id"] == "U01"
            else f"{task['model_id']}-h{task['horizon']:02}"
        )
        models[key] = {
            "path": path.relative_to(root).as_posix(),
            "manifest_sha256": loaded.digest,
            "configuration": m["configuration"],
            "feature_set": loaded.estimator.transform.feature_set,
            "transform_sha256": m["artifact_hashes"]["transform.json"],
            "feature_names": m["feature_names"],
            "versions": m["versions"],
            "fixed_iterations": task["iterations"],
            "fitted_iterations": r["result"]["selected_iteration"],
        }
    development = json.loads((root / "development-selection-v1/selection.json").read_text())
    ablation = json.loads((root / "ablation-selection-v1/selection.json").read_text())
    selection = json.loads((root / "final-validation-v1/selection.json").read_text())
    stats = root / "references/A-statistics-v1"
    statistics = json.loads((stats / "manifest.json").read_text())
    if file_digest(stats / "statistics.npz") != statistics["statistics_sha256"]:
        raise ValueError("Frozen statistical summaries/scales corrupted")
    destination = root / "experiment-freeze-v1"
    destination.mkdir(exist_ok=False)
    configuration = {
        "version": "phase04-freeze-v1",
        "published_at_utc": now(),
        "models": models,
        "development_selection": development,
        "validation_selection": selection,
        "feature_contract": feature_contract(ablation["feature_set"]),
        "point_postprocessing": (
            "max(0, finite raw); retain raw/clipped; no rounding or fallback; nonfinite fails"
        ),
        "quantiles": {
            "horizon": 1,
            "alphas": [0.1, 0.5, 0.9],
            "postprocessing": (
                "independent nonnegative clipping then ascending finite-triple rearrangement"
            ),
            "calibration": "none",
            "nominal_interval_coverage": 0.8,
        },
        "temporal_protocol": "phase04-v1",
        "timezone": "America/New_York",
        "issuance": "Origin o labels [o,o+1h); issue at o+1h; t=o+h; observation source<=o",
        "evaluation_boundary_exclusion": "First h-1 target hours; all zones retained",
        "history": (
            "672 UTC positions [o-671h,o]; preserve missing; causal state updates "
            "with fixed parameters"
        ),
        "development_folds": {
            name: {
                "fit_start": str(f.fit_start),
                "fit_end": str(f.fit_end),
                "evaluation_end": str(f.evaluation_end),
            }
            for name, f in FOLDS.items()
        },
        "experiment_A": {
            "fit": ["2025-01-01", "2025-09-01"],
            "validation": ["2025-09-01", "2025-11-01"],
            "comparison": ["2025-11-01", "2026-01-01"],
            "refit": False,
            "validation_utc": ["2025-09-01T04:00:00Z", "2025-11-01T04:00:00Z"],
            "comparison_utc": ["2025-11-01T04:00:00Z", "2026-01-01T05:00:00Z"],
            "selection_available_at_utc": "2025-11-01T04:00:00Z",
            "exposure": "Previously exposed historical evidence; not untouched test data",
        },
        "experiment_B": {
            "fit": ["2025-01-01", "2026-01-01"],
            "evaluation": ["2026-01-01", "2026-04-01"],
            "fitting_cutoff_utc": "2026-01-01T05:00:00Z",
            "evaluation_utc": ["2026-01-01T05:00:00Z", "2026-04-01T04:00:00Z"],
            "first_origin_utc": "2026-01-01T04:00:00Z",
            "first_context_utc_inclusive": ["2025-12-04T05:00:00Z", "2026-01-01T04:00:00Z"],
            "owner_non_exposure_confirmed_on": "2026-12-02",
            "reserved_independent_period": True,
            "refit": (
                "15 fixed ML configurations; refit all comparators/scales on eligible full 2025"
            ),
            "allowed": "Causal historical state updates only; fixed fitted parameters",
            "prohibited": (
                "No tuning, stopping, feature selection or interval calibration on B outcomes"
            ),
            "access_gate": (
                "Separate M04.9 authorization; serial official TLC acquisition and new "
                "immutable baseline publication"
            ),
            "later_outcome_use": "Explicitly reclassify as exposed evaluation evidence",
            "input_plan": {
                "new_publication": "data/processed/phase04-baseline-2026-q1-v1",
                "source_periods": ["2026-01", "2026-02", "2026-03"],
                "policy": "baseline only; preserve canonical 2025 and all Phase03 artifacts",
                "contract": (
                    "phase04-input-scope-v1; accepted preprocessing schemas/reference/coverage/DST"
                ),
                "provenance": (
                    "Bind acquired source/output hashes in a new run manifest; "
                    "never mutate this model freeze"
                ),
                "schema_changes": (
                    "Explicit validation; material target changes need owner approval; "
                    "no performance adaptation"
                ),
            },
        },
        "statistics": {
            "models": [f"B{i:02}" for i in range(7)],
            "preselected": "B05",
            "ses_alpha": 1.0,
            "training_manifest_path": "references/A-statistics-v1/manifest.json",
            "training_manifest_sha256": file_digest(stats / "manifest.json"),
            "policy": "Preserve Phase03 definitions/fallbacks; no B outcome reselection",
        },
        "metrics": {
            "point": ["mae", "rmse", "wape", "mase", "mean_signed_error"],
            "primary": selection["rule"],
            "support": (
                "Available baseline targets intersect all ten point models, separately "
                "native/final; U01 separate"
            ),
            "aggregation": (
                "Pooled, per-zone and equal-zone macro; undefined denominators remain "
                "null with reasons"
            ),
            "paired": "B05 and each B00-B06, identical keys",
            "mase": "Exact168h training scales; A and B reported separately",
            "uncertainty": (
                "Pinball raw/final, inclusive empirical80% coverage, mean width, "
                "crossing and availability; per-zone/borough/training-activity"
            ),
        },
        "selection_rules": {
            "development": (
                "F03 h1 pooled D1/D2 constrained MAE; exact ties candidate ID; fixed "
                "T=ceil(median best iterations)"
            ),
            "ablation": (
                "ML02 selected configuration/T F01-F05; lowest validation MAE, exact "
                "ties smallest feature-set ID; share F*"
            ),
            "validation": selection["rule"],
            "horizons": (
                "Share h1 selected parameters/iterations and F* at h1/3/6/24; separate estimators"
            ),
        },
        "input_provenance": point[0]["result"]["input_provenance"],
        "target": (
            "Recorded fulfilled Yellow Taxi pickups; 263 mapped zones; unreconciled "
            "baseline; timely-observation assumption"
        ),
        "lockfile_sha256": file_digest(PROJECT_ROOT / "uv.lock"),
        "code_identity": source_identity(["src/flowcast/forecasting/ml_final.py"]),
        "inference_source_identity": source_identity(
            [
                "src/flowcast/forecasting/ml_inference.py",
                "src/flowcast/forecasting/ml_uncertainty.py",
                "src/flowcast/forecasting/protocol.py",
                "src/flowcast/forecasting/data.py",
                "src/flowcast/preprocessing/inputs.py",
                "src/flowcast/preprocessing/storage.py",
                "src/flowcast/preprocessing/database.py",
                "src/flowcast/preprocessing/settings.py",
            ]
        ),
        "statistical_source_identity": source_identity(
            [
                "src/flowcast/forecasting/models.py",
                "src/flowcast/forecasting/metrics.py",
                "src/flowcast/forecasting/ml_reference.py",
            ]
        ),
        "evidence_hashes": {
            name: file_digest(root / name / "manifest.json")
            for name in (
                "development-selection-v1",
                "ablation-selection-v1",
                "final-validation-v1",
                "uncertainty-validation-v1",
                "interpretability-validation-v1",
            )
        },
        "stage_C_training_calls_reserved": 15,
    }
    write_json(destination / "configuration.json", configuration)
    (destination / "fit-ledger.json").write_bytes((root / "fit-ledger.json").read_bytes())
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-freeze-v1",
            "completed_at_utc": now(),
            "artifact_hashes": {
                n: file_digest(destination / n) for n in ("configuration.json", "fit-ledger.json")
            },
        },
    )
    return file_digest(destination / "configuration.json")
