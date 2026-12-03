import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from flowcast_app.contracts import ForecastRequest
from flowcast_app.data import Artifacts, Observations
from flowcast_app.evidence import EvidenceRepository
from flowcast_app.forecast import Forecasts
from flowcast_app.http import create_app
from flowcast_app.registry import CUTOFF, EARLIEST, FULL, ORIGINAL

from flowcast.forecasting.ml_common import predictions
from flowcast.forecasting.ml_inference import LoadedModel
from flowcast.forecasting.models import Fitted


@pytest.fixture
def service(historical):
    c, r = historical
    o = Observations(c, r)

    class Registry:
        def get(self, version, key):
            horizon = int(key[-2:]) if key.startswith("ML") else 1
            alpha = int(key[-2:]) / 100 if key.startswith("U01") else None

            def prediction(frame):
                raw = (
                    frame.lag_origin_0.fillna(4).to_numpy()
                    if alpha is None
                    else np.full(len(frame), alpha * 10 - 1)
                )
                return predictions(frame, raw)

            return LoadedModel(
                SimpleNamespace(
                    config=SimpleNamespace(horizon=horizon, alpha=alpha),
                    transform=SimpleNamespace(feature_set="F04", unknown_counts=lambda f: {}),
                    predict=prediction,
                ),
                {
                    "model_id": "U01" if alpha else key[:4],
                    "fitting": {
                        "dataset": {
                            "fit_start": "2025-01-01T05:00:00Z",
                            "fit_end": str(CUTOFF[version]),
                        }
                    },
                },
                "a" * 64,
                o.geography,
                "reference",
                str(EARLIEST[version] + pd.Timedelta(hours=1)),
            )

        def fitted(self, version):
            return Fitted(
                np.ones(263), np.full((168, 263), 2.0), CUTOFF[version] - pd.Timedelta(hours=1)
            )

    registry = Registry()
    for version in (FULL, ORIGINAL):
        for m in ("ML01", "ML02", "ML03"):
            for h in (1, 3, 6, 24):
                c.capabilities[f"{version}-{m}-h{h:02}"] = []
        for q in (10, 50, 90):
            c.capabilities[f"{version}-U01-q{q}"] = []
        c.capabilities["statistics:" + version] = []
    s = SimpleNamespace(
        catalog=c,
        resources=r,
        registry=registry,
        observations=o,
        settings=c.settings,
        capabilities=[{"id": "geometry", "status": "missing", "reason": "artifact_missing"}],
        forecasts=Forecasts(c, registry, o),
        artifacts=Artifacts(c, r),
        close=lambda: None,
        readiness=lambda: {"status": "ready", "default_profile": FULL, "capabilities": []},
    )
    s.evidence = EvidenceRepository(c, s.artifacts)
    return s


@pytest.fixture
def client(service):
    with TestClient(create_app(service.settings, services=service)) as client:
        yield client


def body(**updates):
    return {
        "origin_utc": "2026-01-02T03:00:00Z",
        "model_version": FULL,
        "model_ids": ["ML03", "B05"],
        "horizons": [1],
        "zones": {"zone_id": 1},
        **updates,
    }


def test_http_observations_metadata_and_safe_errors(client):
    assert client.get("/health/live").json()["status"] == "live"
    assert client.get("/health/ready").status_code == 200
    assert client.get("/api/v1/catalog").json()["data"]["defaults"]["model"] == "ML03"
    assert len(client.get("/api/v1/zones").json()["data"]) == 263
    assert client.get("/api/v1/zones?search=not-a-zone").json()["data"] == []
    assert client.get("/api/v1/zones?borough=unknown").status_code == 422
    assert client.get("/api/v1/zones?sql=select").status_code == 422
    assert client.get("/api/v1/zones/geometry").status_code == 503
    response = client.get("/api/v1/provenance/reference")
    assert response.status_code == 200 and "data/raw" not in response.text
    assert client.get("/api/v1/provenance/unknown").status_code == 404
    query = {"start_utc": "2025-11-02T05:00:00Z", "end_utc": "2025-11-02T06:00:00Z", "zone_id": 1}
    response = client.get("/api/v1/observations", params=query)
    assert response.status_code == 200, response.text
    row = response.json()["data"][0]
    assert row["pickup_count"] is None and not row["target_available"]
    assert "X-Request-ID" in response.headers
    assert client.get("/api/v1/observations", params={**query, "path": "secret"}).status_code == 422
    assert (
        client.get("/api/v1/observations", params={**query, "all_zones": "true"}).status_code == 422
    )


@pytest.mark.parametrize(
    "updates",
    [
        {"origin_utc": "2026-01-01"},
        {"origin_utc": "2026-01-01T03:30:00Z"},
        {"issued_at": "2027-01-01T00:00:00Z"},
        {"horizons": [2]},
        {"horizons": [True]},
        {"horizons": [1, 1]},
        {"model_ids": ["U01"]},
        {"model_ids": ["ML03"] * 4},
        {"zones": {"zone_id": True}},
        {"zones": {"zone_id": 264}},
        {"include_uncertainty": True, "horizons": [3]},
    ],
)
def test_request_validation_before_inference(client, updates):
    response = client.post("/api/v1/forecasts", json=body(**updates))
    assert response.status_code == 422, response.text
    assert "error" in response.json() and "Traceback" not in response.text


def test_inference_origin_zero_quantiles_and_consistency(client):
    invalid = client.post("/api/v1/forecasts", json=body(origin_utc="2025-12-31T23:00:00Z"))
    assert invalid.status_code == 409
    assert invalid.json()["error"]["code"] == "model_unavailable_at_origin"
    response = client.post(
        "/api/v1/forecasts", json=body(include_uncertainty=True, horizons=[1, 3, 6, 24])
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert len(data["points"]) == 8 and len(data["uncertainty"]) == 1
    assert all(p["prediction"] == 0 for p in data["points"] if p["model_id"] == "ML03")
    interval = data["uncertainty"][0]
    assert interval["model_id"] == "U01" and interval["quantiles"]["alphas"] == [0.1, 0.5, 0.9]
    assert all(p["target_available"] is None for p in data["points"])
    all_zones = client.post("/api/v1/forecasts", json=body(zones={"all": True})).json()["data"]
    assert data["points"][0]["prediction"] == all_zones["points"][0]["prediction"]
    assert len(all_zones["points"]) == 526
    json.dumps(response.json(), allow_nan=False)


def test_backpressure_and_health(client, service):
    with service.resources.admit(heavy=True):
        assert client.get("/health/live").status_code == 200
        response = client.post("/api/v1/forecasts", json=body())
        assert response.status_code == 429 and response.headers["retry-after"] == "1"
        assert client.get("/api/v1/zones").status_code == 429


def test_isolated_statistical_history_and_stale_observation(service, monkeypatch):
    from dataclasses import replace

    panel, _ = service.observations.history(pd.Timestamp("2026-01-02T03:00:00Z"))
    times = pd.date_range("2025-01-01T05:00:00Z", "2026-01-02T03:00:00Z", freq="h")
    values = np.full((len(times), 263), np.nan)
    values[0, 0] = 9
    values[0, 1] = 0
    history = replace(
        panel,
        times=times,
        local=times.tz_convert("America/New_York").tz_localize(None),
        values=values,
        available=np.isfinite(values),
        coverage=np.isfinite(values),
        ambiguous=np.zeros(values.shape, dtype=bool),
    )
    monkeypatch.setattr(service.observations, "history", lambda origin, full: (history, []))
    req = ForecastRequest(**body(model_ids=["B02", "B06"], horizons=[1, 24]))
    data, _ = service.forecasts.compute(req)
    assert all(p["prediction"] == 9 and p["history_age_hours"] > 672 for p in data["points"])
    again, _ = service.forecasts.compute(req)
    assert data == again


@pytest.mark.parametrize(
    "models", [["ML01", "ML02", "ML03"], ["B00", "B01", "B05"], ["B03", "B04"]]
)
def test_model_matrix_and_original_version(client, models):
    response = client.post(
        "/api/v1/forecasts",
        json=body(model_ids=models, model_version=ORIGINAL, horizons=[1, 3, 6, 24]),
    )
    assert response.status_code == 200, response.text
    rows = response.json()["data"]["points"]
    assert len(rows) == len(models) * 4 and {r["horizon_hours"] for r in rows} == {1, 3, 6, 24}
    if "B03" in models:
        same = [r for r in rows if r["model_id"] == "B03" and r["horizon_hours"] == 24][0]
        assert same["history_age_hours"] == 0


def test_native_failures_are_json_safe_without_fallback(client, service, monkeypatch):
    get = service.registry.get

    def failed(version, key):
        model = get(version, key)
        if key.startswith("ML") or key == "U01-q10":
            model.estimator.predict = lambda frame: predictions(frame, np.full(len(frame), np.inf))
        return model

    monkeypatch.setattr(service.registry, "get", failed)
    response = client.post(
        "/api/v1/forecasts", json=body(model_ids=["ML03"], include_uncertainty=True)
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["points"][0]["prediction"] is None
    assert (
        not data["points"][0]["fallback_used"]
        and data["points"][0]["prediction_status"] == "failed"
    )
    assert not data["uncertainty"][0]["interval_available"]
    assert data["uncertainty"][0]["quantiles"]["final"] == [None, None, None]
    json.dumps(response.json(), allow_nan=False)


def test_geometry_etag_and_parameter_rules(client, service, monkeypatch):
    monkeypatch.setattr(
        service.artifacts,
        "geometry",
        lambda: {"type": "FeatureCollection", "features": [], "derived_sha256": "a" * 64},
    )
    response = client.get("/api/v1/zones/geometry")
    assert (
        response.status_code == 200 and response.headers["content-type"] == "application/geo+json"
    )
    assert (
        client.get(
            "/api/v1/zones/geometry", headers={"If-None-Match": response.headers["etag"]}
        ).status_code
        == 304
    )
    assert client.get("/api/v1/zones/geometry?geometry_version=unknown").status_code == 404
    assert client.get("/api/v1/zones?search=x&search=y").status_code == 422
    assert client.get("/health/live?query=x").status_code == 422
    assert client.get("/api/v1/provenance/reference?path=secret").status_code == 422


def test_actuals_never_enter_prediction_and_future_prefix(service, monkeypatch):
    from dataclasses import replace

    req = ForecastRequest(**body(model_ids=["ML03"]))
    before, _ = service.forecasts.compute(req)
    original = service.observations.history

    def future(origin, full=False):
        panel, ids = original(origin, full)
        times = panel.times.append(
            pd.date_range(origin + pd.Timedelta(hours=1), periods=2, freq="h")
        )
        values = np.concatenate([panel.values, np.full((2, 263), 999999.0)])
        available = np.concatenate([panel.available, np.ones((2, 263), dtype=bool)])
        return replace(
            panel,
            times=times,
            local=times.tz_convert("America/New_York").tz_localize(None),
            values=values,
            available=available,
            coverage=available,
            ambiguous=np.concatenate([panel.ambiguous, np.zeros((2, 263), dtype=bool)]),
        ), ids

    monkeypatch.setattr(service.observations, "history", future)
    after, _ = service.forecasts.compute(req)
    assert before == after


def test_missing_runtime_health(tmp_path):
    from flowcast_app.config import Settings

    with TestClient(
        create_app(Settings(workspace=tmp_path, catalog_path=tmp_path / "absent.json"))
    ) as c:
        assert c.get("/health/live").status_code == 200
        assert c.get("/health/ready").status_code == 503
        response = c.get("/api/v1/catalog")
        assert response.status_code == 503 and str(tmp_path) not in response.text


def test_internal_failure_response_has_no_path(service, monkeypatch):
    def fail(request):
        raise RuntimeError("synthetic/private/path")

    monkeypatch.setattr(service.forecasts, "compute", fail)
    with TestClient(
        create_app(service.settings, services=service), raise_server_exceptions=False
    ) as c:
        response = c.post("/api/v1/forecasts", json=body())
        assert response.status_code == 500 and "private" not in response.text


def test_soft_budget_reports_after_work_and_releases_gate(client, service):
    service.settings = service.settings.model_copy(update={"operation_budget_seconds": 1e-9})
    response = client.post("/api/v1/forecasts", json=body())
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "resource_limit_exceeded"
    assert not service.resources.inference
