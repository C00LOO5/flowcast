"""Verified local ML inference without scoring labels or an API service."""

import json
from dataclasses import dataclass, replace
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from flowcast.config import PROJECT_ROOT
from flowcast.forecasting.data import SCHEMA, Panel
from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.features import build_features, feature_contract
from flowcast.forecasting.ml_data import verify_identity
from flowcast.forecasting.ml_uncertainty import postprocess
from flowcast.forecasting.protocol import TIMEZONE
from flowcast.forecasting.quantiles import load_quantile
from flowcast.forecasting.ridge import load_ridge
from flowcast.forecasting.trees import load_tree
from flowcast.preprocessing.inputs import validate_reference
from flowcast.preprocessing.storage import file_digest


def read_publication(path):
    """Require completion and bounded digest-checked children, without overwriting."""
    path = Path(path).resolve()
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    for relative, digest in manifest["artifact_hashes"].items():
        child = (path / relative).resolve()
        if not child.is_relative_to(path) or file_digest(child) != digest:
            raise ValueError("Publication artifact identity mismatch")
    return manifest


@dataclass
class LoadedModel:
    estimator: object
    manifest: dict
    digest: str
    geography: pd.DataFrame
    reference_digest: str
    selection_available_at: str | None = None


def load_model(bundle_path, reference_override=None):
    path = Path(bundle_path)
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    loader = {"ML01": load_ridge, "ML02": load_tree, "ML03": load_tree, "U01": load_quantile}
    if manifest["model_id"] not in loader:
        raise ValueError("Unsupported ML model family")
    model = loader[manifest["model_id"]](path)
    dataset = manifest["fitting"]["dataset"]
    if dataset["feature_contract"] != feature_contract(model.transform.feature_set):
        raise ValueError("Model feature contract mismatch")
    publications = dataset["input_provenance"]["publications"]
    digests = {p["reference_sha256"] for p in publications}
    reference = Path(reference_override or publications[0]["reference_resolved"])
    if digests != {file_digest(reference)}:
        raise ValueError("Reference override must match original digest")
    zones = validate_reference(reference)
    geography = pd.read_csv(reference, keep_default_na=False).set_index("LocationID").loc[zones]
    return LoadedModel(
        model, manifest, file_digest(path / "manifest.json"), geography, digests.pop()
    )


def utc_hour(value):
    timestamp = pd.Timestamp(value)
    if timestamp.tzinfo is None or timestamp != timestamp.floor("h"):
        raise ValueError("Timezone-aware exact hourly timestamp required")
    return timestamp.tz_convert("UTC")


def inference_features(model, history, origin_utc, *, issued_at, settings=None):
    origin, issued = utc_hour(origin_utc), utc_hour(issued_at)
    fitting = model.manifest["fitting"]["dataset"]
    if issued < pd.Timestamp(fitting["fit_end"]) or issued < origin + pd.Timedelta(hours=1):
        raise ValueError("Fitted parameters or completed origin hour unavailable at issuance")
    if model.selection_available_at and issued < pd.Timestamp(model.selection_available_at):
        raise ValueError("Frozen validation selection unavailable at this logical issuance")
    earliest = max(pd.Timestamp(fitting["fit_start"]), origin - pd.Timedelta(hours=671))
    required = pd.date_range(earliest, origin, freq="h")
    positions = history.times.get_indexer(required)
    if len(required) == 0 or np.any(positions < 0):
        raise ValueError("Insufficient exact elapsed historical context")
    if not np.array_equal(
        history.zones, model.geography.index.to_numpy()
    ) or not history.geography.loc[history.zones, ["Borough", "service_zone"]].equals(
        model.geography[["Borough", "service_zone"]]
    ):
        raise ValueError("Historical geographical contract mismatch")
    # Prefix slicing happens before the shared builder receives observations/masks.
    view = replace(
        history,
        times=required,
        local=required.tz_convert(TIMEZONE).tz_localize(None),
        values=history.values[positions],
        available=history.available[positions],
        coverage=history.coverage[positions],
        ambiguous=history.ambiguous[positions],
    )
    return build_features(
        view,
        pd.DatetimeIndex([origin]),
        model.estimator.config.horizon,
        model.estimator.transform.feature_set,
        issued_at=issued,
        settings=settings,
    )


def predict(model, feature_batch):
    result = model.estimator.predict(feature_batch)
    result["schema_version"] = "phase04-predictions-v1"
    result["model_id"] = model.manifest["model_id"]
    result["model_bundle_sha256"] = model.digest
    if model.manifest["model_id"] == "U01":
        result["quantile"] = model.estimator.config.alpha
    return result


def predict_quantiles(models, feature_batch):
    models = sorted(models, key=lambda m: m.estimator.config.alpha)
    if [m.estimator.config.alpha for m in models] != [0.1, 0.5, 0.9]:
        raise ValueError("The complete ordered quantile triple is required")
    rows = [predict(m, feature_batch) for m in models]
    raw = np.column_stack([r.raw_prediction for r in rows])
    constrained, final, valid, crossing, magnitude = postprocess(raw)
    intervals = rows[0][["zone_id", "origin_utc", "target_timestamp_utc", "horizon_hours"]].copy()
    intervals["interval_available"] = valid
    intervals["raw_crossing"] = crossing
    intervals["raw_crossing_magnitude"] = magnitude
    intervals["lower"] = final[:, 0]
    intervals["upper"] = final[:, 2]
    for i, row in enumerate(rows):
        row["constrained_quantile"] = constrained[:, i]
        row["rearranged_quantile"] = final[:, i]
        row["prediction"] = final[:, i]
        row["prediction_available"] = valid
        row["prediction_status"] = np.where(valid, "native", "failed")
        row["failure_code"] = np.where(valid, None, "nonfinite_quantile_triple")
        row["interval_available"] = valid
    return pd.concat(rows, ignore_index=True), intervals


def load_freeze(path):
    path = Path(path).resolve()
    manifest = read_publication(path)
    config = json.loads((path / "configuration.json").read_text(encoding="utf-8"))
    if manifest["version"] != "phase04-freeze-v1" or config["version"] != "phase04-freeze-v1":
        raise ValueError("Unsupported freeze contract")
    verify_identity(config["inference_source_identity"])
    verify_identity(config["statistical_source_identity"])
    if any(version(n) != v for n, v in config["inference_source_identity"]["versions"].items()):
        raise ValueError("Frozen inference dependency mismatch")
    if file_digest(PROJECT_ROOT / "uv.lock") != config["lockfile_sha256"]:
        raise ValueError("Frozen dependency lock identity mismatch")
    root = path.parent
    expected = {f"{m}-h{h:02}" for m in ("ML01", "ML02", "ML03") for h in (1, 3, 6, 24)}
    expected |= {f"U01-q{q:02}" for q in (10, 50, 90)}
    if set(config["models"]) != expected:
        raise ValueError("Frozen model registry incomplete")
    for item in config["models"].values():
        model_path = (root / item["path"]).resolve()
        if (
            not model_path.is_relative_to(root)
            or file_digest(model_path / "manifest.json") != item["manifest_sha256"]
        ):
            raise ValueError("Frozen model reference identity mismatch")
    for name, digest in config["evidence_hashes"].items():
        evidence = (root / name / "manifest.json").resolve()
        if not evidence.is_relative_to(root) or file_digest(evidence) != digest:
            raise ValueError("Frozen selection evidence identity mismatch")
    statistical = config["statistics"]
    stats_path = (root / statistical["training_manifest_path"]).resolve()
    if (
        not stats_path.is_relative_to(root)
        or file_digest(stats_path) != statistical["training_manifest_sha256"]
    ):
        raise ValueError("Frozen statistical identity mismatch")
    stats = json.loads(stats_path.read_text())
    if file_digest(stats_path.parent / "statistics.npz") != stats["statistics_sha256"]:
        raise ValueError("Frozen statistical scale artifact corrupted")
    return config, root


def frozen_model(config, root, key, reference_override=None):
    item = config["models"][key]
    model = load_model(root / item["path"], reference_override)
    m = model.manifest
    expected = (
        f"U01-q{int(m['configuration']['alpha'] * 100):02}"
        if m["model_id"] == "U01"
        else f"{m['model_id']}-h{m['configuration']['horizon']:02}"
    )
    if (
        expected != key
        or model.digest != item["manifest_sha256"]
        or m["configuration"] != item["configuration"]
        or m["feature_names"] != item["feature_names"]
        or m["versions"] != item["versions"]
        or m["artifact_hashes"]["transform.json"] != item["transform_sha256"]
        or m["fitting"]["dataset"]["feature_contract"] != config["feature_contract"]
    ):
        raise ValueError("Frozen model/configuration/schema identity mismatch")
    model.selection_available_at = config["experiment_A"]["selection_available_at_utc"]
    return model


def run_cli(args):
    config, root = load_freeze(args.freeze)
    if args.command == "ml-validate":
        for key in config["models"]:
            frozen_model(config, root, key, args.reference)
        print(
            f"Verified {len(config['models'])} frozen model bundles; no forecasting outcomes read."
        )
        return 0
    origin, issued = utc_hour(args.origin), utc_hour(args.issued_at)
    if issued < pd.Timestamp(config["experiment_A"]["selection_available_at_utc"]):
        raise ValueError("Frozen validation selection unavailable at this logical issuance")
    if args.model == "U01" and args.horizon != 1:
        raise ValueError("U01 supports h1 only")
    keys = (
        [f"U01-q{q:02}" for q in (10, 50, 90)]
        if args.model == "U01"
        else [f"{args.model}-h{args.horizon:02}"]
    )
    models = [frozen_model(config, root, key, args.reference) for key in keys]
    reference = (
        args.reference
        or models[0].manifest["fitting"]["dataset"]["input_provenance"]["publications"][0][
            "reference_resolved"
        ]
    )
    history = history_from_parquet(args.history, reference, origin)
    features = inference_features(models[0], history, origin, issued_at=issued)
    if args.model == "U01":
        prediction, intervals = predict_quantiles(models, features)
    else:
        prediction, intervals = predict(models[0], features), None
    destination = Path(args.destination)
    destination.mkdir(parents=True, exist_ok=False)
    prediction.to_parquet(destination / "predictions.parquet", index=False)
    if intervals is not None:
        intervals.to_parquet(destination / "intervals.parquet", index=False)
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-inference-v1",
            "completed_at_utc": now(),
            "freeze_sha256": file_digest(Path(args.freeze) / "configuration.json"),
            "history_sha256": file_digest(args.history),
            "reference_sha256": models[0].reference_digest,
            "model_hashes": [m.digest for m in models],
            "origin_utc": str(origin),
            "issued_at": str(issued),
            "unknown_categories": models[0].estimator.transform.unknown_counts(features),
            "artifact_hashes": {
                p.name: file_digest(p) for p in destination.iterdir() if p.is_file()
            },
        },
    )
    print(f"ML inference publication ready: {destination}")
    return 0


def history_from_parquet(path, reference, origin):
    """Read only source-hour rows <=origin; canonical schema, complete UTC keys."""
    origin = utc_hour(origin)
    schema = pq.read_schema(path)
    if schema.names != list(SCHEMA) or any(schema.field(k).type != v for k, v in SCHEMA.items()):
        raise ValueError("History must use the canonical baseline UTC schema")
    table = pq.read_table(
        path,
        filters=[
            ("timestamp_utc", "<=", origin.to_pydatetime()),
            ("timestamp_utc", ">=", (origin - pd.Timedelta(hours=671)).to_pydatetime()),
        ],
    )
    if table.column_names != list(SCHEMA) or any(
        table.schema.field(k).type != v for k, v in SCHEMA.items()
    ):
        raise ValueError("History must use the canonical baseline UTC schema")
    frame = table.to_pandas().sort_values(["timestamp_utc", "zone_id"])
    zones = np.array(validate_reference(reference), dtype=np.int32)
    times = pd.DatetimeIndex(frame.timestamp_utc.unique())
    expected = pd.MultiIndex.from_product([times, zones], names=["timestamp_utc", "zone_id"])
    if (
        frame.empty
        or not frame.set_index(["timestamp_utc", "zone_id"]).index.equals(expected)
        or not times.equals(pd.date_range(times[0], times[-1], freq="h"))
    ):
        raise ValueError("Incomplete or duplicate history keys")
    local = times.tz_convert(TIMEZONE).tz_localize(None)
    ambiguity = local.tz_localize(TIMEZONE, ambiguous="NaT", nonexistent="raise").isna()
    values = frame.pickup_count.to_numpy(dtype=float, na_value=np.nan)
    available = frame.target_available.to_numpy()
    coverage = frame.source_coverage_available.to_numpy()
    ambiguous = np.repeat(ambiguity, len(zones))
    if (
        frame.drop(columns="pickup_count").isna().any().any()
        or not frame.reconciliation_policy.eq("baseline").all()
        or not np.array_equal(frame.timestamp_local, np.repeat(local.to_numpy(), len(zones)))
        or not np.array_equal(frame.dst_ambiguous, ambiguous)
        or not np.array_equal(available, coverage & ~ambiguous)
        or not np.array_equal(np.isfinite(values), available)
        or np.any(values[available] < 0)
    ):
        raise ValueError("Invalid historical observations, coverage or DST semantics")
    shape = (len(times), len(zones))
    geography = pd.read_csv(reference, keep_default_na=False).set_index("LocationID").loc[zones]
    return Panel(
        times,
        local,
        zones,
        values.reshape(shape),
        available.reshape(shape),
        coverage.reshape(shape),
        ambiguous.reshape(shape),
        "baseline",
        {},
        geography,
    )
