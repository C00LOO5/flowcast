"""Loopback HTTP boundary with bounded admission ahead of worker-thread work."""

import logging
from contextlib import asynccontextmanager
from time import perf_counter
from typing import Annotated
from uuid import uuid4

import pandas as pd
from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException

from flowcast_app.config import Settings
from flowcast_app.contracts import (
    AggregateRow,
    CatalogData,
    Envelope,
    EvaluationQuery,
    ForecastData,
    ForecastRequest,
    MetricRow,
    ObservationQuery,
    ObservationRow,
    ReplayQuery,
    ZoneRow,
)
from flowcast_app.data import END, START, hour, iso
from flowcast_app.errors import AppError, unavailable
from flowcast_app.evidence import EVIDENCE
from flowcast_app.forecast import clean, now
from flowcast_app.logging import request_log
from flowcast_app.registry import EARLIEST, FULL, ORIGINAL
from flowcast_app.service import Services


def create_app(settings=None, services=None):
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app):
        if services is not None:
            app.state.services = services
        else:
            try:
                app.state.services = await run_in_threadpool(Services, settings)
            except (OSError, ValueError, KeyError):
                app.state.services = None
        try:
            yield
        finally:
            operations = getattr(app.state, "operations", None)
            if operations is not None:
                await run_in_threadpool(operations.close)
            if app.state.services is not None:
                await run_in_threadpool(app.state.services.close)

    app = FastAPI(title="FlowCast local historical API", version="1.0", lifespan=lifespan)

    @app.middleware("http")
    async def log_request(request, call_next):
        request.state.request_id = uuid4().hex
        started = perf_counter()
        if any(len(request.query_params.getlist(k)) > 1 for k in request.query_params):
            return await app_error(
                request,
                AppError(422, "invalid_request", "Repeated query parameters are unsupported."),
            )
        if request.url.path.startswith("/health/") and request.query_params:
            return await app_error(
                request, AppError(422, "invalid_request", "Health endpoints accept no parameters.")
            )
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        request_log(
            request.state.request_id,
            request.url.path[:160],
            response.status_code,
            perf_counter() - started,
            rows=getattr(request.state, "row_count", 0),
        )
        return response

    @app.exception_handler(AppError)
    async def app_error(request, error):
        headers = {"X-Request-ID": request.state.request_id}
        if error.status == 429:
            headers["Retry-After"] = "1"
        return JSONResponse(
            {
                "schema_version": "phase06-operations-api-v1"
                if request.url.path.startswith("/api/v1/operations")
                else "phase07-decision-api-v1"
                if request.url.path.startswith("/api/v1/decisions")
                else "phase05-api-v1",
                "request_id": request.state.request_id,
                "error": {
                    "code": error.code,
                    "message": error.message,
                    "details": clean(error.details),
                },
            },
            status_code=error.status,
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation(request, error):
        return await app_error(
            request,
            AppError(
                422,
                "invalid_request",
                "Request validation failed.",
                fields=[{"location": list(e["loc"]), "type": e["type"]} for e in error.errors()][
                    :20
                ],
            ),
        )

    @app.exception_handler(HTTPException)
    async def routing_error(request, error):
        response = await app_error(
            request,
            AppError(
                error.status_code,
                "resource_not_found"
                if error.status_code == 404
                else "method_not_allowed"
                if error.status_code == 405
                else "http_error",
                "Resource not found."
                if error.status_code == 404
                else "Request could not be completed.",
            ),
        )
        if error.headers and "Allow" in error.headers:
            response.headers["Allow"] = error.headers["Allow"]
        return response

    @app.exception_handler(Exception)
    async def internal(request, error):
        logging.getLogger("flowcast_app").exception("Internal application request failed")
        return await app_error(
            request, AppError(500, "internal_error", "Internal application error.")
        )

    def svc():
        value = app.state.services
        if value is None:
            raise unavailable("runtime")
        return value

    def envelope(request, mode, data, meta, kind):
        request.state.row_count = meta["row_count"]
        return Envelope[kind](
            request_id=request.state.request_id,
            generated_at_utc=now(),
            mode=mode,
            data=clean(data),
            meta=clean(meta),
        )

    async def work(request, mode, operation, kind, heavy=False):
        services = svc()

        def execute():
            began = perf_counter()
            try:
                data, meta = operation(services)
            except (OSError, ValueError, KeyError) as exc:
                raise unavailable("inference" if heavy else "historical_access") from exc
            elapsed = perf_counter() - began
            if elapsed > services.settings.operation_budget_seconds:
                raise AppError(
                    503,
                    "resource_limit_exceeded",
                    "Operation exceeded its soft elapsed-time budget after native work completed.",
                    limit_seconds=services.settings.operation_budget_seconds,
                )
            result = envelope(request, mode, data, meta, kind)
            return Response(result.model_dump_json(), media_type="application/json")

        with services.resources.admit(heavy=heavy):
            return await run_in_threadpool(execute)

    @app.get("/health/live")
    async def live(request: Request):
        return {"status": "live", "request_id": request.state.request_id}

    @app.get("/health/ready")
    async def ready(request: Request):
        state = app.state.services
        result = (
            state.readiness()
            if state
            else {
                "status": "not_ready",
                "default_profile": settings.default_version,
                "capabilities": [
                    {
                        "id": "runtime",
                        "status": "invalid",
                        "reason": "artifact_invalid",
                        "required_for_default": True,
                    }
                ],
            }
        )
        return JSONResponse(
            {"request_id": request.state.request_id, **result},
            status_code=200 if result["status"] == "ready" else 503,
        )

    @app.get("/api/v1/catalog", response_model=Envelope[CatalogData])
    async def catalog(request: Request):
        if request.query_params:
            raise AppError(422, "invalid_request", "Catalog accepts no query parameters.")

        def build():
            s = svc()

            def scope(version):
                identity = version + "-ML03-h01"
                entry = s.catalog.entries.get(identity)
                if entry is None:
                    return dict(
                        fit_start_utc=None,
                        fit_end_utc=None,
                        selection_available_at_utc=None,
                        provenance_id=None,
                    )
                try:
                    s.catalog.verify(identity)
                except AppError:
                    return dict(
                        fit_start_utc=None,
                        fit_end_utc=None,
                        selection_available_at_utc=None,
                        provenance_id=None,
                    )
                return dict(
                    fit_start_utc=iso(entry.metadata["fit_start"])
                    if entry.metadata.get("fit_start")
                    else None,
                    fit_end_utc=iso(entry.metadata["fit_end"])
                    if entry.metadata.get("fit_end")
                    else None,
                    selection_available_at_utc=entry.metadata.get("selection_available_at_utc"),
                    provenance_id=identity,
                )

            def dimensions(evidence_id):
                try:
                    return s.evidence.dimensions(evidence_id)
                except (AppError, KeyError):
                    return None

            data = {
                "catalog_sha256": s.catalog.identity,
                "capabilities": s.readiness()["capabilities"],
                "model_versions": [
                    {
                        "id": version,
                        "earliest_origin_utc": iso(EARLIEST[version]),
                        **scope(version),
                        "models": {
                            **{
                                m: [1, 3, 6, 24]
                                for m in [*[f"B{i:02}" for i in range(7)], "ML01", "ML02", "ML03"]
                            },
                            "U01": [1],
                        },
                    }
                    for version in (ORIGINAL, FULL)
                ],
                "evidence": {
                    k: {
                        "model_version": v[0],
                        "target_start_utc": v[1],
                        "target_end_utc": v[2],
                        "diagnostic": k == "validation-2025",
                        "evaluation_dimensions": dimensions(k),
                        "origin_ranges": {
                            str(h): {
                                "start_utc": iso(hour(v[1]) - pd.Timedelta(hours=1)),
                                "end_utc": iso(hour(v[2]) - pd.Timedelta(hours=h)),
                            }
                            for h in (1, 3, 6, 24)
                        },
                    }
                    for k, v in EVIDENCE.items()
                },
                "defaults": {
                    "model": "ML03",
                    "comparator": "B05",
                    "model_version": settings.default_version,
                },
                "observation_bounds": {"start_utc": iso(START), "end_utc": iso(END)},
                "model_bundles": {
                    k: entry.sha256
                    for k, entry in s.catalog.entries.items()
                    if entry.role == "model" and not k.endswith("-identity")
                },
                "scientific_schemas": {
                    "features": "phase04-features-v1",
                    "model": "phase04-model-v1",
                    "predictions": "phase04-predictions-v1",
                },
                "limits": {
                    "hourly_hours": settings.hourly_hours,
                    "rows": settings.row_limit,
                    "cache_bundles": settings.cache_bundles,
                    "reads": settings.read_concurrency,
                    "inferences": 1,
                    "spill_bytes": settings.spill_bytes,
                },
                "qualifications": [
                    "Historical recorded fulfilled pickups, not latent demand or live TLC data.",
                    "U01 intervals are separate, marginal and uncalibrated.",
                ],
                "provenance_ids": list(s.catalog.entries),
            }
            return envelope(
                request,
                "metadata",
                data,
                {"row_count": len(data["capabilities"]), "provenance_ids": [], "warnings": []},
                CatalogData,
            )

        with svc().resources.admit():
            return await run_in_threadpool(build)

    @app.get("/api/v1/zones", response_model=Envelope[list[ZoneRow]])
    async def zones(request: Request):
        unknown = set(request.query_params) - {"borough", "search"}
        if unknown or any(len(request.query_params.getlist(k)) > 1 for k in request.query_params):
            raise AppError(422, "invalid_request", "Unknown or repeated query parameter.")
        borough, search = request.query_params.get("borough"), request.query_params.get("search")

        def query(s):
            if s.observations is None:
                raise unavailable("reference")
            frame = s.observations.geography
            if borough is not None:
                if borough not in set(frame.Borough):
                    raise AppError(422, "invalid_request", "Unknown borough.")
                frame = frame[frame.Borough == borough]
            if search is not None:
                if not 1 <= len(search) <= 100:
                    raise AppError(422, "invalid_request", "Search length must be 1–100.")
                frame = frame[
                    frame.Zone.str.contains(search, case=False, regex=False)
                    | frame.index.astype(str).str.contains(search, regex=False)
                ]
            geom = any(c["id"] == "geometry" and c["status"] == "ready" for c in s.capabilities)
            data = [
                {
                    "zone_id": int(i),
                    "zone_name": r.Zone,
                    "borough": r.Borough,
                    "service_zone": r.service_zone,
                    "geometry_available": geom,
                }
                for i, r in frame.iterrows()
            ]
            return data, {"row_count": len(data), "provenance_ids": ["reference"], "warnings": []}

        return await work(request, "metadata", query, list[ZoneRow])

    @app.get("/api/v1/zones/geometry")
    async def geometry(request: Request):
        if set(request.query_params) - {"geometry_version"}:
            raise AppError(422, "invalid_request", "Unknown query parameter.")
        if request.query_params.get("geometry_version", "taxi-zones-v1") != "taxi-zones-v1":
            raise AppError(404, "resource_not_found", "Unknown geometry version.")

        def query():
            s = svc()
            data = s.artifacts.geometry()
            etag = '"' + data["derived_sha256"] + '"'
            if request.headers.get("if-none-match") == etag:
                return Response(status_code=304, headers={"ETag": etag})
            return JSONResponse(data, media_type="application/geo+json", headers={"ETag": etag})

        with svc().resources.admit():
            return await run_in_threadpool(query)

    @app.get("/api/v1/observations", response_model=Envelope[list[ObservationRow | AggregateRow]])
    async def observations(request: Request, q: Annotated[ObservationQuery, Query()]):
        def query(s):
            if s.observations is None:
                raise unavailable("observations")
            data, ids = s.observations.query(q.start_utc, q.end_utc, q.zone_id, q.aggregation)
            return data, {"row_count": len(data), "provenance_ids": ids, "warnings": []}

        return await work(request, "observations", query, list[ObservationRow | AggregateRow])

    @app.get("/api/v1/replay", response_model=Envelope[ForecastData])
    async def replay(request: Request, q: Annotated[ReplayQuery, Query()]):
        mode = "validation_diagnostics" if q.evidence_id == "validation-2025" else "retained_replay"
        return await work(request, mode, lambda s: s.evidence.replay(q), ForecastData)

    @app.post("/api/v1/forecasts", response_model=Envelope[ForecastData])
    async def forecasts(request: Request, body: ForecastRequest):
        def compute(s):
            if s.forecasts is None:
                raise unavailable("inference")
            return s.forecasts.compute(body)

        return await work(request, "computed_inference", compute, ForecastData, heavy=True)

    @app.get("/api/v1/evaluations", response_model=Envelope[list[MetricRow]])
    async def evaluations(request: Request, q: Annotated[EvaluationQuery, Query()]):
        return await work(
            request, "evaluation", lambda s: s.evidence.evaluations(q), list[MetricRow]
        )

    @app.get("/api/v1/provenance/{id}", response_model=Envelope[dict])
    async def provenance(request: Request, id: str):
        if request.query_params or len(id) > 128:
            raise AppError(422, "invalid_request", "Invalid provenance request.")

        def query(s):
            data = s.catalog.provenance(id)
            return data, {"row_count": 1, "provenance_ids": [id], "warnings": []}

        return await work(request, "provenance", query, dict)

    from flowcast_app.decision_http import routes as decision_routes
    from flowcast_app.frontend import frontend_routes
    from flowcast_app.operations.http import routes as operations_routes

    operations_routes(app, settings, svc)
    decision_routes(app, settings, svc)
    frontend_routes(app, settings)
    return app
