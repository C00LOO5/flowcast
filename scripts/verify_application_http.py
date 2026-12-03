"""Bounded real-artifact HTTP smoke; no fits or scientific publications."""

import json
from pathlib import Path

from fastapi.testclient import TestClient
from flowcast_app.http import create_app


def verify():
    output = {}
    with TestClient(create_app()) as client:
        cases = [
            ("live", "/health/live", {}),
            ("ready", "/health/ready", {}),
            ("catalog", "/api/v1/catalog", {}),
            ("zones", "/api/v1/zones", {"search": "Newark"}),
            (
                "missing-observation",
                "/api/v1/observations",
                {
                    "start_utc": "2025-11-02T05:00:00Z",
                    "end_utc": "2025-11-02T06:00:00Z",
                    "zone_id": 1,
                },
            ),
            (
                "replay-A",
                "/api/v1/replay",
                {
                    "evidence_id": "A-2025",
                    "origin_start_utc": "2025-11-01T03:00:00Z",
                    "origin_end_utc": "2025-11-01T04:00:00Z",
                    "model_ids": "ML03,B05",
                    "horizons": "1,24",
                    "zone_id": 1,
                    "include_uncertainty": "true",
                },
            ),
            (
                "validation",
                "/api/v1/replay",
                {
                    "evidence_id": "validation-2025",
                    "origin_start_utc": "2025-09-01T03:00:00Z",
                    "origin_end_utc": "2025-09-01T04:00:00Z",
                    "model_ids": "ML03,B05",
                    "horizons": "1",
                    "zone_id": 1,
                    "include_uncertainty": "true",
                },
            ),
            (
                "supplement",
                "/api/v1/evaluations",
                {
                    "evidence_id": "validation-2025",
                    "horizon_hours": 1,
                    "model_id": "U01",
                    "scoring_mode": "uncertainty",
                    "aggregation": "macro",
                    "metric": "raw_pinball_q10",
                },
            ),
            ("provenance", "/api/v1/provenance/reference", {}),
        ]
        for label, url, params in cases:
            response = client.get(url, params=params)
            output[label] = {"status": response.status_code, "response": response.json()}
            assert response.status_code == 200, (label, response.text)
        geometry = client.get("/api/v1/zones/geometry")
        assert geometry.status_code == 200, geometry.text[:1000]
        assert len(geometry.json()["features"]) == 263
        assert (
            client.get(
                "/api/v1/zones/geometry", headers={"If-None-Match": geometry.headers["etag"]}
            ).status_code
            == 304
        )
        output["geometry"] = {"status": 200, "features": 263, "etag": geometry.headers["etag"]}
        body = {
            "origin_utc": "2026-01-02T03:00:00Z",
            "model_version": "full-2025",
            "model_ids": ["ML03", "B05"],
            "horizons": [1],
            "zones": {"zone_id": 1},
            "include_uncertainty": True,
        }
        response = client.post("/api/v1/forecasts", json=body)
        assert response.status_code == 200, response.text
        output["computed"] = {"status": 200, "response": response.json()}
        output["invalid-origin"] = client.post(
            "/api/v1/forecasts", json={**body, "origin_utc": "2025-12-31T23:00:00Z"}
        ).json()
        assert output["invalid-origin"]["error"]["code"] == "model_unavailable_at_origin"
    destination = Path("data/processed/phase05-backend-verification-v1/http-smoke.json")
    destination.write_text(json.dumps(output, indent=2, allow_nan=False), encoding="utf-8")
    print({k: v.get("status", 409) for k, v in output.items()})


if __name__ == "__main__":
    verify()
