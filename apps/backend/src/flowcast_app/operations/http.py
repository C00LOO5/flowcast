"""Loopback-only additive Operations routes, without arbitrary paths or SQL."""

import secrets
import threading
from typing import Annotated
from urllib.parse import urlsplit

from fastapi import Query, Request
from starlette.concurrency import run_in_threadpool

from flowcast_app.errors import AppError
from flowcast_app.forecast import clean, now
from flowcast_app.operations.contracts import (
    AlertAction,
    AlertQuery,
    ControlContext,
    LedgerRow,
    MetricQuery,
    OpsEnvelope,
    OpsMeta,
    PredictionQuery,
    RunCommand,
    RunCreate,
    RunDescriptor,
    RunList,
    Suppression,
)
from flowcast_app.operations.controller import Controller

PREFIX = "/api/v1/operations"


def routes(app, settings, svc):
    token = secrets.token_urlsafe(32)
    creation_lock = threading.Lock()
    app.state.operations = None

    def controller():
        with creation_lock:
            if app.state.operations is None:
                app.state.operations = Controller(svc())
            return app.state.operations

    @app.middleware("http")
    async def guard(request, call_next):
        if not request.url.path.startswith(PREFIX):
            return await call_next(request)
        origins = settings.operations_origins
        hosts = {urlsplit(o).netloc for o in origins}
        error = None
        if (
            request.headers.get("host") not in hosts
            or ("origin" in request.headers and request.headers["origin"] not in origins)
            or "x-forwarded-host" in request.headers
            or "forwarded" in request.headers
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
                    error = AppError(413, "request_too_large", "Maximum control body is16KiB.")
                    break
                body.extend(chunk)
            request._body = bytes(body)
        if error:
            from fastapi.responses import JSONResponse

            request_id = secrets.token_hex(16)
            return JSONResponse(
                {
                    "schema_version": "phase06-operations-api-v1",
                    "request_id": request_id,
                    "error": {"code": error.code, "message": error.message, "details": {}},
                },
                status_code=error.status,
                headers={"Cache-Control": "no-store", "X-Request-ID": request_id},
            )
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    async def envelope(request, data, meta=None, run=None):
        metadata = {"row_count": len(data) if isinstance(data, list) else 1}
        if run:
            descriptor = await run_in_threadpool(controller().descriptor, run)
            metadata.update(
                run_id=run,
                state_revision=descriptor["state_revision"],
                simulation_spec_id=descriptor["configuration"]
                and __import__("flowcast_app.operations.events", fromlist=["digest"]).digest(
                    "phase06-simulation-v1", descriptor["configuration"]
                ),
                simulated_now_utc=descriptor["simulated_now_utc"],
                provenance_ids=list(descriptor["provenance"]),
            )
        metadata.update(meta or {})
        return {
            "schema_version": "phase06-operations-api-v1",
            "simulation": True,
            "request_id": request.state.request_id,
            "generated_at_utc": now(),
            "mode": "operational_simulation",
            "data": clean(data),
            "meta": OpsMeta(**metadata),
        }

    async def work(operation):
        try:
            return await run_in_threadpool(operation)
        except ValueError as exc:
            raise AppError(422, "invalid_operation", str(exc)[:300]) from None
        except RuntimeError:
            raise AppError(
                503,
                "resource_preflight_failed",
                "Resource admission failed; inspect retained operational evidence.",
            ) from None

    @app.get(PREFIX + "/control-context", response_model=OpsEnvelope[ControlContext])
    async def context(request: Request):
        if request.query_params:
            raise AppError(422, "invalid_request", "No query parameters supported.")
        return await envelope(
            request,
            {
                "control_token": token,
                "capabilities": [
                    "create",
                    "start",
                    "pause",
                    "resume",
                    "step",
                    "stop",
                    "acknowledge",
                    "suppress",
                ],
            },
        )

    @app.get(PREFIX + "/runs", response_model=OpsEnvelope[list[RunDescriptor]])
    async def listing(request: Request, q: Annotated[RunList, Query()]):
        return await envelope(request, await work(lambda: controller().listing(q)))

    @app.post(PREFIX + "/runs", response_model=OpsEnvelope[RunDescriptor], status_code=201)
    async def create(request: Request, body: RunCreate):
        if request.query_params:
            raise AppError(422, "invalid_request", "No query parameters supported.")
        data = await work(lambda: controller().create(body))
        return await envelope(request, data, run=data["run_id"])

    @app.get(PREFIX + "/runs/{run}", response_model=OpsEnvelope[RunDescriptor])
    async def status(request: Request, run: str, detail: str = "summary"):
        if set(request.query_params) - {"detail"} or detail != "summary":
            raise AppError(422, "invalid_request", "Only summary detail supported.")
        return await envelope(request, await work(lambda: controller().descriptor(run)), run=run)

    @app.post(PREFIX + "/runs/{run}/commands", response_model=OpsEnvelope[dict], status_code=202)
    async def command(request: Request, run: str, body: RunCommand):
        if request.query_params:
            raise AppError(422, "invalid_request", "No query parameters supported.")
        data = await work(lambda: controller().command(run, body))
        # State info includes durable JSON strings; no filesystem paths.
        data = {k: v for k, v in data.items() if k not in ("config", "anchors")}
        return await envelope(request, data, run=run)

    @app.get(PREFIX + "/runs/{run}/predictions", response_model=OpsEnvelope[list[LedgerRow]])
    async def predictions(request: Request, run: str, q: Annotated[PredictionQuery, Query()]):
        data, meta = await work(lambda: controller().page(run, q, "predictions"))
        return await envelope(request, data, meta, run)

    @app.get(PREFIX + "/runs/{run}/metrics", response_model=OpsEnvelope[list[LedgerRow]])
    async def metrics(request: Request, run: str, q: Annotated[MetricQuery, Query()]):
        data, meta = await work(lambda: controller().page(run, q, "metrics"))
        return await envelope(request, data, meta, run)

    @app.get(PREFIX + "/runs/{run}/alerts", response_model=OpsEnvelope[list[LedgerRow]])
    async def history(request: Request, run: str, q: Annotated[AlertQuery, Query()]):
        data, meta = await work(lambda: controller().page(run, q, "alerts"))
        return await envelope(request, data, meta, run)

    @app.post(
        PREFIX + "/runs/{run}/alerts/{episode}/acknowledgements", response_model=OpsEnvelope[dict]
    )
    async def acknowledge(request: Request, run: str, episode: int, body: AlertAction):
        if request.query_params:
            raise AppError(422, "invalid_request", "No query parameters supported.")
        return await envelope(
            request,
            await work(lambda: controller().human(run, episode, body, "acknowledge")),
            run=run,
        )

    @app.post(
        PREFIX + "/runs/{run}/alerts/{episode}/suppressions", response_model=OpsEnvelope[dict]
    )
    async def suppress(request: Request, run: str, episode: int, body: Suppression):
        if request.query_params:
            raise AppError(422, "invalid_request", "No query parameters supported.")
        return await envelope(
            request, await work(lambda: controller().human(run, episode, body, "suppress")), run=run
        )
