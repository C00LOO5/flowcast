"""Serve only compiled UI entry routes and bounded generated assets, never data roots."""

import re

from fastapi import Request
from fastapi.responses import FileResponse

from flowcast.config import PROJECT_ROOT
from flowcast_app.config import safe_path
from flowcast_app.errors import AppError

FRONTEND_ROOT = PROJECT_ROOT / "apps/frontend/dist"
VIEWS = ("/", "/explore", "/forecast", "/evidence", "/operations", "/decisions")


def frontend_routes(app, settings):
    def compiled(relative):
        try:
            if any(
                path.is_symlink() or path.is_junction()
                for path in (FRONTEND_ROOT, *FRONTEND_ROOT.parents)
            ):
                raise ValueError("Linked frontend build is unsupported")
            path = safe_path(FRONTEND_ROOT, relative)
        except ValueError as exc:
            raise AppError(404, "resource_not_found", "Resource not found.") from exc
        if not path.is_file():
            raise AppError(404, "resource_not_found", "Compiled asset not found.")
        return path

    async def entry(request: Request):
        if not settings.serve_frontend:
            raise AppError(404, "resource_not_found", "Frontend serving is disabled.")
        try:
            path = compiled("index.html")
        except AppError as exc:
            raise AppError(
                503,
                "frontend_unavailable",
                "Build the local frontend before opening the application.",
            ) from exc
        return FileResponse(path, media_type="text/html", headers={"Cache-Control": "no-cache"})

    for route in VIEWS:
        app.add_api_route(route, entry, methods=["GET"], include_in_schema=False)

    @app.get("/assets/{filename}", include_in_schema=False)
    async def asset(filename: str):
        if not settings.serve_frontend or not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9_.-]*\.(js|mjs|css|svg|png|woff2)", filename
        ):
            raise AppError(404, "resource_not_found", "Resource not found.")
        path = compiled(f"assets/{filename}")
        suffix = path.suffix
        media = "text/javascript" if suffix in (".js", ".mjs") else None
        return FileResponse(
            path, media_type=media, headers={"Cache-Control": "public,max-age=31536000,immutable"}
        )
