import hashlib
import json

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from flowcast_app.catalog import Entry
from flowcast_app.data import Artifacts
from flowcast_app.evidence import EvidenceRepository
from flowcast_app.http import create_app
from flowcast_app.registry import FULL, ORIGINAL
from test_http import service as service_fixture


@pytest.fixture
def evidence(historical):
    s = service_fixture.__wrapped__(historical)

    def add(key, path, data):
        target = s.settings.workspace / "data/processed" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, pd.DataFrame):
            data.to_parquet(target, index=False)
        else:
            target.write_text(json.dumps(data))
        s.catalog.entries[key] = Entry(
            root="processed",
            path=path,
            sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
            role="synthetic_evidence",
        )

    row = {
        "zone_id": 1,
        "origin_utc": pd.Timestamp("2026-01-02T03:00:00Z"),
        "horizon_hours": 1,
        "target_timestamp_utc": pd.Timestamp("2026-01-02T04:00:00Z"),
        "raw_prediction": 9.0,
        "native_prediction": 9.0,
        "prediction": 9.0,
        "clipped": False,
        "native_prediction_available": True,
        "prediction_available": True,
        "fallback_used": False,
        "fallback_id": None,
        "prediction_status": "native",
        "failure_code": None,
        "constraint_version": "phase04-nonnegative-v1",
        "actual": 9999,
    }
    root = "phase04-stage-c-v1/generalization-v1"
    add("prediction", root + "/predictions-h01-ML03.parquet", pd.DataFrame([row]))
    add(FULL + "-ML03-h01", "model.json", {})
    ref = {**row, "B03": 2.0, "B03_native": float("nan"), "B03_fallback_code": 1}
    add("reference-B", root + "/reference-h01.parquet", pd.DataFrame([ref]))
    interval = {
        "zone_id": 1,
        "origin_utc": row["origin_utc"],
        "actual": 9999,
        "target_timestamp_utc": row["target_timestamp_utc"],
        "interval_available": True,
        "raw_crossing": True,
        "raw_crossing_magnitude": 2.0,
    }
    for q, raw, constrained, final in [(10, -2, 0, 0), (50, 5, 5, 3), (90, 3, 3, 5)]:
        interval.update({f"raw_q{q}": raw, f"constrained_q{q}": constrained, f"final_q{q}": final})
        add(f"{FULL}-U01-q{q}", f"q{q}.json", {})
    add("interval", root + "/quantile-intervals.parquet", pd.DataFrame([interval]))
    metric = {
        "aggregation": "macro",
        "group": "defined_zones",
        "sample_count": 4,
        "zone_count": 2,
        "coverage": 0.8,
        "raw_pinball_q10": None,
        "mean_pinball": 1.0,
    }
    add(
        "uncertainty-metrics",
        "phase04-stage-b-v1/uncertainty-validation-v1/metrics.parquet",
        pd.DataFrame([metric]),
    )
    add(
        "supplement",
        "phase04-validation-uncertainty-supplement-v1/summary.json",
        {"metrics": {"raw_pinball_q10": {"value": 0.25}}},
    )
    add(
        "metrics",
        root + "/metrics.parquet",
        pd.DataFrame(
            [
                {
                    "model_id": "ML03",
                    "horizon": 1,
                    "scoring_mode": "final_common",
                    "aggregation": "pooled",
                    "metric": "mase",
                    "value": None,
                    "undefined_reason": "zero_scale",
                    "sample_count": 0,
                    "zone_count": 0,
                    "zone_id": None,
                    "numerator": None,
                    "denominator": None,
                }
            ]
        ),
    )
    for capability in (
        "replay:B-2026",
        "evaluations:B-2026",
        "evaluations:validation-2025",
        "validation-supplement",
    ):
        s.catalog.capabilities[capability] = []
    s.artifacts = Artifacts(s.catalog, s.resources)
    s.evidence = EvidenceRepository(s.catalog, s.artifacts)
    return s


def test_retained_replay_and_independent_interval(evidence):
    with TestClient(create_app(evidence.settings, services=evidence)) as c:
        query = {
            "evidence_id": "B-2026",
            "origin_start_utc": "2026-01-02T03:00:00Z",
            "origin_end_utc": "2026-01-02T04:00:00Z",
            "model_ids": "ML03,B03",
            "horizons": "1",
            "zone_id": 1,
            "include_uncertainty": "true",
        }
        response = c.get("/api/v1/replay", params=query)
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["mode"] == "retained_replay"
        points = result["data"]["points"]
        assert points[0]["model_id"] == "B03" and points[0]["fallback_id"] == "B05"
        assert points[1]["prediction"] == 9
        assert result["data"]["uncertainty"][0]["upper"] == 5
        assert all(p["target_available"] is None for p in points) and "9999" not in response.text
        bad = c.get("/api/v1/replay", params={**query, "horizons": "2"})
        assert bad.status_code == 422


def test_supplement_and_distinct_mase_scale(evidence):
    with TestClient(create_app(evidence.settings, services=evidence)) as c:
        query = {
            "evidence_id": "validation-2025",
            "model_id": "U01",
            "horizon_hours": 1,
            "scoring_mode": "uncertainty",
            "aggregation": "macro",
            "metric": "raw_pinball_q10",
        }
        response = c.get("/api/v1/evaluations", params=query)
        assert response.status_code == 200, response.text
        row = response.json()["data"][0]
        assert row["value"] == 0.25 and row["supplement_provenance_id"] == "validation-supplement"
        assert row["model_version"] == ORIGINAL
        response = c.get(
            "/api/v1/evaluations",
            params={
                **query,
                "evidence_id": "B-2026",
                "model_id": "ML03",
                "scoring_mode": "final_common",
                "aggregation": "pooled",
                "metric": "mase",
            },
        )
        assert response.status_code == 200, response.text
        row = response.json()["data"][0]
        assert row["value"] is None and row["undefined_reason"] == "zero_scale"
        assert row["training_scale_id"] == "B-full-2025"
        assert c.get("/api/v1/evaluations", params={**query, "horizon_hours": 3}).status_code == 422
