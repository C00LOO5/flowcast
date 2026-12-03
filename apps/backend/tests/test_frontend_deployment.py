from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from flowcast_app.config import Settings
from flowcast_app.data import Observations
from flowcast_app.http import create_app


@pytest.fixture
def compiled(tmp_path, monkeypatch):
    root = tmp_path / "frontend"
    root.mkdir()
    (root / "assets").mkdir()
    (root / "index.html").write_text("<!doctype html><title>Synthetic frontend</title>")
    (root / "assets/app-fixture.js").write_text("console.log('synthetic')")
    (root / "assets/worker-fixture.mjs").write_text("self.onmessage = () => {}")
    (root / "assets/private.parquet").write_bytes(b"not a static product asset")
    monkeypatch.setattr("flowcast_app.frontend.FRONTEND_ROOT", root)
    return root


@pytest.fixture
def client(historical, compiled):
    catalog, resources = historical
    services = SimpleNamespace(
        observations=Observations(catalog, resources),
        resources=resources,
        settings=catalog.settings,
        capabilities=[],
        close=lambda: None,
    )
    with TestClient(create_app(catalog.settings, services=services)) as client:
        yield client


def test_compiled_entry_assets_and_api_separation(client, compiled):
    for route in ("/", "/explore", "/forecast", "/evidence"):
        response = client.get(route)
        assert response.status_code == 200 and "Synthetic frontend" in response.text
        assert response.headers["cache-control"] == "no-cache"
    for route in ("/assets/app-fixture.js", "/assets/worker-fixture.mjs"):
        response = client.get(route)
        assert response.status_code == 200
        assert "javascript" in response.headers["content-type"]
        assert "immutable" in response.headers["cache-control"]
    for route in (
        "/arbitrary",
        "/assets/private.parquet",
        "/assets/missing.js",
        "/api/v1/not-found",
        "/data/raw/taxi_zone_lookup.csv",
        "/assets/%2e%2e/index.html",
    ):
        response = client.get(route)
        assert (
            response.status_code == 404 and response.json()["error"]["code"] == "resource_not_found"
        )
        assert "Synthetic frontend" not in response.text
    assert client.get("/health/live").status_code == 200
    assert client.get("/api/v1/zones").status_code == 200
    response = client.post("/explore")
    assert response.status_code == 405 and response.json()["error"]["code"] == "method_not_allowed"
    assert "GET" in response.headers["allow"]


def test_missing_compiled_build_is_explicit(client, compiled):
    # Keep fixture bytes; point to a reserved but nonexistent build instead of deleting it.
    import flowcast_app.frontend as frontend

    frontend.FRONTEND_ROOT = compiled / "not-built"
    response = client.get("/")
    assert (
        response.status_code == 503 and response.json()["error"]["code"] == "frontend_unavailable"
    )
    assert client.get("/health/live").status_code == 200


def test_api_only_mode_never_exposes_frontend(compiled, tmp_path):
    with TestClient(create_app(Settings(workspace=tmp_path, serve_frontend=False))) as client:
        assert client.get("/").status_code == 404
        assert client.get("/assets/app-fixture.js").status_code == 404
        assert client.get("/health/live").status_code == 200


def test_linked_static_asset_is_rejected(client, compiled):
    outside = compiled.parent / "outside.js"
    outside.write_text("private")
    link = compiled / "assets/linked.js"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("This checkout cannot create a symlink")
    response = client.get("/assets/linked.js")
    assert response.status_code == 404 and "private" not in response.text


def test_linked_build_root_is_rejected(client, compiled, monkeypatch):
    link = compiled.parent / "linked-build"
    try:
        link.symlink_to(compiled, target_is_directory=True)
    except OSError:
        pytest.skip("This checkout cannot create a symlink")
    monkeypatch.setattr("flowcast_app.frontend.FRONTEND_ROOT", link)
    assert client.get("/").status_code == 503
    assert client.get("/assets/app-fixture.js").status_code == 404
