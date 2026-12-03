"""Bounded Stage B materialization and one-fit execution, excluding reserved outcomes."""

import gc
import hashlib
import json
import os
import threading
from pathlib import Path
from time import perf_counter

import pandas as pd

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.features import build_features, feature_contract, registry
from flowcast.forecasting.ml_data import (
    DATASET_VERSION,
    FOLDS,
    Dataset,
    InputScope,
    load_ml_panel,
    source_identity,
    verify_identity,
)
from flowcast.forecasting.ml_evaluation import (
    assert_alignment,
    baseline_reference,
    clipping_diagnostics,
    point_metrics,
)
from flowcast.forecasting.protocol import TIMEZONE
from flowcast.forecasting.resources import memory_snapshot
from flowcast.forecasting.ridge import RidgeConfig, fit_ridge, load_ridge
from flowcast.forecasting.trees import TreeConfig, fit_tree, load_tree
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.preprocessing.storage import file_digest


def stage_b_panel(dataset, fold):
    last_month = (fold.evaluation_end.tz_convert(TIMEZONE) - pd.Timedelta(hours=1)).month
    if last_month > 10 or fold.name not in FOLDS:
        raise ValueError("Stage B cannot access reserved evaluation periods")
    return load_ml_panel(
        [InputScope(Path(dataset), tuple(f"2025-{m:02}" for m in range(1, last_month + 1)))]
    )


def cached_features(panel, root, horizon, feature_set, *, settings=None):
    """One shared monthly h1 F05 base; other horizons contain only their selected features."""
    stored_set = "F05" if horizon == 1 else feature_set
    base = Path(root) / "features" / f"h{horizon:02}-{stored_set}"
    base.mkdir(parents=True, exist_ok=True)
    for period in sorted(set(panel.local.strftime("%Y-%m"))):
        destination = base / period
        manifest_path = destination / "manifest.json"
        if manifest_path.exists():
            m = json.loads(manifest_path.read_text())
            verify_identity(m["source_identity"])
            if (
                m["input_provenance"] != panel.provenance
                or m["horizon"] != horizon
                or m["feature_set"] != stored_set
            ):
                # Later folds may extend an earlier month's consumed source scope.
                previous = m["input_provenance"]["publications"][0]
                current = panel.provenance["publications"][0]
                if (
                    previous["manifest_sha256"] != current["manifest_sha256"]
                    or any(
                        current["consumed_hashes"].get(k) != v
                        for k, v in previous["consumed_hashes"].items()
                    )
                    or m["horizon"] != horizon
                    or m["feature_set"] != stored_set
                ):
                    raise ValueError("Feature cache provenance mismatch")
            if file_digest(destination / "features.parquet") != m["sha256"]:
                raise ValueError("Feature cache digest mismatch")
            continue
        destination.mkdir(exist_ok=False)
        start = pd.Timestamp(period + "-01", tz=TIMEZONE).tz_convert("UTC")
        end = (pd.Timestamp(period + "-01", tz=TIMEZONE) + pd.offsets.MonthBegin()).tz_convert(
            "UTC"
        )
        targets = panel.times[
            (panel.times >= start)
            & (panel.times < end)
            & (panel.times >= panel.times[0] + pd.Timedelta(hours=horizon))
        ]
        frames = [
            build_features(
                panel, chunk - pd.Timedelta(hours=horizon), horizon, stored_set, settings=settings
            )
            for chunk in (targets[i : i + 168] for i in range(0, len(targets), 168))
        ]
        frame = pd.concat(frames, ignore_index=True)
        frame.to_parquet(destination / "features.parquet", index=False)
        write_json(
            manifest_path,
            {
                "version": "phase04-feature-base-v1",
                "period": period,
                "horizon": horizon,
                "feature_set": stored_set,
                "rows": len(frame),
                "input_provenance": panel.provenance,
                "sha256": file_digest(destination / "features.parquet"),
                "source_identity": source_identity(
                    ["src/flowcast/forecasting/features.py", "src/flowcast/forecasting/ml_data.py"]
                ),
            },
        )
        del frame, frames
    return base


def materialize(panel, base, fold, role, horizon, feature_set):
    start = fold.fit_start if role == "training" else fold.fit_end
    end = fold.fit_end if role == "training" else fold.evaluation_end
    lower = start if role == "training" else start + pd.Timedelta(hours=horizon - 1)
    columns = ["origin_utc", "target_timestamp_utc", "horizon_hours"] + [
        f.name for f in registry(feature_set)
    ]
    frames = []
    for path in sorted(Path(base).glob("*/features.parquet")):
        local = pd.Timestamp(path.parent.name + "-01", tz=TIMEZONE).tz_convert("UTC")
        if local >= end:
            continue
        frame = pd.read_parquet(path, columns=columns)
        frames.append(
            frame[(frame.target_timestamp_utc >= lower) & (frame.target_timestamp_utc < end)]
        )
    f = pd.concat(frames, ignore_index=True)
    del frames
    tpos = panel.times.get_indexer(f.target_timestamp_utc)
    zpos = pd.Index(panel.zones).get_indexer(f.zone_id)
    y = f[["zone_id", "origin_utc", "horizon_hours", "target_timestamp_utc"]].copy()
    y["actual"] = pd.array(panel.values[tpos, zpos], dtype="Int64")
    for name, array in (
        ("target_available", panel.available),
        ("source_coverage_available", panel.coverage),
        ("dst_ambiguous", panel.ambiguous),
    ):
        y[name] = array[tpos, zpos]
    excluded = int((~y.target_available).sum()) if role == "training" else 0
    if role == "training":
        keep = y.target_available
        f, y = f.loc[keep].reset_index(drop=True), y.loc[keep].reset_index(drop=True)
    m = {
        "version": DATASET_VERSION,
        "protocol": "phase04-v1",
        "experiment_id": "phase04-stage-b",
        "scope_version": "phase04-input-scope-v1",
        "feature_set": feature_set,
        "feature_contract": feature_contract(feature_set),
        "target_policy": "baseline",
        "fold": fold.name,
        "role": role,
        "fit_start": str(fold.fit_start),
        "fit_end": str(fold.fit_end),
        "target_start": str(start),
        "target_end": str(end),
        "horizon": horizon,
        "unavailable_training_labels_excluded": excluded,
        "boundary_excluded_keys": (horizon - 1) * len(panel.zones) if role == "evaluation" else 0,
        "input_provenance": panel.provenance,
    }
    return Dataset(f, y, m).validate()


def reference_for(panel, fold, horizon, root):
    if fold.name == "A":
        from flowcast.forecasting.ml_reference import publish_validation_references

        publish_validation_references(panel, fold, root)
    destination = Path(root) / "references" / f"{fold.name}-h{horizon:02}"
    if not (destination / "manifest.json").exists():
        destination.mkdir(parents=True, exist_ok=False)
        frame, metadata = baseline_reference(panel, fold, horizon)
        frame.to_parquet(destination / "reference.parquet", index=False)
        metrics = pd.concat(
            [point_metrics(frame, frame[f"B{i:02}"]).assign(model_id=f"B{i:02}") for i in range(7)],
            ignore_index=True,
        )
        metrics.to_parquet(destination / "metrics.parquet", index=False)
        write_json(
            destination / "manifest.json",
            {
                "version": "phase04-reference-v1",
                "fold": fold.name,
                "horizon": horizon,
                "metadata": metadata,
                "input_provenance": panel.provenance,
                "artifact_hashes": {
                    n: file_digest(destination / n)
                    for n in ("reference.parquet", "metrics.parquet")
                },
            },
        )
    m = json.loads((destination / "manifest.json").read_text())
    if m["input_provenance"] != panel.provenance:
        raise ValueError("Reference input provenance mismatch")
    for name, digest in m["artifact_hashes"].items():
        if file_digest(destination / name) != digest:
            raise ValueError("Reference artifact corrupted")
    return pd.read_parquet(destination / "reference.parquet"), destination


def execute_fit(task, destination, root, dataset):
    destination = Path(destination)
    pid = destination / "worker-pid.tmp"
    pid.write_text(json.dumps({"pid": os.getpid()}))
    pid.replace(destination / "worker-pid.json")
    started = perf_counter()
    spill = Path("data/tmp/phase04-stage-b-spill") / task["id"]
    spill.mkdir(parents=True, exist_ok=True)
    stop_sampling = threading.Event()
    storage = {"sampled_peak_spill_bytes": 0, "sampling_seconds": 0.05}

    def sample_spill():
        while not stop_sampling.wait(0.05):
            sizes = []
            for path in spill.rglob("*"):
                try:
                    if path.is_file():
                        sizes.append(path.stat().st_size)
                except FileNotFoundError:
                    pass
            storage["sampled_peak_spill_bytes"] = max(
                storage["sampled_peak_spill_bytes"], sum(sizes)
            )

    threading.Thread(target=sample_spill, daemon=True).start()
    fold = FOLDS[task["fold"]]
    feature_set, horizon = task["feature_set"], task["horizon"]
    if task["purpose"] == "development" and (
        fold.name not in ("D1", "D2") or feature_set != "F03" or horizon != 1
    ):
        raise ValueError("Unapproved development configuration")
    panel = stage_b_panel(dataset, fold)
    base = cached_features(
        panel, root, horizon, feature_set, settings=PreprocessingSettings(temp_dir=spill)
    )
    train = materialize(panel, base, fold, "training", horizon, feature_set)
    validation = materialize(panel, base, fold, "evaluation", horizon, feature_set)
    reference, reference_path = reference_for(panel, fold, horizon, root)
    assert_alignment(validation.features, reference)
    prepared = perf_counter()
    write_json(
        destination / "fit-start.json",
        {
            "at_utc": now(),
            "task": task,
            "training_rows": len(train.features),
            "evaluation_rows": len(validation.features),
            "features": len(registry(feature_set)),
            "metadata": train.metadata,
        },
    )
    if task["model_id"] == "U01":
        from flowcast.forecasting.quantiles import QuantileConfig, fit_quantile, load_quantile

        model = fit_quantile(
            train, QuantileConfig(task["alpha"], task["candidate"]), task["selection"]
        )
        loader = load_quantile
        iterations = model.fitting["selected_iteration"]
    elif task["model_id"] == "ML01":
        alpha = {"R01": 1, "R02": 100, "R03": 10000}[task["candidate"]]
        model = fit_ridge(train, RidgeConfig(alpha=alpha, horizon=horizon))
        loader = load_ridge
        iterations = max(model.fitting["iterations"])
    else:
        development = task["purpose"] == "development"
        config = TreeConfig(task["model_id"], task["candidate"], horizon)
        if development:
            from flowcast.forecasting.ml_development import fit_development_tree

            model = fit_development_tree(
                train,
                config,
                validation,
                {
                    "id": f"{fold.name}-h{horizon}-all-point-final",
                    "mask": reference.common_final_support.to_numpy(),
                },
            )
        else:
            model = fit_tree(
                train,
                config,
                mode="fixed",
                iterations=task["iterations"],
                selection=task["selection"],
            )
        loader = load_tree
        iterations = model.fitting["selected_iteration"]
    fitted = perf_counter()
    prediction = model.predict(validation.features)
    if not prediction.prediction_available.all():
        prediction.to_parquet(destination / "failed-predictions.parquet", index=False)
        raise ValueError("Candidate failure; selection suspended")
    model.save(destination / "model", validation.features.iloc[:512])
    restored = loader(destination / "model")
    from flowcast.forecasting.ml_common import verify_roundtrip

    roundtrip = verify_roundtrip(
        prediction.iloc[:512], restored.predict(validation.features.iloc[:512])
    )
    prediction.to_parquet(destination / "predictions.parquet", index=False)
    metrics = point_metrics(reference, prediction.prediction)
    metrics.to_parquet(destination / "metrics.parquet", index=False)
    selected = metrics[(metrics.aggregation == "pooled") & (metrics.metric == "mae")].iloc[0]
    result = {
        "task": task,
        "status": "completed",
        "materialization_seconds": prepared - started,
        "fit_seconds": fitted - prepared,
        "total_worker_seconds": perf_counter() - started,
        "memory": memory_snapshot(),
        "training_rows": len(train.features),
        "evaluation_rows": len(validation.features),
        "raw_feature_dimensions": len(registry(feature_set)),
        "fitted_matrix_shape": model.fitting["matrix_shape"],
        "selected_iteration": iterations,
        "sample_count": int(selected.sample_count),
        "absolute_error_sum": float(selected.numerator),
        "support_sha256": hashlib.sha256(
            reference.common_final_support.to_numpy().tobytes()
        ).hexdigest(),
        "mae": float(selected.value),
        "converged": True,
        "convergence_status": "lsqr_tolerance"
        if task["model_id"] == "ML01"
        else model.fitting["stop_reason"],
        "roundtrip": roundtrip,
        "clipping": clipping_diagnostics(reference, prediction),
        "threads": 4,
        "reference": str(reference_path),
        "reference_sha256": file_digest(reference_path / "manifest.json"),
        "model_manifest_sha256": file_digest(destination / "model/manifest.json"),
        "artifact_hashes": {
            n: file_digest(destination / n) for n in ("predictions.parquet", "metrics.parquet")
        },
        "input_provenance": panel.provenance,
        "cache_bytes": sum(
            p.stat().st_size for p in (Path(root) / "features").rglob("*") if p.is_file()
        ),
        "temporary_storage": {
            **storage,
            "residual_spill_bytes": sum(p.stat().st_size for p in spill.rglob("*") if p.is_file()),
            "limitation": "Sampling may miss transient spill; managed connection closes per chunk",
        },
    }
    stop_sampling.set()
    write_json(destination / "result.json", result)
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-fit-v1",
            "completed_at_utc": now(),
            "result_sha256": file_digest(destination / "result.json"),
            "source_identity": source_identity(["src/flowcast/forecasting/stage_b.py"]),
            "artifact_hashes": result["artifact_hashes"],
        },
    )
    del train, validation, panel
    gc.collect()
    return result
