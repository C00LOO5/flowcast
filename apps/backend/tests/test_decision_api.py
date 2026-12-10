"""Synthetic scientific/API parity, ownership, strict boundaries and immutable reads."""

import asyncio
import json
import threading
from contextlib import contextmanager
from datetime import UTC, datetime
from fractions import Fraction
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient
from flowcast_app.config import Settings
from flowcast_app.decision_contracts import DecisionRequest, DecisionResultsQuery
from flowcast_app.decision_service import Decisions, admission
from flowcast_app.errors import AppError
from flowcast_app.http import create_app
from flowcast_app.operations.state import Workspace
from flowcast_app.resources import Resources

from flowcast.decision.artifacts import Publication
from flowcast.decision.contracts import Epoch, Forecast, Provenance
from flowcast.decision.policies import allocate
from flowcast.decision.settings import derive

ROOT = "/api/v1/decisions"


@pytest.fixture
def decision_service(tmp_path, monkeypatch):
    settings = Settings(workspace=tmp_path)
    services = SimpleNamespace(
        settings=settings,
        catalog=SimpleNamespace(identity="a" * 64),
        operations_workspace=Workspace(tmp_path),
        resources=Resources(settings),
    )
    services.decisions = Decisions(services)
    services.close = services.operations_workspace.close
    services.readiness = lambda: {"status": "ready"}
    provenance = Provenance("synthetic", "b" * 64)

    def reference(artifact, version, scenario):
        return derive([100] + [0] * 262, version, provenance, scenario)

    def load(epoch, policies, con):
        values = (Fraction(1, 4), Fraction(100)) + (Fraction(),) * 261
        return {"statistics": SimpleNamespace(sha256="b" * 64)}, {
            source: Forecast(
                epoch,
                source,
                values,
                provenance,
                (("synthetic",),) * 263 if source.startswith("U01") else (),
            )
            for source in ("B05", "ML03", "U01-q10", "U01-q50", "U01-q90")
        }

    monkeypatch.setattr(services.decisions, "load", load)
    monkeypatch.setattr("flowcast_app.decision_service.saved_reference", reference)

    class Guard:
        def __init__(self, *args):
            pass

        def check(self):
            pass

        def close(self):
            return {"breach": None}

    monkeypatch.setattr("flowcast_app.decision_service.Guard", Guard)

    def forbidden(*args, **kwargs):
        pytest.fail("Normal application computation must never use reference solvers")

    monkeypatch.setattr("scipy.optimize.linprog", forbidden)
    monkeypatch.setattr("scipy.optimize.milp", forbidden)
    yield services, load, reference
    services.close()


def body(**changes):
    return dict(
        origin_utc="2025-11-03T04:00:00Z",
        model_version="original-2025-jan-aug",
        scenario_id="D00",
        policy_ids=["P01", "P04", "P06", "P07"],
        catalog_sha256="a" * 64,
        **changes,
    )


@contextmanager
def client(services):
    with TestClient(create_app(services.settings, services), base_url="http://127.0.0.1:8000") as c:
        token = c.get(ROOT + "/capabilities").json()["data"]["control_token"]
        yield c, {"X-FlowCast-Control": token}


def test_compute_parity_exact_quantiles_alias_and_provenance(decision_service):
    services, load, ref = decision_service
    with client(services) as (c, headers):
        response = c.post(ROOT + "/compute", json=body(), headers=headers)
        assert response.status_code == 200, response.text
        envelope = response.json()
        data = envelope["data"]
        assert envelope["simulation"] and envelope["meta"]["row_count"] == 4 * 263
        assert len(data["decisions"]) == 3 and "outcome" not in data
        epoch = Epoch(datetime(2025, 11, 3, 4, tzinfo=UTC), "original-2025-jan-aug")
        _, forecasts = load(epoch, (), None)
        expected, failures = allocate(
            ref(None, epoch.version, "D00"), epoch, forecasts, tuple(body()["policy_ids"])
        )
        assert not failures
        for row in data["decisions"]:
            canonical = expected[row["physical_policy_id"]]
            assert tuple(row["allocation"]) == canonical.solution.allocation
            quantity = row["planning_objective"]
            assert (
                Fraction(int(quantity["numerator"]), int(quantity["denominator"]))
                == canonical.solution.objective
            )
            assert row["feasible"] and row["adjustment"] == canonical.solution.adjustment
        assert data["decisions"][1]["logical_policy_ids"] == ["P04", "P06"]
        assert len(data["decisions"][2]["quantile_metadata"]) == 263
        assert data["provenance"]["source_commit"] is not None
        assert data["provenance"]["source_sha256"]
        assert (
            data["provenance"]["dependency_lock_sha256"]["uv.lock"]
            == "7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555"
        )
        assert c.get(ROOT + "/provenance/" + data["provenance"]["id"]).status_code == 200
        assert c.get(ROOT + "/provenance/unknown").status_code == 404
        assert not services.resources.inference and not services.operations_workspace.decision_busy


@pytest.mark.parametrize(
    "changes,code",
    [
        ({"scenario_id": "D99"}, 422),
        ({"policy_ids": ["P06", "P06"]}, 422),
        ({"horizon_hours": True}, 422),
        ({"horizon_hours": 3}, 422),
        ({"actuals": [1]}, 422),
        ({"catalog_sha256": "c" * 64}, 409),
        ({"origin_utc": "2026-04-01T04:00:00Z"}, 409),
        ({"model_version": "full-2025"}, 409),
        ({"policy_ids": ["H01"]}, 422),
    ],
)
def test_invalid_stale_requests_never_take_admission(decision_service, monkeypatch, changes, code):
    services, _, _ = decision_service

    @contextmanager
    def forbidden(*args, **kwargs):
        pytest.fail("Invalid request reserved heavy admission")
        yield

    with client(services) as (c, headers):
        monkeypatch.setattr(services.resources, "admit", forbidden)
        request = body()
        request.update(changes)
        assert c.post(ROOT + "/compute", json=request, headers=headers).status_code == code


def test_security_unknown_queries_and_body_bounds(decision_service):
    services, _, _ = decision_service
    with client(services) as (c, headers):
        assert c.post(ROOT + "/compute", json=body()).status_code == 403
        assert (
            c.post(
                ROOT + "/compute", json=body(), headers={**headers, "Origin": "http://evil"}
            ).status_code
            == 403
        )
        assert c.get(ROOT + "/capabilities", headers={"Host": "evil"}).status_code == 403
        assert c.get(ROOT + "/capabilities", headers={"Forwarded": "host=evil"}).status_code == 403
        assert (
            c.post(
                ROOT + "/compute",
                content=" " * 16385,
                headers={**headers, "Content-Type": "application/json"},
            ).status_code
            == 413
        )
        assert c.get(ROOT + "/capabilities?unknown=1").status_code == 422
        assert c.post(ROOT + "/compute?unknown=1", json=body(), headers=headers).status_code == 422
        assert c.get(ROOT + "/experiments?limit=65").status_code == 422
        assert c.get(ROOT + "/experiments?limit=1&limit=2").status_code == 422


def test_missing_forecast_is_explicit_and_no_fallback(decision_service, monkeypatch):
    services, _, _ = decision_service
    monkeypatch.setattr(
        services.decisions,
        "load",
        lambda *args: ({"statistics": SimpleNamespace(sha256="b" * 64)}, {}),
    )
    with client(services) as (c, headers):
        result = c.post(ROOT + "/compute", json=body(), headers=headers).json()["data"]
        assert [d["physical_policy_id"] for d in result["decisions"]] == ["P01"]
        assert set(result["failures"]) == {"P04", "P06", "P07"}


def test_competing_admission_and_failure_release(decision_service, monkeypatch):
    services, _, _ = decision_service
    with client(services) as (c, headers):
        with services.resources.admit(heavy=True):
            assert c.post(ROOT + "/compute", json=body(), headers=headers).status_code == 429

        def fail(*args):
            raise ValueError("synthetic input failure")

        monkeypatch.setattr(services.decisions, "load", fail)
        assert c.post(ROOT + "/compute", json=body(), headers=headers).status_code == 503
        assert not services.resources.inference and not services.operations_workspace.decision_busy


def test_worker_owns_admission_until_native_completion(decision_service):
    services, _, _ = decision_service
    entered, release = threading.Event(), threading.Event()

    def native():
        with admission(services):
            entered.set()
            assert release.wait(5)

    worker = threading.Thread(target=native)
    worker.start()
    assert entered.wait(5)
    try:
        assert services.operations_workspace.decision_busy
        with pytest.raises(AppError):
            with services.resources.admit(heavy=True):
                pass
    finally:
        release.set()
        worker.join()
    assert not services.resources.inference and not services.operations_workspace.decision_busy


def test_cancelled_http_response_does_not_release_native_admission(decision_service, monkeypatch):
    services, load, _ = decision_service
    entered, release = threading.Event(), threading.Event()

    def blocked(*args):
        entered.set()
        assert release.wait(5)
        return load(*args)

    monkeypatch.setattr(services.decisions, "load", blocked)
    app = create_app(services.settings, services)
    app.state.services = services

    async def verify():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8000"
        ) as c:
            token = (await c.get(ROOT + "/capabilities")).json()["data"]["control_token"]
            request = asyncio.create_task(
                c.post(ROOT + "/compute", json=body(), headers={"X-FlowCast-Control": token})
            )
            assert await asyncio.to_thread(entered.wait, 3)
            request.cancel()
            await asyncio.sleep(0.01)
            try:
                assert services.resources.inference and services.operations_workspace.decision_busy
            finally:
                release.set()
            with pytest.raises(asyncio.CancelledError):
                await request
            for _ in range(100):
                if not services.resources.inference:
                    break
                await asyncio.sleep(0.01)
            assert (
                not services.resources.inference and not services.operations_workspace.decision_busy
            )

    asyncio.run(verify())


def test_completed_publication_selection_pagination_alias_and_masks(decision_service, tmp_path):
    services, load, reference = decision_service
    epoch = Epoch(datetime(2025, 11, 3, 4, tzinfo=UTC), "original-2025-jan-aug")
    ref = reference(None, epoch.version, "D00")
    _, forecasts = load(epoch, (), None)
    decisions, _ = allocate(ref, epoch, forecasts, ("P06",))
    root = tmp_path / "publication"
    pub = Publication(root, {"scenario_id": "D00"})
    services.decisions.publications = {"synthetic": "publication"}
    assert services.decisions.experiments() == []
    pub.partition("prelude", list(decisions.values()), {"reference": []}, [])
    static, _ = allocate(ref, epoch, forecasts, ("P01",))
    pub.partition(
        "day",
        list(static.values()),
        {
            "scheduled": [
                {
                    "epoch": epoch.origin.isoformat(),
                    "primary_reason": "canonical_outcome_unavailable",
                    "evaluations": {},
                }
            ]
        },
        [],
    )
    pub.complete()
    query = DecisionResultsQuery(
        start_utc="2025-11-03T04:00:00Z", end_utc="2025-11-03T05:00:00Z", policy_id="P04", limit=2
    )
    data = services.decisions.results("synthetic", query)
    assert data["total_selected_rows"] == 263 and data["next_offset"] == 2
    assert [r["zone_id"] for r in data["rows"]] == [1, 2]
    assert data["rows"][0]["physical_policy_id"] == "P06"
    assert data["rows"][0]["evaluation"]["primary_reason"] == "canonical_outcome_unavailable"
    next_page = services.decisions.results("synthetic", query.model_copy(update={"offset": 2}))
    assert [r["zone_id"] for r in next_page["rows"]] == [3, 4]
    assert len(services.decisions.experiments()) == 1
    with pytest.raises(ValueError):
        DecisionResultsQuery(
            start_utc="2025-11-01T00:00:00Z", end_utc="2025-12-01T00:00:00Z", limit=1
        )
    (root / "configuration.json").write_text(json.dumps({"corrupted": True}))
    with pytest.raises(AppError):
        services.decisions.results("synthetic", query)


def test_default_final_publications_resolve_phase07_final_v4_and_handle_incomplete(
    decision_service, tmp_path
):
    services, load, reference = decision_service
    defaults = Decisions(services).publications
    expected_final = ("D00", "D01", "D02", "D03", "D04", "D05", "D06", "D07", "S01", "H01")
    assert set(defaults) == {"development", "dst-control", *("final-" + g for g in expected_final)}
    for group in expected_final:
        assert defaults["final-" + group] == f"data/processed/phase07-final-v4/{group}"

    epoch = Epoch(datetime(2025, 11, 3, 4, tzinfo=UTC), "original-2025-jan-aug")
    ref = reference(None, epoch.version, "D00")
    _, forecasts = load(epoch, (), None)
    decisions, _ = allocate(ref, epoch, forecasts, ("P06",))

    for identifier, rel_path in defaults.items():
        scenario = identifier.removeprefix("final-")
        if scenario not in ("D00", "D01", "D02", "D03", "D04", "D05", "D06", "D07"):
            scenario = "D00"
        pub = Publication(
            tmp_path / rel_path,
            {"scenario_id": scenario, "noncausal": identifier == "final-H01"},
        )
        if identifier == "final-H01":
            from dataclasses import replace

            d_list = [replace(decisions["P06"], policy="H01")]
        else:
            d_list = [decisions["P06"]]
        pub.partition("day-20251103-00", d_list, {"scheduled": []}, [])
        if identifier != "final-D07":
            pub.complete()

    # D07 is intentionally incomplete (missing manifest.json):
    # skipped by experiments(), 404 by results()
    discovered = {row["id"]: row for row in services.decisions.experiments()}
    assert len(discovered) == 11
    assert "final-D07" not in discovered
    query = DecisionResultsQuery(
        start_utc="2025-11-03T04:00:00Z", end_utc="2025-11-03T05:00:00Z", policy_id="P06", limit=5
    )
    with pytest.raises(AppError, match="incomplete"):
        services.decisions.results("final-D07", query)

    # Complete D07 -> all 12 experiments (2 development/control + 10 final)
    # discoverable and readable
    Publication(
        tmp_path / defaults["final-D07"], {"scenario_id": "D07", "noncausal": False}, resume=True
    ).complete()
    discovered_all = {row["id"]: row for row in services.decisions.experiments()}
    assert len(discovered_all) == 12
    assert set(discovered_all) == set(defaults)
    res_d05 = services.decisions.results(
        "final-D05", query.model_copy(update={"scenario_id": "D05"})
    )
    assert res_d05["total_selected_rows"] == 263 and len(res_d05["rows"]) == 5
    assert res_d05["rows"][0]["physical_policy_id"] == "P06"
    res_h01 = services.decisions.results("final-H01", query.model_copy(update={"policy_id": "H01"}))
    assert (
        res_h01["total_selected_rows"] == 263 and res_h01["rows"][0]["physical_policy_id"] == "H01"
    )


def test_active_operational_reservation_refuses_decisions(decision_service):
    services, _, _ = decision_service
    host = services.operations_workspace
    path = host.root / "other"
    path.mkdir()
    import sqlite3

    db = sqlite3.connect(path / "run.sqlite")
    db.execute("CREATE TABLE state(id INTEGER,state TEXT)")
    db.execute("INSERT INTO state VALUES(1,'paused')")
    db.commit()
    db.close()
    host.db.execute("UPDATE active SET run='other' WHERE id=1")
    with pytest.raises(AppError, match="operational run"):
        services.decisions.compute(DecisionRequest(**body()))
    assert not services.resources.inference and not host.decision_busy


def test_real_retained_projection_keeps_optional_sources_and_future_columns_separate(
    decision_service, tmp_path
):
    import hashlib

    import pyarrow as pa
    import pyarrow.parquet as pq

    services, _, reference = decision_service
    epoch = Epoch(datetime(2025, 11, 3, 4, tzinfo=UTC), "original-2025-jan-aug")
    path = tmp_path / "predictions-h01-ML03.parquet"
    rows = [
        dict(
            zone_id=z,
            origin_utc=epoch.origin,
            target_timestamp_utc=epoch.target,
            horizon_hours=1,
            model_id="ML03",
            input_policy="baseline",
            target_policy="baseline",
            prediction=0.25,
            prediction_available=True,
            native_prediction_available=True,
            prediction_status="native",
            clipped=False,
            fallback_used=False,
            fallback_id="none",
            model_bundle_sha256="d" * 64,
            freeze_sha256="e" * 64,
            actual=999999,
            target_available=False,
        )
        for z in range(1, 264)
    ]
    pq.write_table(pa.Table.from_pylist(rows), path)
    stats = tmp_path / "statistics.npz"
    stats.write_bytes(b"mock-statistics")
    paths = {"statistics-" + epoch.version: stats, "A-2025-ML03": path}
    entries = {
        key: SimpleNamespace(
            path="retained/" + p.name, sha256=hashlib.sha256(p.read_bytes()).hexdigest()
        )
        for key, p in paths.items()
    }
    services.catalog = SimpleNamespace(
        entries=entries, verify=lambda key: paths[key], identity="a" * 64
    )
    adapter = Decisions(services)
    with services.resources.connection() as con:
        inputs, forecasts = adapter.load(epoch, ("P06", "P05", "P07"), con)
    assert set(forecasts) == {"ML03"} and set(inputs) == {"statistics", "ml"}
    assert forecasts["ML03"].complete() == (Fraction(1, 4),) * 263
    assert set(forecasts["ML03"].provenance.model_ids) == {"d" * 64, "e" * 64}
    first, _ = allocate(reference(None, epoch.version, "D00"), epoch, forecasts, ("P06",))
    for row in rows:
        row["actual"], row["target_available"] = 0, True
    pq.write_table(pa.Table.from_pylist(rows), path)
    entries["A-2025-ML03"].sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    with services.resources.connection() as con:
        _, changed = adapter.load(epoch, ("P06",), con)
    second, _ = allocate(reference(None, epoch.version, "D00"), epoch, changed, ("P06",))
    assert first["P06"].solution == second["P06"].solution
