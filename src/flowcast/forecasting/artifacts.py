"""Frozen-configuration execution and immutable, completion-marked artifacts."""

import json
import platform
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from flowcast.config import PROJECT_ROOT
from flowcast.forecasting.analysis import calendar_errors, plot_metrics, select_model
from flowcast.forecasting.data import load_panel
from flowcast.forecasting.metrics import seasonal_scales
from flowcast.forecasting.protocol import BOUNDS
from flowcast.forecasting.resources import memory_snapshot
from flowcast.forecasting.sensitivity import paired_results
from flowcast.forecasting.settings import ALPHAS, HORIZONS, MODELS, PROTOCOL_VERSION
from flowcast.preprocessing.pipeline import code_provenance
from flowcast.preprocessing.storage import file_digest

UTC = pa.timestamp("us", tz="UTC")
PREDICTION_SCHEMA = pa.schema(
    [
        ("experiment_id", pa.string()),
        ("input_policy", pa.string()),
        ("target_policy", pa.string()),
        ("model_id", pa.string()),
        ("zone_id", pa.int32()),
        ("split", pa.string()),
        ("origin_utc", UTC),
        ("target_timestamp_utc", UTC),
        ("horizon_hours", pa.int16()),
        ("native_prediction", pa.float64()),
        ("prediction", pa.float64()),
        ("native_prediction_available", pa.bool_()),
        ("fallback_used", pa.bool_()),
        ("fallback_id", pa.string()),
        ("prediction_available", pa.bool_()),
        ("prediction_status", pa.string()),
        ("native_unavailable_reason", pa.string()),
        ("failure_code", pa.string()),
        ("history_timestamp_utc", UTC),
        ("history_age_hours", pa.int64()),
    ]
)
EVALUATION_SCHEMA = pa.schema(
    list(PREDICTION_SCHEMA)
    + [
        pa.field("actual", pa.int64()),
        pa.field("target_available", pa.bool_()),
        pa.field("source_coverage_available", pa.bool_()),
        pa.field("dst_ambiguous", pa.bool_()),
        pa.field("timestamp_local", pa.timestamp("us")),
        pa.field("mase_scale", pa.float64()),
        *[
            pa.field(k, pa.float64())
            for k in (
                "signed_error",
                "absolute_error",
                "squared_error",
                "native_signed_error",
                "native_absolute_error",
                "native_squared_error",
            )
        ],
        *[
            pa.field(k, pa.bool_())
            for k in (
                "native_support",
                "final_support",
                "common_native_support",
                "common_final_support",
            )
        ],
        pa.field("native_exclusion_reason", pa.string()),
        pa.field("final_exclusion_reason", pa.string()),
    ]
)


def read_configuration(path):
    path = Path(path)
    c = json.loads(path.read_text(encoding="utf-8"))
    expected = {
        "protocol_version": PROTOCOL_VERSION,
        "specification_version": "0.1",
        "models": list(MODELS),
        "horizons": list(HORIZONS),
        "final_refit": False,
        "target_policy": "baseline",
        "input_policies": ["baseline", "r3"],
        "mase_lag_hours": 168,
        "selection_metric": "pooled_common_fallback_assisted_validation_mae_h1",
        "bounds": {k: [str(t) for t in v] for k, v in BOUNDS.items()},
    }
    if any(c.get(k) != v for k, v in expected.items()) or c.get("selected_alpha") not in ALPHAS:
        raise ValueError("Frozen protocol mismatch")
    candidates = c["alpha_selection"]["candidates"]
    if (
        [r["alpha"] for r in candidates] != list(ALPHAS)
        or any(not np.isfinite(r["mae"]) or r["sample_count"] <= 0 for r in candidates)
        or len({r["sample_count"] for r in candidates}) != 1
        or min(candidates, key=lambda r: (r["mae"], r["alpha"]))["alpha"] != c["selected_alpha"]
    ):
        raise ValueError("Invalid frozen alpha selection evidence")
    evidence = json.loads((path.parent / "execution.json").read_text())
    if evidence["frozen_configuration_sha256"] != file_digest(path):
        raise ValueError("Frozen configuration digest mismatch")
    metrics_path = path.parent / "metrics.csv"
    if select_model(pd.read_csv(metrics_path)) != c["selected_model"]:
        raise ValueError("Frozen model selection evidence mismatch")
    for relative, digest in c["source_hashes"].items():
        source = (PROJECT_ROOT / relative).resolve()
        if (
            not source.is_relative_to(PROJECT_ROOT / "src/flowcast/forecasting")
            or file_digest(source) != digest
        ):
            raise ValueError("Frozen forecasting source mismatch")
    c["selection_metrics_sha256"] = file_digest(metrics_path)
    return c


def prediction_frame(panel, result, m, experiment_id):
    zones = len(panel.zones)
    n = len(result.target_indices) * zones
    native = result.native[m].ravel()
    final = result.final[m].ravel()
    fallback = result.fallback[m].ravel()
    failed = result.failed[m].ravel()
    history = result.history_index[m].ravel()
    valid_history = history >= 0
    history_ns = np.full(n, pd.NaT.value, dtype=np.int64)
    history_ns[valid_history] = panel.times.as_unit("ns").asi8[history[valid_history]]
    age = np.where(valid_history, np.repeat(result.origin_indices, zones) - history, np.nan)
    native_ok = np.isfinite(native)
    final_ok = np.isfinite(final)
    reason = {
        "B00": "missing_history",
        "B01": "missing_training_statistic",
        "B02": "no_prior_observation",
        "B03": "missing_seasonal_observation",
        "B04": "missing_seasonal_observation",
        "B05": "missing_training_statistic",
        "B06": "uninitialized_model",
    }[result.models[m]]
    failure_code = np.where(failed, "invalid_prediction", None)
    for key, code in result.exceptions.items():
        model, row = map(int, key.split("/"))
        if model == m:
            failure_code[row * zones : (row + 1) * zones] = code
    return pd.DataFrame(
        {
            "experiment_id": experiment_id,
            "input_policy": panel.policy,
            "target_policy": "baseline",
            "model_id": result.models[m],
            "zone_id": np.tile(panel.zones, len(result.target_indices)),
            "split": result.split,
            "origin_utc": panel.times[result.origin_indices].repeat(zones),
            "target_timestamp_utc": panel.times[result.target_indices].repeat(zones),
            "horizon_hours": np.full(n, result.horizon, dtype=np.int16),
            "native_prediction": native,
            "prediction": final,
            "native_prediction_available": native_ok,
            "fallback_used": fallback > 0,
            "fallback_id": np.array([None, "B05", "B01"], dtype=object)[fallback],
            "prediction_available": final_ok,
            "prediction_status": np.select(
                [failed, fallback > 0, final_ok],
                ["failed", "fallback", "native"],
                default="unavailable",
            ),
            "native_unavailable_reason": np.where(
                native_ok, None, np.where(failed, "model_failure", reason)
            ),
            "failure_code": failure_code,
            "history_timestamp_utc": pd.to_datetime(history_ns, utc=True),
            "history_age_hours": pd.array(age, dtype="Int64"),
        }
    )


def evaluation_frame(predictions, baseline, result, m, scales, shared):
    frame = predictions.copy()
    indices = result.target_indices
    zones = len(baseline.zones)
    actual = baseline.values[indices].ravel()
    available = np.isfinite(actual)
    frame["actual"] = pd.array(actual, dtype="Int64")
    frame["target_available"] = baseline.available[indices].ravel()
    frame["source_coverage_available"] = baseline.coverage[indices].ravel()
    frame["dst_ambiguous"] = baseline.ambiguous[indices].ravel()
    frame["timestamp_local"] = baseline.local[indices].repeat(zones)
    frame["mase_scale"] = np.tile(scales, len(indices))
    for prefix, column in (("", "prediction"), ("native_", "native_prediction")):
        error = frame[column].to_numpy() - actual
        frame[f"{prefix}signed_error"] = error
        frame[f"{prefix}absolute_error"] = np.abs(error)
        frame[f"{prefix}squared_error"] = np.square(error)
    for mode, column, label in (
        ("native", "native_prediction", "native"),
        ("fallback_assisted", "prediction", "final"),
    ):
        own = available & np.isfinite(frame[column])
        common = shared[mode].ravel()
        frame[f"{label}_support"] = own
        frame[f"common_{label}_support"] = common
        frame[f"{label}_exclusion_reason"] = np.where(
            ~available,
            "target_unavailable",
            np.where(
                ~own, "prediction_unavailable", np.where(~common, "outside_common_support", None)
            ),
        )
    return frame


def _write_rows(frame, path, schema):
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(frame, schema=schema, preserve_index=False, safe=True)
    pq.write_table(table, path, compression="zstd", row_group_size=65536)


def publish_benchmark(settings, configuration, destination, split="test"):
    if split not in ("validation", "test"):
        raise ValueError("Expected validation or test split")
    configuration = Path(configuration)
    destination = Path(destination).resolve()
    c = read_configuration(configuration)
    dataset = settings.dataset.resolve()
    if (
        destination == dataset
        or destination.is_relative_to(dataset)
        or dataset.is_relative_to(destination)
    ):
        raise ValueError("Forecast outputs must be separate from canonical data")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.mkdir()
    started = time.perf_counter()
    (destination / "configuration.json").write_bytes(configuration.read_bytes())
    start_record = {
        "started_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "code": code_provenance(),
        "configuration_sha256": file_digest(configuration),
        "split": split,
    }
    (destination / "execution-start.json").write_text(json.dumps(start_record, indent=2))
    through = 10 if split == "validation" else 12
    baseline = load_panel(settings, through_month=through)
    r3 = load_panel(settings, "r3", through_month=through)
    if baseline.provenance["manifest_sha256"] != c["data_manifest_sha256"]:
        raise ValueError("Frozen dataset identity mismatch")
    if any(
        baseline.provenance["consumed_hashes"].get(k) != v
        for k, v in c["validation_consumed_hashes"].items()
    ):
        raise ValueError("Frozen consumed input identity mismatch")
    training = baseline.times < BOUNDS["training"][1]
    scales = seasonal_scales(baseline.values[training])
    tables = []
    counts = []
    calendars = []
    row_counts = {}
    for h in HORIZONS:
        left, right, shared, table, count = paired_results(
            baseline, r3, split, h, c["selected_alpha"]
        )
        tables.append(table)
        counts.append(count)
        actual = baseline.values[left.target_indices]
        for panel, result in ((baseline, left), (r3, right)):
            calendars.append(calendar_errors(result, panel, actual))
            for m, model in enumerate(MODELS):
                stem = f"{split}/{panel.policy}/h{h:02}-{model}.parquet"
                predictions = prediction_frame(panel, result, m, destination.name)
                _write_rows(predictions, destination / "predictions" / stem, PREDICTION_SCHEMA)
                evaluation = evaluation_frame(predictions, baseline, result, m, scales, shared)
                _write_rows(evaluation, destination / "evaluation" / stem, EVALUATION_SCHEMA)
                row_counts[stem] = len(predictions)
            if result.failed.any():
                raise ValueError(
                    "Model failures retained in incomplete run; benchmark not accepted"
                )
        print(f"Published {split} horizon {h}", flush=True)
    metrics = pd.concat(tables, ignore_index=True)
    for folder in ("metrics", "analysis"):
        (destination / folder).mkdir()
    metrics.to_parquet(destination / "metrics/all.parquet", index=False, compression="zstd")
    metrics[metrics.aggregation == "pooled"].to_csv(destination / "metrics/pooled.csv", index=False)
    pd.concat(counts, ignore_index=True).to_csv(destination / "metrics/coverage.csv", index=False)
    pd.concat(calendars, ignore_index=True).to_csv(
        destination / "analysis/calendar-errors.csv", index=False
    )
    metrics[metrics.aggregation == "per_zone"].merge(
        baseline.geography, left_on="zone_id", right_index=True, how="left"
    ).to_parquet(destination / "analysis/zone-metrics.parquet", index=False, compression="zstd")
    plot_metrics(metrics, destination / "analysis/mae-by-horizon.png")
    manifest = {
        "schema_version": 1,
        "protocol_version": PROTOCOL_VERSION,
        "split": split,
        **start_record,
        "completed_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "selection": c,
        "input_provenance": {"baseline": baseline.provenance, "r3": r3.provenance},
        "settings": {"memory_limit": settings.memory_limit, "threads": settings.threads},
        "versions": {
            n: version(n)
            for n in ("flowcast", "numpy", "pandas", "pyarrow", "duckdb", "matplotlib")
        },
        "platform": platform.platform(),
        "seconds": time.perf_counter() - started,
        "memory": memory_snapshot(),
        "row_counts": row_counts,
        "source_hashes": {
            p.relative_to(PROJECT_ROOT).as_posix(): file_digest(p)
            for p in (PROJECT_ROOT / "src/flowcast/forecasting").glob("*.py")
        },
        "artifact_hashes": {
            p.relative_to(destination).as_posix(): file_digest(p)
            for p in destination.rglob("*")
            if p.is_file()
        },
    }
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return destination


def verify_publication(directory):
    directory = Path(directory)
    m = json.loads((directory / "manifest.json").read_text())
    if m["schema_version"] != 1 or m["protocol_version"] != PROTOCOL_VERSION:
        raise ValueError("Unsupported forecasting publication")
    expected_stems = {
        f"{m['split']}/{policy}/h{h:02}-{model}.parquet"
        for policy in ("baseline", "r3")
        for h in HORIZONS
        for model in MODELS
    }
    if set(m["row_counts"]) != expected_stems:
        raise ValueError("Missing model, policy or horizon publication scope")
    inventory = {
        p.relative_to(directory).as_posix()
        for p in directory.rglob("*")
        if p.is_file() and p != directory / "manifest.json"
    }
    if inventory != set(m["artifact_hashes"]):
        raise ValueError("Publication inventory mismatch")
    for relative, digest in m["artifact_hashes"].items():
        if file_digest(directory / relative) != digest:
            raise ValueError(f"Artifact digest mismatch: {relative}")
    for stem, n in m["row_counts"].items():
        for category, schema in (
            ("predictions", PREDICTION_SCHEMA),
            ("evaluation", EVALUATION_SCHEMA),
        ):
            path = directory / category / stem
            f = pq.ParquetFile(path)
            if f.schema_arrow != schema or f.metadata.num_rows != n:
                raise ValueError("Published row schema/count mismatch")
    if file_digest(directory / "configuration.json") != m["configuration_sha256"]:
        raise ValueError("Published configuration mismatch")
    return {
        "files": len(inventory),
        "prediction_rows": sum(m["row_counts"].values()),
        "seconds": m["seconds"],
        "memory": m["memory"],
    }
