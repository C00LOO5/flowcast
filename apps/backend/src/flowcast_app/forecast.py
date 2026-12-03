"""Origin-bounded application orchestration, reusing every accepted estimator."""

import math
from datetime import UTC, datetime

import numpy as np
import pandas as pd

from flowcast.forecasting.ml_inference import inference_features, predict, predict_quantiles
from flowcast.forecasting.models import BaselineState, calendar_bucket, resolve_fallback
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast_app.config import safe_path
from flowcast_app.data import END, bounded, hour, iso
from flowcast_app.errors import AppError
from flowcast_app.registry import EARLIEST


def now():
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [clean(v) for v in value]
    if value is None or value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat().replace("+00:00", "Z")
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def point(row, model, version, bundle, provenance):
    origin = hour(row["origin_utc"])
    h = int(row["horizon_hours"])
    result = {
        "zone_id": int(row["zone_id"]),
        "origin_utc": iso(origin),
        "logical_issued_at_utc": iso(origin + pd.Timedelta(hours=1)),
        "horizon_hours": h,
        "target_start_utc": iso(origin + pd.Timedelta(hours=h)),
        "target_end_utc": iso(origin + pd.Timedelta(hours=h + 1)),
        "model_id": model,
        "model_version": version,
        "model_identity_id": f"{version}-{model}-h{h:02}",
        "model_bundle_sha256": bundle,
        "target_available": None,
        "target_availability_reason": "not_queried",
        "provenance_id": provenance,
    }
    for key in (
        "raw_prediction",
        "native_prediction",
        "prediction",
        "failure_code",
        "clipped",
        "constraint_version",
        "fallback_id",
        "history_timestamp_utc",
        "history_age_hours",
        "native_unavailable_reason",
    ):
        result[key] = row.get(key)
    for key in ("native_prediction_available", "prediction_available", "fallback_used"):
        result[key] = bool(row[key])
    result["prediction_status"] = row["prediction_status"]
    result["raw_failure_reason"] = (
        "nonfinite_output"
        if "raw_prediction" in row and not np.isfinite(row["raw_prediction"])
        else None
    )
    result["metadata_unavailable_reason"] = (
        None if "raw_prediction" in row else "not_recorded_in_source"
    )
    return clean(result)


def uncertainty(row, version, identities, digests, provenance):
    origin = hour(row["origin_utc"])
    valid = bool(row["interval_available"])
    return clean(
        {
            "zone_id": int(row["zone_id"]),
            "origin_utc": iso(origin),
            "logical_issued_at_utc": iso(origin + pd.Timedelta(hours=1)),
            "horizon_hours": 1,
            "model_id": "U01",
            "model_version": version,
            "target_start_utc": iso(origin + pd.Timedelta(hours=1)),
            "target_end_utc": iso(origin + pd.Timedelta(hours=2)),
            "estimator_identity_ids": identities,
            "model_bundle_sha256": digests,
            "quantiles": {
                "alphas": [0.1, 0.5, 0.9],
                "raw": [row[f"raw_q{q}"] for q in (10, 50, 90)],
                "constrained": [row[f"constrained_q{q}"] for q in (10, 50, 90)],
                "final": [row[f"final_q{q}"] if valid else None for q in (10, 50, 90)],
            },
            "native_prediction_available": [
                bool(np.isfinite(row[f"raw_q{q}"])) for q in (10, 50, 90)
            ],
            "interval_available": valid,
            "lower": row["final_q10"] if valid else None,
            "upper": row["final_q90"] if valid else None,
            "nominal_coverage": 0.8,
            "calibration": "none",
            "raw_crossing": row["raw_crossing"],
            "raw_crossing_magnitude": row["raw_crossing_magnitude"],
            "failure_code": None if valid else "nonfinite_quantile_triple",
            "provenance_id": provenance,
        }
    )


class Forecasts:
    def __init__(self, catalog, registry, observations):
        self.catalog, self.registry, self.observations = catalog, registry, observations

    def compute(self, request):
        origin = hour(request.origin_utc)
        population = (263 if request.zones.all else 1) * (
            len(request.model_ids) * len(request.horizons) + int(request.include_uncertainty)
        )
        bounded(origin, origin + pd.Timedelta(hours=1), population, self.catalog.settings)
        version = request.model_version
        if origin < EARLIEST[version]:
            raise AppError(
                409,
                "model_unavailable_at_origin",
                "The selected model version is unavailable at this logical issuance.",
                earliest_origin_utc=iso(EARLIEST[version]),
                origin_utc=iso(origin),
                logical_issued_at_utc=iso(origin + pd.Timedelta(hours=1)),
                model_version=version,
            )
        if origin >= END:
            raise AppError(409, "origin_outside_history", "Origin is outside retained history.")
        for model in request.model_ids:
            for h in request.horizons:
                self.catalog.require(
                    f"{version}-{model}-h{h:02}"
                    if model.startswith("ML")
                    else "statistics:" + version
                )
        if request.include_uncertainty:
            for q in (10, 50, 90):
                self.catalog.require(f"{version}-U01-q{q}")
        started = now()
        history, context = None, []
        state = None
        fitted = None
        if (
            any(m not in ("B00", "B01", "B05") for m in request.model_ids)
            or request.include_uncertainty
        ):
            history, context = self.observations.history(
                origin, full=any(m in ("B02", "B06") for m in request.model_ids)
            )
        if any(m.startswith("B") for m in request.model_ids):
            fitted = self.registry.fitted(version)
            if any(m in ("B02", "B03", "B04", "B06") for m in request.model_ids):
                state = BaselineState(fitted, 1.0)
                for t, y in zip(history.times, history.values, strict=True):
                    state.update(t, y)
        settings = PreprocessingSettings(
            temp_dir=safe_path(
                self.catalog.settings.workspace, self.catalog.settings.temp_relative
            ),
            memory_limit=self.catalog.settings.memory_limit,
            threads=self.catalog.settings.sql_threads,
        )
        points, intervals, unknown, provenance = [], [], {}, set(context)
        for h in request.horizons:
            features = None
            for name in request.model_ids:
                if name.startswith("ML"):
                    identity = f"{version}-{name}-h{h:02}"
                    model = self.registry.get(version, f"{name}-h{h:02}")
                    if features is None:
                        features = inference_features(
                            model,
                            history,
                            origin,
                            issued_at=origin + pd.Timedelta(hours=1),
                            settings=settings,
                        )
                    rows = predict(model, features)
                    unknown[identity] = model.estimator.transform.unknown_counts(features)
                    for row in rows.to_dict("records"):
                        points.append(point(row, name, version, model.digest, identity))
                    provenance.add(identity)
                else:
                    target = origin + pd.Timedelta(hours=h)
                    if state is not None:
                        prediction = state.predict(name, target)
                    else:
                        native = (
                            np.zeros(263)
                            if name == "B00"
                            else fitted.zone_mean.copy()
                            if name == "B01"
                            else fitted.calendar_mean[calendar_bucket(target)].copy()
                        )
                        prediction = resolve_fallback(
                            native, fitted, name, target, np.full(263, -1)
                        )
                    for i, zone in enumerate(range(1, 264)):
                        code = int(prediction.fallback[i])
                        native, final = prediction.native[i], prediction.final[i]
                        hist = int(prediction.history_index[i])
                        stamp = state.start + pd.Timedelta(hours=hist) if hist >= 0 else None
                        row = {
                            "zone_id": zone,
                            "origin_utc": origin,
                            "horizon_hours": h,
                            "native_prediction": native,
                            "prediction": final,
                            "native_prediction_available": np.isfinite(native),
                            "prediction_available": np.isfinite(final),
                            "fallback_used": code > 0,
                            "fallback_id": {0: None, 1: "B05", 2: "B01"}[code],
                            "prediction_status": "failed"
                            if prediction.failed[i]
                            else "fallback"
                            if code
                            else "native"
                            if np.isfinite(final)
                            else "unavailable",
                            "native_unavailable_reason": None
                            if np.isfinite(native)
                            else "missing_history",
                            "failure_code": "invalid_statistical_output"
                            if prediction.failed[i]
                            else None,
                            "history_timestamp_utc": stamp,
                            "history_age_hours": int((origin - stamp) / pd.Timedelta(hours=1))
                            if stamp is not None
                            else None,
                        }
                        points.append(point(row, name, version, None, "statistics-" + version))
                    provenance.add("statistics-" + version)
            if h == 1 and request.include_uncertainty:
                models = [self.registry.get(version, f"U01-q{q}") for q in (10, 50, 90)]
                if features is None:
                    features = inference_features(
                        models[0],
                        history,
                        origin,
                        issued_at=origin + pd.Timedelta(hours=1),
                        settings=settings,
                    )
                quantiles, bounds = predict_quantiles(models, features)
                identities = [f"{version}-U01-q{q}" for q in (10, 50, 90)]
                for row in bounds.to_dict("records"):
                    subset = quantiles[quantiles.zone_id == row["zone_id"]].sort_values("quantile")
                    for i, q in enumerate((10, 50, 90)):
                        for label, column in (
                            ("raw", "raw_prediction"),
                            ("constrained", "constrained_quantile"),
                            ("final", "prediction"),
                        ):
                            row[f"{label}_q{q}"] = subset.iloc[i][column]
                    intervals.append(
                        uncertainty(
                            row, version, identities, [m.digest for m in models], identities[0]
                        )
                    )
                provenance.update(identities)
        zone = request.zones.zone_id
        if zone is not None:
            points = [p for p in points if p["zone_id"] == zone]
            intervals = [p for p in intervals if p["zone_id"] == zone]
        warnings = []
        if any(not p["prediction_available"] for p in points):
            warnings.append(
                {"code": "prediction_failures", "message": "Some predictions unavailable."}
            )
        meta = {
            "row_count": len(points) + len(intervals),
            "provenance_ids": sorted(provenance),
            "context_provenance_ids": context,
            "warnings": warnings,
            "origin_utc": iso(origin),
            "logical_issued_at_utc": iso(origin + pd.Timedelta(hours=1)),
            "computation_started_at_utc": started,
            "computation_completed_at_utc": now(),
            "history_start_utc": iso(history.times[0]) if history is not None else None,
            "history_end_utc": iso(origin + pd.Timedelta(hours=1)) if history is not None else None,
            "observation_source_max_utc": iso(origin) if history is not None else None,
            "unknown_category_counts": unknown,
            "requested_zones": [zone] if zone else "all",
            "returned_zones": [zone] if zone else list(range(1, 264)),
            "assumption": "Retrospective timely completed-hour observations; not live TLC data.",
        }
        return {"points": points, "uncertainty": intervals}, clean(meta)
