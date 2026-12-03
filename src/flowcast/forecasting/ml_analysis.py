"""Bounded descriptive interpretability and marginal validation uncertainty evidence."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.features import CATEGORIES, registry
from flowcast.forecasting.ml_data import FOLDS, source_identity
from flowcast.forecasting.ml_selection import verified_records
from flowcast.forecasting.ml_uncertainty import uncertainty_metrics
from flowcast.forecasting.ridge import load_ridge
from flowcast.forecasting.stage_b import materialize, stage_b_panel
from flowcast.forecasting.trees import load_tree
from flowcast.preprocessing.storage import file_digest


def ridge_coefficients(model):
    rows, position = [], 0
    for name, levels in model.transform.categories.items():
        for level in levels:
            rows.append(
                {
                    "feature": name,
                    "level": level,
                    "kind": "categorical_onehot",
                    "coefficient_standardized": float(model.coef[position]),
                    "coefficient_original_units": float(model.coef[position]),
                }
            )
            position += 1
    definitions = registry(model.transform.feature_set)
    numbers = [d for d in definitions if d.name not in CATEGORIES and d.dtype != "bool"]
    intercept = model.intercept
    for i, definition in enumerate(numbers):
        coefficient = float(model.coef[position])
        original = coefficient / model.transform.scales[i]
        intercept -= original * model.transform.means[i]
        rows.append(
            {
                "feature": definition.name,
                "level": None,
                "kind": "numerical",
                "units": definition.units,
                "coefficient_standardized": coefficient,
                "coefficient_original_units": original,
                "imputation_median": model.transform.medians[i],
            }
        )
        position += 1
    for definition in (d for d in definitions if d.dtype == "bool"):
        rows.append(
            {
                "feature": definition.name,
                "level": None,
                "kind": "indicator",
                "coefficient_standardized": float(model.coef[position]),
                "coefficient_original_units": float(model.coef[position]),
            }
        )
        position += 1
    return pd.DataFrame(rows), {
        "intercept_standardized": model.intercept,
        "intercept_original_units": float(intercept),
        "context": "All levels encoded; correlated coefficients are not causal effects",
    }


def permutation_groups(feature_set):
    groups = {f"F{i:02}": [] for i in range(1, int(feature_set[1:]) + 1)}
    for d in registry(feature_set):
        family = "F02" if d.name.startswith(("lag_missing_", "seasonal_missing_")) else d.family
        groups[family].append(d.name)
    return groups


def publish_interpretability(root, dataset):
    root = Path(root)
    selection = json.loads((root / "ablation-selection-v1/selection.json").read_text())
    development = json.loads((root / "development-selection-v1/selection.json").read_text())
    destination = root / "interpretability-validation-v1"
    destination.mkdir(exist_ok=False)
    ridge_path = (
        root
        / "fits"
        / f"development-D2-ML01-{development['ML01']['candidate']}"
        / "execution/model"
    )
    coefficients, coefficient_context = ridge_coefficients(load_ridge(ridge_path))
    coefficients.to_csv(destination / "ridge-development-D2-coefficients.csv", index=False)
    model = load_tree(Path(selection["artifact_path"]) / "model")
    names = model.booster.feature_name()
    gain = model.booster.feature_importance(importance_type="gain")
    pd.DataFrame({"feature": names, "gain": gain}).sort_values("gain", ascending=False).to_csv(
        destination / "lightgbm-gain.csv", index=False
    )
    panel = stage_b_panel(dataset, FOLDS["A"])
    validation = materialize(
        panel, root / "features/h01-F05", FOLDS["A"], "evaluation", 1, selection["feature_set"]
    )
    reference = pd.read_parquet(root / "references/A-h01/reference.parquet")
    eligible = np.flatnonzero(reference.common_final_support.to_numpy())
    indices = eligible[np.linspace(0, len(eligible) - 1, min(20000, len(eligible)), dtype=int)]
    features = validation.features.iloc[indices].reset_index(drop=True)
    actual = reference.actual.iloc[indices].to_numpy(dtype=float)
    features[["zone_id", "origin_utc", "target_timestamp_utc"]].to_parquet(
        destination / "permutation-sample-keys.parquet", index=False
    )
    encoded = model.transform.tree_matrix(features)

    def predict(x):
        return np.maximum(
            0,
            model.booster.predict(
                x, num_iteration=model.fitting["selected_iteration"], num_threads=4
            ),
        )

    baseline = float(np.abs(predict(encoded) - actual).mean())
    rng, rows = np.random.default_rng(42), []
    for family, columns in permutation_groups(selection["feature_set"]).items():
        changed = encoded.copy()
        changed[columns] = changed[columns].iloc[rng.permutation(len(changed))].to_numpy()
        score = float(np.abs(predict(changed) - actual).mean())
        rows.append(
            {
                "family": family,
                "columns": ",".join(columns),
                "sample_rows": len(indices),
                "baseline_mae": baseline,
                "permuted_mae": score,
                "mae_increase": score - baseline,
            }
        )
    pd.DataFrame(rows).to_csv(destination / "permutation.csv", index=False)
    metadata = {
        "completed_at_utc": now(),
        "sample_rows": len(indices),
        "seed": 42,
        "repeats": 1,
        "sample_unique_zones": int(features.zone_id.nunique()),
        "sample_unique_targets": int(features.target_timestamp_utc.nunique()),
        "activity_counts": {
            str(k): int(v) for k, v in reference.activity_group.iloc[indices].value_counts().items()
        },
        "ridge_context": coefficient_context,
        "ridge_model_sha256": file_digest(ridge_path / "manifest.json"),
        "tree_model_sha256": file_digest(Path(selection["artifact_path"]) / "model/manifest.json"),
        "source_identity": source_identity(["src/flowcast/forecasting/ml_analysis.py"]),
        "encoding": "Fixed coding commutes with permutation; keys stay external",
        "limitations": "Dependent rows, correlated families, implausible combinations; not causal",
    }
    write_json(
        destination / "manifest.json",
        {
            **metadata,
            "artifact_hashes": {
                p.name: file_digest(p) for p in destination.iterdir() if p.is_file()
            },
        },
    )
    return rows


def publish_uncertainty(root, dataset):
    root = Path(root)
    records = verified_records(root, "quantile")
    if len(records) != 3 or {r["task"]["alpha"] for r in records} != {0.1, 0.5, 0.9}:
        raise ValueError("Exactly three frozen h1 quantile fits are required")
    records.sort(key=lambda r: r["task"]["alpha"])
    reference = pd.read_parquet(root / "references/A-h01/reference.parquet")
    panel = stage_b_panel(dataset, FOLDS["A"])
    reference["borough"] = reference.zone_id.map(panel.geography.Borough)
    raw = np.column_stack(
        [
            pd.read_parquet(Path(r["artifact_path"]) / "predictions.parquet").raw_prediction
            for r in records
        ]
    )
    metrics, arrays = uncertainty_metrics(reference, raw)
    destination = root / "uncertainty-validation-v1"
    destination.mkdir(exist_ok=False)
    metrics.to_parquet(destination / "metrics.parquet", index=False)
    output = reference[
        ["zone_id", "origin_utc", "target_timestamp_utc", "actual", "activity_group"]
    ].copy()
    for name, array in arrays.items():
        if array.ndim == 2:
            for i, q in enumerate((10, 50, 90)):
                output[f"{name}_q{q:02}"] = array[:, i]
        else:
            output[name] = array
    output.to_parquet(destination / "intervals.parquet", index=False)
    pooled = metrics[metrics.aggregation == "pooled"].iloc[0]
    summary = {
        "nominal_coverage": 0.8,
        "empirical_coverage": float(pooled.coverage),
        "mean_width": float(pooled.mean_width),
        "mean_pinball": float(pooled.mean_pinball),
        "sample_count": int(pooled.sample_count),
        "raw_crossing_count": int(pooled.raw_crossing_count),
        "raw_crossing_rate": float(pooled.raw_crossing_rate),
        "interval_available": int(pooled.interval_available),
        "postprocessing": "nonnegative clipping then ascending finite-triple rearrangement",
        "limitations": "Marginal intervals; not calibrated; no spatial joint distribution",
    }
    write_json(destination / "summary.json", summary)
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-uncertainty-v1",
            "source_identity": source_identity(
                [
                    "src/flowcast/forecasting/ml_uncertainty.py",
                    "src/flowcast/forecasting/ml_analysis.py",
                ]
            ),
            "completed_at_utc": now(),
            "quantile_model_hashes": [r["result"]["model_manifest_sha256"] for r in records],
            "artifact_hashes": {
                p.name: file_digest(p) for p in destination.iterdir() if p.is_file()
            },
        },
    )
    return summary
