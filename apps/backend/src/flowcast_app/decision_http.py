"""Loopback single-epoch compute and completed-publication reads; no research launcher."""

import secrets
from typing import Annotated
from urllib.parse import urlsplit

from fastapi import Query, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from flowcast_app.decision_contracts import (
    DecisionCapabilities,
    DecisionData,
    DecisionEnvelope,
    DecisionProvenance,
    DecisionRequest,
    DecisionResults,
    DecisionResultsQuery,
    ExperimentDescriptor,
)
from flowcast_app.errors import AppError
from flowcast_app.forecast import now

PREFIX = "/api/v1/decisions"


def routes(app, settings, svc):
    token = secrets.token_urlsafe(32)

    @app.middleware("http")
    async def guard(request, call_next):
        if not (request.url.path == PREFIX or request.url.path.startswith(PREFIX + "/")):
            return await call_next(request)
        error = None
        if (
            request.headers.get("host")
            not in {urlsplit(o).netloc for o in settings.operations_origins}
            or (
                "origin" in request.headers
                and request.headers["origin"] not in settings.operations_origins
            )
            or "forwarded" in request.headers
            or "x-forwarded-host" in request.headers
        ):
            error = AppError(403, "control_forbidden", "Untrusted local Host/Origin.")
        if request.method not in ("GET", "HEAD"):
            if (
                not secrets.compare_digest(request.headers.get("x-flowcast-control", ""), token)
                or request.headers.get("content-type", "").split(";")[0] != "application/json"
            ):
                error = AppError(
                    403, "control_forbidden", "Same-origin JSON control token required."
                )
            body = bytearray()
            async for chunk in request.stream():
                if len(body) + len(chunk) > 16384:
                    error = AppError(413, "request_too_large", "Maximum decision body is16KiB.")
                    break
                body.extend(chunk)
            request._body = bytes(body)
        if error:
            request_id = secrets.token_hex(16)
            return JSONResponse(
                {
                    "schema_version": "phase07-decision-api-v1",
                    "request_id": request_id,
                    "error": {"code": error.code, "message": error.message, "details": {}},
                },
                status_code=error.status,
                headers={"Cache-Control": "no-store", "X-Request-ID": request_id},
            )
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    def envelope(request, data, count=1):
        request.state.row_count = count
        return dict(
            request_id=request.state.request_id,
            generated_at_utc=now(),
            data=data,
            schema_version="phase07-decision-api-v1",
            simulation=True,
            mode="synthetic_capacity_allocation",
            meta={"row_count": count},
        )

    def no_query(request):
        if request.query_params:
            raise AppError(422, "invalid_request", "No query parameters supported.")

    async def read(operation):
        def execute():
            with svc().resources.admit():
                return operation(svc().decisions)

        return await run_in_threadpool(execute)

    @app.get(PREFIX + "/capabilities", response_model=DecisionEnvelope[DecisionCapabilities])
    async def capabilities(request: Request):
        no_query(request)
        return envelope(request, await read(lambda d: d.capabilities(token)))

    @app.post(PREFIX + "/compute", response_model=DecisionEnvelope[DecisionData])
    async def compute(request: Request, body: DecisionRequest):
        no_query(request)
        # Admission lives INSIDE native work, not around an await: client cancellation
        # cannot release ownership while the worker is still running.
        try:
            data = await run_in_threadpool(svc().decisions.compute, body)
        except RuntimeError as exc:
            raise AppError(
                503, "resource_limit_exceeded", "Decision resource admission failed."
            ) from exc
        return envelope(
            request, data, sum(len(d["logical_policy_ids"]) * 263 for d in data["decisions"])
        )

    @app.get(PREFIX + "/experiments", response_model=DecisionEnvelope[list[ExperimentDescriptor]])
    async def experiments(request: Request, limit: int = Query(default=64, ge=1, le=64)):
        if set(request.query_params) - {"limit"}:
            raise AppError(422, "invalid_request", "Unknown query parameter.")
        data = (await read(lambda d: d.experiments()))[:limit]
        return envelope(request, data, len(data))

    @app.get(
        PREFIX + "/experiments/{identifier}/results",
        response_model=DecisionEnvelope[DecisionResults],
    )
    async def results(
        request: Request, identifier: str, query: Annotated[DecisionResultsQuery, Query()]
    ):
        data = await read(lambda d: d.results(identifier, query))
        return envelope(request, data, len(data["rows"]))

    @app.get(
        PREFIX + "/provenance/{identifier}",
        response_model=DecisionEnvelope[DecisionProvenance | ExperimentDescriptor],
    )
    async def provenance(request: Request, identifier: str):
        no_query(request)

        def find(d):
            cached = d.provenance.get(identifier)
            if cached is not None:
                return cached
            for experiment in d.experiments():
                if experiment["id"] == identifier:
                    return experiment
            raise AppError(404, "provenance_not_found", "Unknown provenance or host restarted.")

        return envelope(request, await read(find))
