from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from flowcast_app.config import Settings
from flowcast_app.errors import AppError
from flowcast_app.http import create_app
from flowcast_app.operations import alerts, evaluation, forecasting, monitoring
from flowcast_app.operations.contracts import PredictionQuery
from flowcast_app.operations.controller import Controller, Cursors
from flowcast_app.operations.events import HOUR, stamp
from flowcast_app.operations.state import Workspace
from test_operational_events import config, observation
from test_operational_forecasting import Engine
from test_operational_state import delivery


@pytest.fixture
def service(tmp_path):
    settings = Settings(workspace=tmp_path)
    host = Workspace(tmp_path)
    store = host.create(config(horizons=(1,), uncertainty=False), {"source": "immutable"})
    forecasting.initialize(store)
    evaluation.initialize(store)
    monitoring.initialize(store)
    store.db.execute("CREATE TABLE storage_policy(id INTEGER PRIMARY KEY,payload TEXT)")
    store.db.execute('INSERT INTO storage_policy VALUES(1,\'{"identity":"fixture"}\')')
    store.db.execute(
        "CREATE TABLE storage_policy_revisions(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)"
    )
    store.db.execute("CREATE TABLE monitor_protocol(id INTEGER PRIMARY KEY,payload TEXT)")
    store.db.execute('INSERT INTO monitor_protocol VALUES(1,\'{"reference":"fixture"}\')')
    o = observation()
    store.prepare(o, [delivery(o)])
    store.receive(o.start + HOUR)
    snapshot, panel = forecasting.seal(store, o.start, Engine().geography)
    forecasting.execute(store, Engine(), snapshot, panel)
    store.change("paused")
    run = store.info()["run"]
    store.close()
    services = SimpleNamespace(settings=settings, operations_workspace=host, close=lambda: None)
    yield services, run
    host.close()


def test_latest_resource_policy_is_metadata_and_preserves_run_state(service):
    import json

    from flowcast_app.operations.state import Store

    services, run = service
    controller = Controller(services)
    assert controller.descriptor(run)["summary"]["storage_policy"] == {"identity": "fixture"}
    db = Store(controller.path(run))
    revised = {"limits": {"identity": "synthetic_revised"}, "parent_revision": 0}
    db.db.execute("INSERT INTO storage_policy_revisions(payload) VALUES(?)", [json.dumps(revised)])
    db.close()
    descriptor = controller.descriptor(run)
    assert descriptor["state"] == "paused" and descriptor["run_id"] == run
    assert descriptor["summary"]["storage_policy"] == revised
    controller.close()


def test_operations_security_body_contracts_and_read_only_status(service):
    services, run = service
    with TestClient(
        create_app(services.settings, services), base_url="http://127.0.0.1:8000"
    ) as client:
        root = "/api/v1/operations"
        assert (
            client.get(root + "/control-context", headers={"Host": "evil.example"}).status_code
            == 403
        )
        assert client.get(root + "/control-context", headers={"Origin": "null"}).status_code == 403
        context = client.get(root + "/control-context")
        assert context.status_code == 200
        assert context.headers["cache-control"] == "no-store"
        token = context.json()["data"]["control_token"]
        headers = {"X-FlowCast-Control": token}
        response = client.get(root + "/runs/" + run)
        assert response.status_code == 200
        assert response.json()["simulation"] and response.json()["data"]["state"] == "paused"
        assert client.get(root + "/runs?unknown=x").status_code == 422
        assert client.get(root + "/runs/" + run + "?detail=all").status_code == 422
        body = {
            "command_id": "stop",
            "expected_state_revision": response.json()["data"]["state_revision"],
            "action": "stop",
        }
        assert client.post(root + "/runs/" + run + "/commands", json=body).status_code == 403
        assert (
            client.post(
                root + "/runs/" + run + "/commands",
                json=body,
                headers={**headers, "Origin": "http://evil.example"},
            ).status_code
            == 403
        )
        assert (
            client.post(
                root + "/runs/" + run + "/commands",
                content="x" * 17000,
                headers={**headers, "Content-Type": "application/json"},
            ).status_code
            == 413
        )
        assert (
            client.post(
                root + "/runs/" + run + "/commands", json={**body, "extra": True}, headers=headers
            ).status_code
            == 422
        )
        first = client.post(root + "/runs/" + run + "/commands", json=body, headers=headers)
        assert first.status_code == 202
        assert (
            client.post(root + "/runs/" + run + "/commands", json=body, headers=headers).status_code
            == 202
        )
        assert (
            client.post(
                root + "/runs/" + run + "/commands", json={**body, "speed": 60}, headers=headers
            ).status_code
            == 409
        )
        assert client.get(root + "/runs/" + run).json()["data"]["state"] == "stopped"


def test_frozen_prediction_cursor_excludes_new_rows_and_rejects_tamper(service):
    services, run = service
    controller = Controller(services)
    q = PredictionQuery(
        origin_start_utc=stamp(config().start - HOUR),
        origin_end_utc=stamp(config().end),
        model_ids="ML03,B05",
        horizons="1",
        all_zones=True,
        limit=1,
    )
    rows, meta = controller.page(run, q, "predictions")
    assert len(rows) == 1 and meta["next_cursor"]
    first = rows[0]["identity"]
    cursor = meta["next_cursor"]
    rows2, _ = controller.page(run, q.model_copy(update={"cursor": cursor}), "predictions")
    assert rows2[0]["identity"] != first
    with pytest.raises(AppError):
        controller.page(
            run, q.model_copy(update={"cursor": cursor[:-10] + "abcdefghij"}), "predictions"
        )
    with pytest.raises(AppError):
        controller.page(
            run, q.model_copy(update={"cursor": cursor, "model_ids": "ML03"}), "predictions"
        )
    with pytest.raises(ValueError):
        controller.page(run, q.model_copy(update={"horizons": "1,1"}), "predictions")
    with pytest.raises(AppError):
        controller.descriptor("../escape")
    controller.close()


def test_alert_history_acknowledgement_and_suppression_api(service):
    services, run = service
    from flowcast_app.operations.state import Store

    db = Store(services.operations_workspace.root / run / "run.sqlite")
    alerts.observe(db, "condition", "quality", db.info()["clock"], 2, "fixture")
    episode = dict(db.db.execute("SELECT * FROM episodes").fetchone())
    db.close()
    with TestClient(
        create_app(services.settings, services), base_url="http://127.0.0.1:8000"
    ) as client:
        prefix = f"/api/v1/operations/runs/{run}/alerts"
        token = client.get("/api/v1/operations/control-context").json()["data"]["control_token"]
        headers = {"X-FlowCast-Control": token}
        assert (
            client.get(prefix + "?history=false&status=open").json()["data"][0]["payload"][
                "episode"
            ]["state"]
            == "open"
        )
        body = {
            "command_id": "ack",
            "expected_alert_revision": episode["revision"],
            "note": "Reviewed",
        }
        assert (
            client.post(
                prefix + f"/{episode['id']}/acknowledgements", json=body, headers=headers
            ).status_code
            == 200
        )
        assert (
            client.post(
                prefix + f"/{episode['id']}/acknowledgements", json=body, headers=headers
            ).status_code
            == 200
        )
        result = client.get(prefix + "?history=false").json()["data"][0]["payload"]["episode"]
        assert result["state"] == "open" and result["acknowledgement"] == "Reviewed"
        invalid = {
            **body,
            "command_id": "suppress",
            "expected_alert_revision": result["revision"],
            "expires_at_simulated_utc": stamp(config().start + 8 * 24 * HOUR),
        }
        assert (
            client.post(
                prefix + f"/{episode['id']}/suppressions", json=invalid, headers=headers
            ).status_code
            == 422
        )


def test_cursor_capacity_expiry_and_exact_snapshot():
    cursors = Cursors()
    states = [cursors.freeze({"x": 1}, "run", 3, 10, None) for _ in range(32)]
    with pytest.raises(AppError):
        cursors.freeze({}, "other", 1, 20, None)
    token = cursors.token(states[0], ["origin", 1])
    state = cursors.freeze({"x": 1}, "run", 999, 999, token)
    assert state["revision"] == 3 and state["upper"] == 10
    cursors.live.clear()
    with pytest.raises(AppError):
        cursors.freeze({"x": 1}, "run", 3, 10, token)


def test_creation_idempotency_managed_worker_conflicts_and_responsive_status(service, monkeypatch):
    import threading

    from flowcast_app.operations import controller as module

    services, run = service
    gate = threading.Event()
    started = threading.Event()

    class Runner:
        def __init__(self, svc):
            self.host = svc.operations_workspace
            self.budgets = SimpleNamespace(check=lambda *a, **k: None, close=lambda: None)

        def configure_storage(self, store):
            pass

        def create(self, cfg):
            db = self.host.create(cfg, {"source": "synthetic"})
            forecasting.initialize(db)
            evaluation.initialize(db)
            monitoring.initialize(db)
            db.change("paused")
            return db

        def run(self, store, speed, step, stop=lambda: False):
            started.set()
            gate.wait(10)
            store.change("paused", "synthetic safe boundary")

    monkeypatch.setattr(module, "Runner", Runner)
    with TestClient(
        create_app(services.settings, services), base_url="http://127.0.0.1:8000"
    ) as client:
        root = "/api/v1/operations"
        headers = {
            "X-FlowCast-Control": client.get(root + "/control-context").json()["data"][
                "control_token"
            ]
        }
        body = {
            "creation_id": "create-once",
            "start_utc": "2026-02-09T05:00:00Z",
            "end_utc": "2026-02-09T06:00:00Z",
            "seed": 6004,
        }
        created = client.post(root + "/runs", json=body, headers=headers)
        assert created.status_code == 201
        assert (
            client.post(root + "/runs", json=body, headers=headers).json()["data"]["run_id"]
            == created.json()["data"]["run_id"]
        )
        assert (
            client.post(root + "/runs", json={**body, "seed": 6005}, headers=headers).status_code
            == 409
        )
        status = client.get(root + "/runs/" + run).json()["data"]
        command = {
            "command_id": "start-once",
            "expected_state_revision": status["state_revision"],
            "action": "start",
            "speed": 0,
        }
        try:
            assert (
                client.post(
                    root + "/runs/" + run + "/commands", json=command, headers=headers
                ).status_code
                == 202
            )
            assert started.wait(2)
            assert client.get(root + "/runs/" + run).json()["data"]["state"] == "running"
            assert (
                client.post(
                    root + "/runs/" + run + "/commands", json=command, headers=headers
                ).status_code
                == 202
            )
            assert (
                client.post(
                    root + "/runs/" + run + "/commands",
                    json={**command, "speed": 60},
                    headers=headers,
                ).status_code
                == 409
            )
            other = created.json()["data"]
            other_command = {
                **command,
                "command_id": "other-start",
                "expected_state_revision": other["state_revision"],
            }
            assert (
                client.post(
                    root + "/runs/" + other["run_id"] + "/commands",
                    json=other_command,
                    headers=headers,
                ).status_code
                == 409
            )
        finally:
            gate.set()
