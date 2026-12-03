"""Owner-approved M1/L1–L4 regressions; synthetic publications only."""

import hashlib
import json

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from flowcast_app.catalog import Entry
from flowcast_app.data import Artifacts
from flowcast_app.evidence import EvidenceRepository
from flowcast_app.http import create_app
from test_evidence import evidence as evidence
from test_http import service as service


def publication(s, key, relative, content):
    p = s.settings.workspace / "data/processed" / relative
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, pd.DataFrame):
        content.to_parquet(p, index=False)
    else:
        p.write_text(json.dumps(content))
    s.catalog.entries[key] = Entry(
        root="processed",
        path=relative,
        sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
        role="synthetic_evidence",
    )
    s.artifacts = Artifacts(s.catalog, s.resources)
    s.evidence = EvidenceRepository(s.catalog, s.artifacts)


@pytest.mark.parametrize(
    "eid,folder,finite,crossed,targets,target_crossed",
    [
        ("A-2025", "historical-comparison-v1", 385295, 11678, 384769, 11593),
        ("B-2026", "generalization-v1", 567817, 18018, 567817, 18018),
    ],
)
def test_distinct_crossing_populations(
    evidence, eid, folder, finite, crossed, targets, target_crossed
):
    root = "phase04-stage-c-v1/" + folder
    evidence.catalog.capabilities["evaluations:" + eid] = []
    publication(
        evidence,
        "population",
        root + "/uncertainty-populations.json",
        dict(
            finite_triples=finite,
            raw_crossed_finite_triples=crossed,
            raw_crossing_rate_all_finite=crossed / finite,
        ),
    )
    publication(
        evidence,
        "crossing-metrics",
        root + "/uncertainty-metrics.parquet",
        pd.DataFrame(
            [
                dict(
                    aggregation="pooled",
                    group="all",
                    sample_count=targets,
                    raw_crossing_count=target_crossed,
                    raw_crossing_rate=target_crossed / targets,
                ),
                dict(
                    aggregation="macro",
                    group="defined_zones",
                    sample_count=targets,
                    raw_crossing_count=None,
                    raw_crossing_rate=None,
                ),
            ]
        ),
    )
    with TestClient(create_app(evidence.settings, services=evidence)) as c:
        q = dict(
            evidence_id=eid,
            model_id="U01",
            horizon_hours=1,
            scoring_mode="uncertainty",
            aggregation="pooled",
        )
        r = c.get("/api/v1/evaluations", params=q)
        assert r.status_code == 200, r.text
        rows = {r["metric"]: r for r in r.json()["data"]}
        all_finite = rows["raw_crossing_rate_all_finite"]
        available = rows["raw_crossing_rate"]
        assert (all_finite["numerator"], all_finite["denominator"], all_finite["value"]) == (
            crossed,
            finite,
            crossed / finite,
        )
        assert (available["numerator"], available["denominator"], available["value"]) == (
            target_crossed,
            targets,
            target_crossed / targets,
        )
        assert all_finite["support_id"] != available["support_id"]
        assert (
            all_finite["provenance_id"] == "population"
            and available["provenance_id"] == "crossing-metrics"
        )
        assert (
            rows["finite_triples"]["value"] == finite
            and rows["raw_crossing_count_all_finite"]["value"] == crossed
        )
        assert all_finite["population_name"] == "All finite predictions"
        assert available["population_name"] == "Available-target predictions"
        assert c.get(
            "/api/v1/evaluations", params={**q, "metric": "raw_crossing_rate_all_finite"}
        ).json()["data"] == [all_finite]
        unsupported = c.get(
            "/api/v1/evaluations",
            params={**q, "aggregation": "macro", "metric": "raw_crossing_rate_all_finite"},
        )
        assert unsupported.status_code == 404
        macro = c.get(
            "/api/v1/evaluations",
            params={**q, "aggregation": "macro", "metric": "raw_crossing_rate"},
        ).json()["data"][0]
        assert (
            macro["value"] is None and macro["numerator"] is None and macro["denominator"] is None
        )
        assert (
            c.get(
                "/api/v1/evaluations",
                params={
                    **q,
                    "evidence_id": "validation-2025",
                    "metric": "raw_crossing_rate_all_finite",
                },
            ).status_code
            == 404
        )


def test_own_support_and_retained_catalog_dimensions(evidence):
    root = "phase04-stage-c-v1/generalization-v1"
    publication(
        evidence,
        "own",
        root + "/metrics.parquet",
        pd.DataFrame(
            [
                dict(
                    model_id=m,
                    horizon=24,
                    scoring_mode="native_own",
                    aggregation="pooled",
                    metric="mae",
                    value=1.0,
                    sample_count=n,
                    zone_count=263,
                    zone_id=None,
                )
                for m, n in [("B03", 378194), ("ML03", 378720)]
            ]
        ),
    )
    publication(
        evidence,
        "quantile",
        root + "/uncertainty-metrics.parquet",
        pd.DataFrame([dict(aggregation="pooled", group="all", sample_count=2, coverage=0.8)]),
    )
    with TestClient(create_app(evidence.settings, services=evidence)) as c:
        rows = [
            c.get(
                "/api/v1/evaluations",
                params=dict(
                    evidence_id="B-2026",
                    model_id=m,
                    horizon_hours=24,
                    scoring_mode="native_own",
                    aggregation="pooled",
                ),
            ).json()["data"][0]
            for m in ["B03", "ML03"]
        ]
        assert [r["sample_count"] for r in rows] == [378194, 378720]
        assert rows[0]["support_id"] != rows[1]["support_id"]
        assert rows[0]["support_id"].endswith(":B03")
        assert c.get("/api/v1/catalog?unexpected=true").status_code == 422
        result = c.get("/api/v1/catalog")
        assert result.status_code == 200, result.text
        dimensions = result.json()["data"]["evidence"]["B-2026"]["evaluation_dimensions"]
        assert dimensions["point_horizons"] == [24] and dimensions["scoring_modes"] == [
            "native_own"
        ]
        assert dimensions["point_models"] == ["B03", "ML03"]


@pytest.mark.parametrize(
    "limit,models,uncertainty,expected",
    [
        (1, ["B00", "B05"], False, 422),
        (2, ["B00", "B05"], False, 200),
        (1, ["B00"], True, 422),
        (2, ["B00"], True, 200),
    ],
)
def test_configured_forecast_population_before_history(
    service, monkeypatch, limit, models, uncertainty, expected
):
    service.catalog.settings = service.settings.model_copy(update={"row_limit": limit})
    if expected == 422:

        def forbidden(*args, **kwargs):
            pytest.fail("Rejected population reached context/model work")

        monkeypatch.setattr(service.observations, "history", forbidden)
        monkeypatch.setattr(service.registry, "get", forbidden)
        monkeypatch.setattr(service.catalog, "require", forbidden)
    with TestClient(create_app(service.settings, services=service)) as c:
        r = c.post(
            "/api/v1/forecasts",
            json=dict(
                origin_utc="2026-01-02T03:00:00Z",
                model_version="full-2025",
                model_ids=models,
                horizons=[1],
                zones={"zone_id": 1},
                include_uncertainty=uncertainty,
            ),
        )
        assert r.status_code == expected, r.text
        if expected == 422:
            assert r.json()["error"]["code"] == "query_population_exceeded"
            assert r.json()["error"]["details"] == dict(requested_rows=2, limit=1)
        else:
            assert r.json()["meta"]["row_count"] == 2
