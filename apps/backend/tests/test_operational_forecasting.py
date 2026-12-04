import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from flowcast_app.operations.events import HOUR
from flowcast_app.operations.forecasting import History, execute, initialize, project, seal
from flowcast_app.operations.state import Store
from test_operational_events import config, observation
from test_operational_state import delivery


@pytest.fixture
def store(tmp_path):
    db = Store(tmp_path / "run.sqlite", config(), {}, "test")
    yield db
    db.close()


def geography():
    return pd.DataFrame({"Borough": "Test", "service_zone": "yellow"}, index=range(1, 264))


class Engine:
    def __init__(self):
        self.geography = geography()

    def compute(self, cfg, origin, h, panel, snapshot):
        value = float(np.nansum(panel.values))
        rows = [
            {
                "zone_id": z,
                "model_id": m,
                "prediction": value,
                "native_prediction": value,
                "prediction_available": True,
                "native_prediction_available": True,
                "prediction_status": "native",
            }
            for m in ("ML03", "B05")
            for z in range(1, 264)
        ]
        return {
            "points": rows,
            "uncertainty": [{"zone_id": z, "model_id": "U01"} for z in range(1, 264)]
            if cfg.uncertainty and h == 1
            else [],
        }, {"test": True}


def seed(store, o):
    d = delivery(o)
    store.prepare(o, [d])
    store.receive(d.arrival)


def test_original_snapshot_causal_reconstruction_and_later_arrival(store):
    initialize(store)
    o = observation()
    original = o.start
    # Undelivered values are not in the active panel, even with expected source inventory.
    d = delivery(o, HOUR)
    store.prepare(o, [d])
    sid, panel = seal(store, original, geography())
    assert np.isnan(panel.values[-1]).all()
    store.receive(d.arrival)
    same, recovered = seal(store, original, geography())
    assert same == sid and np.isnan(recovered.values[-1]).all()
    future, checksum = project(store, original + HOUR, 999, geography())
    assert future.values[-2, 160] == 7 and checksum != panel.provenance["snapshot_digest"]
    execute(store, Engine(), sid, recovered)
    first = store.db.execute(
        "SELECT payload FROM predictions WHERE model='ML03' AND zone=1 AND horizon=1 LIMIT 1"
    ).fetchone()[0]
    assert json.loads(first)["prediction"] == 0
    next_id, next_panel = seal(store, original + HOUR, geography())
    execute(store, Engine(), next_id, next_panel)
    assert (
        store.db.execute(
            "SELECT payload FROM predictions WHERE origin=? AND model='ML03' "
            "AND zone=1 AND horizon=1 LIMIT 1",
            [original],
        ).fetchone()[0]
        == first
    )
    assert (
        json.loads(
            store.db.execute(
                "SELECT payload FROM predictions WHERE origin=? AND kind='point' LIMIT 1",
                [original + HOUR],
            ).fetchone()[0]
        )["prediction"]
        == 7
    )
    # The future lag contains the late observation, without changing the prior snapshot.
    assert next_panel.values[-2, 160] == 7


@pytest.mark.parametrize(
    "stage", ["before_compute", "before_publish", "inside_publish", "after_publish"]
)
def test_crash_boundaries_and_publication_uniqueness(store, stage):
    initialize(store)
    o = observation()
    seed(store, o)
    sid, panel = seal(store, o.start, geography())

    def crash(where):
        if where == stage:
            raise RuntimeError("owned worker interrupted")

    with pytest.raises(RuntimeError):
        execute(store, Engine(), sid, panel, crash)
    count = store.db.execute("SELECT count(*) FROM predictions").fetchone()[0]
    assert count == (789 if stage == "after_publish" else 0)
    execute(store, Engine(), sid, panel)
    execute(store, Engine(), sid, panel)
    assert store.db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 263 * 9
    assert store.db.execute("SELECT count(*) FROM attempts WHERE status='interrupted'").fetchone()[
        0
    ] == (stage != "after_publish")
    with pytest.raises(ValueError):
        History(panel, o.start, sid).history(pd.Timestamp("2026-01-01T00Z"))
    with pytest.raises(ValueError):
        History(panel, o.start, sid).history(pd.Timestamp(o.start, unit="us", tz="UTC"), full=True)
    assert (
        History(panel, o.start, sid).history(pd.Timestamp(o.start, unit="us", tz="UTC"))[0] is panel
    )


def test_corrupt_payload_or_digest_prevents_recovery(store):
    initialize(store)
    o = observation()
    seed(store, o)
    seal(store, o.start, geography())
    store.db.execute("UPDATE snapshots SET digest='bad'")
    with pytest.raises(ValueError):
        seal(store, o.start, geography())
    store.db.execute("UPDATE deliveries SET checksum='bad'")
    with pytest.raises(ValueError):
        project(store, o.start, 999, geography())


def test_outcome_only_does_not_enter_history_and_invalid_population_rejects(store):
    initialize(store)
    o = observation()
    d = delivery(o, 25 * HOUR)
    store.prepare(o, [d])
    store.receive(d.arrival)
    sid, panel = seal(store, o.start + 26 * HOUR, geography())
    assert np.isnan(panel.values).all()
    engine = Engine()
    engine.compute = lambda *args: ({"points": [], "uncertainty": []}, {})
    with pytest.raises(ValueError):
        execute(store, engine, sid, panel)


def test_frozen_adapter_routes_original_snapshot_to_existing_service(monkeypatch, store):
    from flowcast_app.operations.forecasting import FrozenForecasts

    initialize(store)
    o = observation()
    seed(store, o)
    sid, panel = seal(store, o.start, geography())
    seen = []

    class Forecasts:
        def __init__(self, catalog, registry, history):
            assert catalog == "catalog" and registry == "registry"
            self.history = history

        def compute(self, request):
            seen.append(request)
            return self.history.history(pd.Timestamp(request.origin_utc))[0]

    monkeypatch.setattr("flowcast_app.operations.forecasting.Forecasts", Forecasts)
    services = SimpleNamespace(
        catalog="catalog", registry="registry", observations=SimpleNamespace(geography=geography())
    )
    engine = FrozenForecasts(services)
    assert engine.compute(store.config, o.start, 1, panel, sid) is panel
    assert seen[0].model_ids == ["ML03", "B05"] and seen[0].include_uncertainty


def test_undelivered_payload_perturbation_leaves_inputs_and_results_identical(tmp_path):
    from dataclasses import replace

    snapshots = []
    populations = []
    for n, value in enumerate((100, 10000)):
        db = Store(tmp_path / f"variant-{n}.sqlite", config(), {}, f"run-{n}")
        initialize(db)
        o = replace(observation(), count=value)
        d = delivery(o, HOUR)
        db.prepare(o, [d])
        sid, panel = seal(db, o.start, geography())
        snapshots.append(panel.provenance["snapshot_digest"])
        execute(db, Engine(), sid, panel)
        populations.append(
            [
                (
                    *tuple(r)[:-1],
                    {
                        key: value
                        for key, value in json.loads(r["payload"]).items()
                        if key != "snapshot_id"
                    },
                )
                for r in db.db.execute(
                    "SELECT origin,horizon,zone,model,kind,payload FROM predictions "
                    "ORDER BY origin,horizon,zone,model,kind"
                )
            ]
        )
        db.close()
    assert snapshots[0] == snapshots[1] and populations[0] == populations[1]


def test_operational_job_exception_is_published_failure_without_substitution(store):
    initialize(store)
    o = observation()
    seed(store, o)
    sid, panel = seal(store, o.start, geography())
    engine = Engine()

    def failed(*args):
        raise RuntimeError("controlled estimator job failure")

    engine.compute = failed
    execute(store, engine, sid, panel)
    assert store.db.execute("SELECT count(*) FROM jobs WHERE state='failed'").fetchone()[0] == 4
    rows = [
        json.loads(r[0])
        for r in store.db.execute("SELECT payload FROM predictions WHERE model='ML03'")
    ]
    assert all(
        r["prediction_status"] == "failed" and r["prediction"] is None and not r["fallback_used"]
        for r in rows
    )
    count = store.db.execute("SELECT count(*) FROM attempts").fetchone()[0]
    execute(store, engine, sid, panel)
    assert store.db.execute("SELECT count(*) FROM attempts").fetchone()[0] == count


def test_corrupt_completed_publication_and_wrong_model_population_are_rejected(store):
    initialize(store)
    o = observation()
    seed(store, o)
    sid, panel = seal(store, o.start, geography())
    execute(store, Engine(), sid, panel)
    store.db.execute("UPDATE predictions SET payload='{}' WHERE rowid=1")
    with pytest.raises(ValueError):
        execute(store, Engine(), sid, panel)


def test_complete_count_but_wrong_zone_model_keys_cannot_publish(store):
    initialize(store)
    o = observation()
    seed(store, o)
    sid, panel = seal(store, o.start, geography())
    engine = Engine()
    original = engine.compute

    def wrong(*args):
        data, meta = original(*args)
        data["points"][0]["model_id"] = "ML02"
        return data, meta

    engine.compute = wrong
    with pytest.raises(ValueError):
        execute(store, engine, sid, panel)
    assert store.db.execute("SELECT count(*) FROM predictions").fetchone()[0] == 0
