"""Read retained evidence; never compute replacement forecasts or benchmark metrics."""

import json

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from flowcast_app.data import bounded, hour, iso
from flowcast_app.errors import AppError
from flowcast_app.forecast import clean, point, uncertainty
from flowcast_app.registry import FULL, ORIGINAL

EVIDENCE = {
    "validation-2025": (
        ORIGINAL,
        "2025-09-01T04:00:00Z",
        "2025-11-01T04:00:00Z",
        "phase04-stage-b-v1",
    ),
    "A-2025": (
        ORIGINAL,
        "2025-11-01T04:00:00Z",
        "2026-01-01T05:00:00Z",
        "phase04-stage-c-v1/historical-comparison-v1",
    ),
    "B-2026": (
        FULL,
        "2026-01-01T05:00:00Z",
        "2026-04-01T04:00:00Z",
        "phase04-stage-c-v1/generalization-v1",
    ),
}


class EvidenceRepository:
    def __init__(self, catalog, artifacts):
        self.catalog, self.artifacts = catalog, artifacts

    def read(self, relative, conditions="TRUE", parameters=None, exclude_actual=False):
        key = self.artifacts.key("processed", relative)
        columns = "*"
        if exclude_actual:
            names = pq.read_schema(self.catalog.verify(key)).names
            names = [
                n
                for n in names
                if n
                not in ("actual", "target_available", "source_coverage_available", "dst_ambiguous")
            ]
            columns = ",".join('"' + n + '"' for n in names)
        return self.artifacts.frame(key, conditions, parameters, columns), key

    def replay(self, request):
        models, horizons = request.parsed()
        start, end = hour(request.origin_start_utc), hour(request.origin_end_utc)
        zones = [request.zone_id] if request.zone_id is not None else list(range(1, 264))
        count = (
            int((end - start) / pd.Timedelta(hours=1))
            * len(zones)
            * (len(models) * len(horizons) + int(request.include_uncertainty))
        )
        bounded(start, end, count, self.catalog.settings, self.catalog.settings.hourly_hours)
        version, S, E, root = EVIDENCE[request.evidence_id]
        if start < hour(S) - pd.Timedelta(hours=1) or end > hour(E) - pd.Timedelta(hours=1):
            raise AppError(409, "observation_range_unavailable", "Outside retained origin period.")
        self.catalog.require("replay:" + request.evidence_id)
        conditions = "origin_utc>=? AND origin_utc<? AND zone_id IN (SELECT unnest(?))"
        params = [start.to_pydatetime(), end.to_pydatetime(), zones]
        points, intervals, gaps, provenance = [], [], [], set()
        for h in horizons:
            for model in models:
                if model.startswith("ML"):
                    if request.evidence_id == "validation-2025":
                        key = "validation-" + model + f"-h{h:02}"
                        frame = self.artifacts.frame(key, conditions, params)
                    else:
                        frame, key = self.read(
                            root + f"/predictions-h{h:02}-{model}.parquet", conditions, params, True
                        )
                elif request.evidence_id == "A-2025":
                    key = f"A-{model}-h{h:02}"
                    names = pq.read_schema(self.catalog.verify(key)).names
                    columns = ",".join(
                        '"' + n + '"'
                        for n in names
                        if n
                        not in (
                            "actual",
                            "target_available",
                            "source_coverage_available",
                            "dst_ambiguous",
                        )
                    )
                    frame = self.artifacts.frame(key, conditions, params, columns)
                else:
                    filename = (
                        f"references/A-h{h:02}/reference.parquet"
                        if request.evidence_id == "validation-2025"
                        else f"reference-h{h:02}.parquet"
                    )
                    frame, key = self.read(root + "/" + filename, conditions, params, True)
                    frame["native_prediction"] = frame[model + "_native"]
                    frame["prediction"] = frame[model]
                    native = np.isfinite(frame.native_prediction)
                    final = np.isfinite(frame.prediction)
                    frame["native_prediction_available"] = native
                    frame["prediction_available"] = final
                    frame["fallback_used"] = ~native & final
                    frame["fallback_id"] = (
                        frame[model + "_fallback_code"].map({1: "B05", 2: "B01"})
                        if model + "_fallback_code" in frame
                        else None
                    )
                    frame["prediction_status"] = np.where(
                        native, "native", np.where(final, "fallback", "unavailable")
                    )
                identity = f"{version}-{model}-h{h:02}"
                digest = self.catalog.entries[identity].sha256 if model.startswith("ML") else None
                for row in frame.to_dict("records"):
                    points.append(point(row, model, version, digest, key))
                provenance.add(key)
                actual = set(frame.origin_utc.unique())
                for t in pd.date_range(start, end, freq="h", inclusive="left"):
                    if t not in actual:
                        reason = (
                            "boundary_excluded"
                            if t >= hour(E) - pd.Timedelta(hours=h)
                            else "missing_retained_key"
                        )
                        if (
                            gaps
                            and gaps[-1]["model_id"] == model
                            and gaps[-1]["horizon_hours"] == h
                            and gaps[-1]["origin_end_utc"] == iso(t)
                            and gaps[-1]["reason"] == reason
                        ):
                            gaps[-1]["origin_end_utc"] = iso(t + pd.Timedelta(hours=1))
                        else:
                            gaps.append(
                                {
                                    "model_id": model,
                                    "horizon_hours": h,
                                    "origin_start_utc": iso(t),
                                    "origin_end_utc": iso(t + pd.Timedelta(hours=1)),
                                    "reason": reason,
                                }
                            )
        if request.include_uncertainty:
            filename = (
                "uncertainty-validation-v1/intervals.parquet"
                if request.evidence_id == "validation-2025"
                else "quantile-intervals.parquet"
            )
            frame, key = self.read(root + "/" + filename, conditions, params, True)
            identities = [f"{version}-U01-q{q}" for q in (10, 50, 90)]
            digests = [self.catalog.entries[k].sha256 for k in identities]
            for row in frame.to_dict("records"):
                intervals.append(uncertainty(row, version, identities, digests, key))
            provenance.add(key)
        points.sort(
            key=lambda r: (r["origin_utc"], r["horizon_hours"], r["model_id"], r["zone_id"])
        )
        warnings = (
            [
                {
                    "code": "selection_evidence_not_deployment_replay",
                    "message": "Validation diagnostics, not selected-model deployment replay.",
                }
            ]
            if request.evidence_id == "validation-2025"
            else []
        )
        return {"points": points, "uncertainty": intervals}, {
            "row_count": len(points) + len(intervals),
            "provenance_ids": sorted(provenance),
            "warnings": warnings,
            "schedule_gaps": gaps,
        }

    def dimensions(self, evidence_id):
        """Discover only dimensions actually retained in verified small metric tables."""
        _, _, _, root = EVIDENCE[evidence_id]
        point_file = (
            "final-validation-v1/metrics.parquet"
            if evidence_id == "validation-2025"
            else "metrics.parquet"
        )
        quantile_file = (
            "uncertainty-validation-v1/metrics.parquet"
            if evidence_id == "validation-2025"
            else "uncertainty-metrics.parquet"
        )
        points, point_key = self.read(root + "/" + point_file)
        quantiles, quantile_key = self.read(root + "/" + quantile_file)
        mode = "mode" if evidence_id == "validation-2025" else "scoring_mode"

        def values(frame, column):
            return sorted(frame[column].dropna().unique().tolist())

        population_keys = []
        if evidence_id != "validation-2025":
            try:
                population_key = self.artifacts.key(
                    "processed", root + "/uncertainty-populations.json"
                )
                self.catalog.verify(population_key)
                population_keys = [population_key]
            except (KeyError, AppError):
                pass
        return {
            "point_models": values(points, "model_id"),
            "point_horizons": values(points, "horizon"),
            "scoring_modes": values(points, mode),
            "point_aggregations": values(points, "aggregation"),
            "point_metrics": values(points, "metric"),
            "uncertainty_aggregations": values(quantiles, "aggregation"),
            "uncertainty_metrics": [
                n
                for n in quantiles.columns
                if n
                not in ("aggregation", "group", "sample_count", "zone_count", "undefined_reason")
            ],
            "all_finite_crossing_metrics": [
                "finite_triples",
                "raw_crossing_count_all_finite",
                "raw_crossing_rate_all_finite",
            ]
            if population_keys
            else [],
            "uncertainty_groups": {
                a: values(quantiles[quantiles.aggregation == a], "group")
                for a in ("activity", "borough")
            },
            "all_finite_crossing_aggregations": ["pooled"] if population_keys else [],
            "provenance_ids": [point_key, quantile_key, *population_keys],
        }

    def evaluations(self, request):
        version, _, _, root = EVIDENCE[request.evidence_id]
        self.catalog.require("evaluations:" + request.evidence_id)
        if request.model_id != "U01":
            filename = (
                "final-validation-v1/metrics.parquet"
                if request.evidence_id == "validation-2025"
                else "metrics.parquet"
            )
            mode = "mode" if request.evidence_id == "validation-2025" else "scoring_mode"
            sql = f"model_id=? AND horizon=? AND {mode}=? AND aggregation=?"
            params = [
                request.model_id,
                request.horizon_hours,
                request.scoring_mode,
                request.aggregation,
            ]
            if request.zone_id is not None:
                sql += " AND zone_id=?"
                params.append(request.zone_id)
            if request.metric:
                if request.metric not in ("mae", "rmse", "wape", "mase", "mean_signed_error"):
                    raise AppError(422, "invalid_request", "Unknown metric.")
                sql += " AND metric=?"
                params.append(request.metric)
            frame, key = self.read(root + "/" + filename, sql, params)
            rows = frame.to_dict("records")
        else:
            filename = (
                "uncertainty-validation-v1/metrics.parquet"
                if request.evidence_id == "validation-2025"
                else "uncertainty-metrics.parquet"
            )
            sql = "aggregation=?"
            params = [request.aggregation]
            group = str(request.zone_id) if request.zone_id is not None else request.group
            if group is not None:
                sql += ' AND "group"=?'
                params.append(group)
            frame, key = self.read(root + "/" + filename, sql, params)
            fields = [
                n
                for n in frame.columns
                if n
                not in ("aggregation", "group", "sample_count", "zone_count", "undefined_reason")
            ]
            population_fields = [
                "finite_triples",
                "raw_crossing_count_all_finite",
                "raw_crossing_rate_all_finite",
            ]
            populations = None
            population_key = None
            if request.evidence_id != "validation-2025" and request.aggregation == "pooled":
                path = root + "/uncertainty-populations.json"
                population_key = self.artifacts.key("processed", path)
                populations = json.loads(
                    self.catalog.verify(population_key).read_text(encoding="utf-8")
                )
                fields += population_fields
            if request.metric in population_fields and populations is None:
                raise AppError(
                    404,
                    "evidence_not_recorded",
                    "All-finite crossing statistics are retained only for A/B pooled evidence.",
                )
            if request.metric and request.metric not in fields:
                raise AppError(422, "invalid_request", "Unknown uncertainty metric.")
            rows = []
            supplement = None
            if request.evidence_id == "validation-2025" and request.aggregation == "macro":
                try:
                    self.catalog.require("validation-supplement")
                    path = "phase04-validation-uncertainty-supplement-v1/summary.json"
                    supplement = json.loads(
                        self.catalog.verify(self.artifacts.key("processed", path)).read_text()
                    )
                except AppError:
                    pass
            for source in frame.to_dict("records"):
                for field in [request.metric] if request.metric else fields:
                    row = {
                        **source,
                        "metric": field,
                        "value": (
                            {
                                "finite_triples": populations["finite_triples"],
                                "raw_crossing_count_all_finite": populations[
                                    "raw_crossed_finite_triples"
                                ],
                                "raw_crossing_rate_all_finite": populations[
                                    "raw_crossing_rate_all_finite"
                                ],
                            }[field]
                            if field in population_fields
                            else source[field]
                        ),
                        "zone_id": int(source["group"])
                        if request.aggregation == "per_zone"
                        else None,
                    }
                    if field in population_fields:
                        row.update(
                            population_id="all_finite_predictions",
                            population_name="All finite predictions",
                            sample_count=populations["finite_triples"],
                            numerator=populations["raw_crossed_finite_triples"],
                            denominator=populations["finite_triples"],
                            provenance_id=population_key,
                        )
                    elif field in ("raw_crossing_count", "raw_crossing_rate"):
                        row.update(
                            population_id="available_target_predictions",
                            population_name="Available-target predictions",
                        )
                        # Macro rates/counts are not pooled sufficient statistics.
                        if request.aggregation != "macro":
                            row.update(
                                numerator=source["raw_crossing_count"],
                                denominator=source["sample_count"],
                            )
                    if supplement and field in supplement["metrics"]:
                        row["value"] = supplement["metrics"][field]["value"]
                        row["supplement_provenance_id"] = "validation-supplement"
                    rows.append(row)
        if not rows:
            raise AppError(
                404, "evidence_not_recorded", "Requested evidence dimension is not recorded."
            )
        if len(rows) > self.catalog.settings.row_limit:
            raise AppError(422, "query_population_exceeded", "Narrow the metric selection.")
        result = []
        for row in rows:
            metric = row["metric"]
            value = clean(row["value"])
            zones = clean(row.get("zone_count"))
            result.append(
                clean(
                    {
                        "evidence_id": request.evidence_id,
                        "model_version": version,
                        "model_id": request.model_id,
                        "horizon_hours": request.horizon_hours,
                        "scoring_mode": request.scoring_mode,
                        "aggregation": request.aggregation,
                        "zone_id": row.get("zone_id"),
                        "group": row.get("group"),
                        "metric": metric,
                        "value": value,
                        "units": "ratio"
                        if metric
                        in ("wape", "coverage", "raw_crossing_rate", "raw_crossing_rate_all_finite")
                        else "dimensionless"
                        if metric == "mase"
                        else "count"
                        if metric.startswith(("available_", "negative_"))
                        or metric
                        in (
                            "scheduled",
                            "interval_available",
                            "raw_crossing_count",
                            "raw_crossing_count_all_finite",
                            "finite_triples",
                            "postprocessed_crossing_count",
                        )
                        else "recorded_pickups_per_zone_hour",
                        "undefined_reason": clean(row.get("undefined_reason"))
                        or ("not_recorded_in_source" if value is None else None),
                        "sample_count": int(row["sample_count"]),
                        "zone_count": zones,
                        "excluded_zone_count": 263 - int(zones) if zones is not None else None,
                        "support_id": (
                            f"{request.evidence_id}:h{request.horizon_hours}:{request.scoring_mode}"
                            + (
                                f":{request.model_id}"
                                if request.scoring_mode.endswith("_own")
                                else ""
                            )
                            + (
                                f":U01:{row['population_id']}:{request.aggregation}:{row.get('group')}"
                                if row.get("population_id")
                                else ""
                            )
                        ),
                        "population_id": row.get("population_id"),
                        "population_name": row.get("population_name"),
                        "numerator": row.get("numerator"),
                        "denominator": row.get("denominator"),
                        "training_scale_id": (
                            "A-jan-aug-2025" if version == ORIGINAL else "B-full-2025"
                        )
                        if metric == "mase"
                        else None,
                        "provenance_id": row.get("provenance_id", key),
                        "supplement_provenance_id": row.get("supplement_provenance_id"),
                    }
                )
            )
        return result, {
            "row_count": len(result),
            "provenance_ids": sorted(
                {row["provenance_id"] for row in result}
                | {
                    row["supplement_provenance_id"]
                    for row in result
                    if row["supplement_provenance_id"]
                }
            ),
            "warnings": [],
        }
