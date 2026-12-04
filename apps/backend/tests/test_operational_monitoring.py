import math
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from flowcast_app.errors import AppError
from flowcast_app.operations import alerts
from flowcast_app.operations.events import DAY, HOUR, instant, stamp
from flowcast_app.operations.monitoring import Monitor, initialize
from flowcast_app.operations.state import Store
from flowcast_app.operations.statistics import (
    adjusted_distribution,
    adjusted_mean,
    bins,
    calendar_cells,
    categorize,
    histogram,
    js_distance,
    support,
    threshold,
)
from test_operational_events import config


def test_js_independent_hand_controls_bins_and_missing():
    assert js_distance([1, 0], [0, 1]) == 1
    assert js_distance([1, 1], [2, 2]) == 0
    # p=(1,0), q=(.5,.5), m=(.75,.25), calculated directly.
    expected = math.sqrt((math.log2(4 / 3) + 0.5 * math.log2(2 / 3) + 0.5) / 2)
    assert js_distance([1, 0], [1, 1]) == pytest.approx(expected, abs=1e-14)
    assert bins([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])["edges"] == list(range(1, 10))
    d = bins([3, 3, np.nan])
    v, missing = categorize([2, 3, 4, np.nan], d)
    assert v.tolist() == [0, 1, 2, 3] and missing == 3
    assert bins([np.nan])["kind"] == "unsupported"
    assert categorize([0, np.nan], bins([np.nan]))[0].tolist() == [0, 1]
    for p, q in [([0], [0]), ([-1, 1], [1, 1]), ([1], [1, 2])]:
        with pytest.raises(ValueError):
            js_distance(p, q)


def test_calendar_weights_do_not_call_population_mix_drift():
    reference = np.zeros((2, 168, 2))
    current = np.zeros_like(reference)
    reference[:, :, 0] = 2
    current[:, :, 0] = 1
    current[0, :, 0] = 1000
    assert adjusted_distribution(reference, current)["distance"] == 0
    current[1, 0] = [0, 1]
    assert adjusted_distribution(reference, current)["distance"] > 0
    assert adjusted_distribution(reference, np.zeros_like(current))["distance"] is None
    with pytest.raises(ValueError):
        adjusted_distribution([1], [1])
    times = pd.date_range("2025-11-02T05Z", periods=3, freq="h")
    cells, local = calendar_cells(times, 0)
    assert cells[0] == cells[1] and local[0].utcoffset() != local[1].utcoffset()
    assert histogram([1, 2, np.nan], cells, bins([1, 2])).sum() == 3
    # Opposite geographical shifts must not cancel by pooling unlike zone bins.
    r = np.zeros((2, 168, 2))
    c = np.zeros_like(r)
    r[0, :, 0] = 2
    r[1, :, 1] = 2
    c[0, :, 1] = 1
    c[1, :, 0] = 1
    assert adjusted_distribution(r, c)["distance"] == pytest.approx(1)


@pytest.mark.parametrize(
    "family,value,reference,expected",
    [
        ("feature", 0.15, None, 1),
        ("feature", 0.25, None, 2),
        ("prediction", 0.149, None, 0),
        ("delivery", 0.01, None, 0),
        ("delivery", 0.05, None, 1),
        ("delivery", 0.051, None, 2),
        ("error", 6, 5, 1),
        ("error", 8, 6, 2),
        ("error", 1, 0, 1),
        ("error", 2, 0, 2),
        ("error", 0, 0, 0),
        ("coverage", 0.75, 0.8, 1),
        ("coverage", 0.7, 0.8, 2),
        ("coverage", 0.6, 0.7, 2),
        ("coverage", 0.2, 0.3, 2),
        ("coverage", None, 0.8, None),
        ("error", 3, None, None),
        ("coverage", 0.7, None, None),
    ],
)
def test_frozen_threshold_boundaries(family, value, reference, expected):
    assert threshold(family, value, reference) == expected


def test_adjusted_mean_uses_current_calendar_support_and_minimums():
    count = np.zeros((2, 168))
    total = np.zeros_like(count)
    count[0, 0] = 2
    total[0, 0] = 4
    result = adjusted_mean([3, 9], [0, 1], [0, 0], count, total)
    assert result["current"] == 3 and result["reference"] == 2 and result["retention"] == 0.5
    times = pd.date_range("2026-02-08T05Z", periods=144, freq="h")
    assert support(times, np.ones(144, dtype=bool), per_zone=True)["supported"]
    assert not support(times, np.ones(144, dtype=bool))["supported"]
    assert not support(times[:-1], np.ones(143, dtype=bool), per_zone=True)["supported"]


@pytest.fixture
def db(tmp_path):
    cfg = replace(config(), start=instant("2026-02-08T00Z"), end=instant("2026-02-18T00Z"))
    store = Store(tmp_path / "run.sqlite", cfg, {}, "monitor")
    initialize(store)
    yield store
    store.close()


def episode(db):
    return dict(db.db.execute("SELECT * FROM episodes ORDER BY id DESC LIMIT 1").fetchone())


def test_alert_persistence_unknown_ack_suppression_recurrence_and_restart(db):
    end = instant("2026-02-15T00Z")
    alerts.observe(db, "x", "feature", end, 2, "first", "reference")
    assert episode(db)["state"] == "pending"
    alerts.observe(db, "x", "feature", end + DAY, 1, "warning", "reference")
    assert episode(db)["state"] == "open" and episode(db)["severity"] == 1
    row = episode(db)
    ack = alerts.human(db, row["id"], "ack", row["revision"], "acknowledge", "Inspect", end + DAY)
    assert (
        alerts.human(db, row["id"], "ack", row["revision"], "acknowledge", "Inspect", end + DAY)
        == ack
    )
    assert episode(db)["state"] == "open"
    alerts.human(
        db,
        row["id"],
        "suppress",
        ack["revision"],
        "suppress",
        "Review pending",
        end + DAY,
        end + 2 * DAY,
    )
    alerts.observe(db, "x", "feature", end + 2 * DAY, 2, "high")
    alerts.expire(db, end + 2 * DAY)
    assert episode(db)["suppression"] is None
    alerts.observe(db, "x", "feature", end + 3 * DAY, 2, "high2")
    assert episode(db)["severity"] == 2
    alerts.observe(db, "x", "feature", end + 4 * DAY, None, "missing")
    alerts.observe(db, "x", "feature", end + 5 * DAY, 0, "healthy")
    assert episode(db)["state"] == "open"
    # Revised old evidence cannot advance a healthy streak.
    alerts.observe(db, "x", "feature", end + 5 * DAY, 0, "revision", primary=False)
    alerts.observe(db, "x", "feature", end + 6 * DAY, 0, "healthy2")
    assert episode(db)["state"] == "resolved"
    old = episode(db)["id"]
    alerts.observe(db, "x", "feature", end + 7 * DAY, 2, "again")
    assert episode(db)["parent"] == old and episode(db)["acknowledgement"] is None
    reopened = Store(db.path)
    initialize(reopened)
    assert reopened.db.execute("SELECT count(*) FROM transitions").fetchone()[0] >= 10
    reopened.close()
    with pytest.raises(ValueError):
        alerts.human(db, old, "bad", 0, "suppress", "reason", end, end + 8 * DAY)
    with pytest.raises(AppError):
        alerts.human(db, old, "ack", 0, "acknowledge", "changed", end)


def test_delivery_three_cohorts_and_resource_requires_verified_resume(db):
    for i in range(3):
        alerts.observe(db, "delivery", "delivery", i * HOUR, 1, str(i))
    assert episode(db)["severity"] == 2
    for i in (3, 4):
        alerts.observe(db, "delivery", "delivery", i * HOUR, 0, str(i))
    assert episode(db)["state"] == "resolved"

    alerts.observe(db, "resource", "resource", 0, 2, "breach")
    alerts.observe(db, "resource", "resource", DAY, 0, "healthy")
    assert episode(db)["state"] == "open"
    alerts.observe(
        db, "resource", "resource", 2 * DAY, 0, "explicit resume", verified_recovery=True
    )
    assert episode(db)["state"] == "resolved"


def test_restore_preserves_condition_namespace_and_quiescent_reservation(tmp_path):
    from flowcast_app.operations.events import digest
    from flowcast_app.operations.state import Workspace

    with Workspace(tmp_path) as host:
        store = host.create(config(), {})
        initialize(store)
        store.change("paused")
        host.activate(store.info()["run"])
        original = store.logical_run
        key = digest("monitor-condition-v1", [original, "feature"])
        alerts.observe(store, key, "feature", 0, 2, "first")
        backup = (host.root / "backup.sqlite").resolve()
        store.backup(backup)
        store.close()
        restored = host.restore(backup)
        assert restored.logical_run == original and restored.info()["run"] != original
        assert host.db.execute("SELECT run FROM active").fetchone()[0] == restored.info()["run"]
        alerts.observe(
            restored,
            digest("monitor-condition-v1", [restored.logical_run, "feature"]),
            "feature",
            DAY,
            2,
            "second",
        )
        assert restored.db.execute("SELECT count(*) FROM episodes").fetchone()[0] == 1
        assert restored.db.execute("SELECT state FROM episodes").fetchone()[0] == "open"
        restored.close()


def test_distribution_reference_activation_support_revisions_and_frozen_final(db):
    monitor = object.__new__(Monitor)
    end = instant("2026-02-16T00Z")
    times = pd.date_range(stamp(end - 7 * DAY), periods=168, freq="h")
    reference = np.zeros((263, 168, 12), dtype=int)
    reference[:, :, 1] = 2
    current = np.zeros_like(reference)
    current[:, :, 2] = 1
    definition = {
        "bins": [{"kind": "constant", "edges": [0]} for _ in range(263)],
        "counts": reference.tolist(),
    }
    ref = {"feature_activation": end + 1, "prediction_activation": end + 1, "identity": "reference"}
    args = (
        db,
        end,
        end,
        "feature",
        "lag_origin_0",
        "ML03",
        1,
        {"all": list(range(10))},
        definition,
        current,
        times,
        ref,
        True,
    )
    monitor.distributions(*args)
    assert (
        db.db.execute("SELECT reason FROM monitor_evidence").fetchone()[0] == "reference_not_active"
    )
    ref["feature_activation"] = end
    monitor.distributions(*args)
    assert (
        db.db.execute("SELECT reason FROM monitor_evidence ORDER BY seq DESC").fetchone()[0] is None
    )
    assert db.db.execute("SELECT count(*) FROM episodes").fetchone()[0] == 0
    monitor.distributions(db, end, end + 7 * DAY, *args[3:-1], False)
    count = db.db.execute("SELECT count(*) FROM monitor_evidence").fetchone()[0]
    monitor.distributions(db, end, end + 8 * DAY, *args[3:-1], False)
    assert db.db.execute("SELECT count(*) FROM monitor_evidence").fetchone()[0] == count


def test_real_monitor_capture_prediction_error_and_uncertainty_support(tmp_path):
    import json
    from types import SimpleNamespace

    from flowcast_app.config import Settings
    from flowcast_app.operations import evaluation, forecasting
    from flowcast_app.operations.statistics import SENTINELS
    from test_operational_events import observation
    from test_operational_forecasting import Engine, geography, seed
    from test_operational_state import delivery

    end = instant("2026-02-16T00Z")
    cfg = replace(config(horizons=(1, 3), uncertainty=True), start=end - 8 * DAY, end=end + DAY)
    store = Store(tmp_path / "run.sqlite", cfg, {}, "monitor-fixture")
    forecasting.initialize(store)
    evaluation.initialize(store)
    initialize(store)
    definitions = {
        "bins": [{"kind": "constant", "edges": [7]} for _ in range(263)],
        "counts": np.tile(np.array([0, 2, 0, 0] + [0] * 8), (263, 168, 1)).tolist(),
    }
    reference = {
        "identity": "synthetic-reference",
        "feature_activation": cfg.start,
        "prediction_activation": cfg.start,
        "cohorts": {"all": list(range(263))},
        "distributions": {},
        "errors": {},
        "coverage": None,
    }
    for h in cfg.horizons:
        for sentinel in SENTINELS:
            reference["distributions"][f"feature/{sentinel}/{h}"] = definitions
        for model in ("ML03", "B05"):
            reference["distributions"][f"prediction/{model}/{h}"] = definitions
            reference["errors"][f"{model}/{h}"] = {
                "count": np.full((263, 168), 2).tolist(),
                "sum": np.full((263, 168), 2).tolist(),
            }
    reference["coverage"] = {
        "count": np.full((263, 168), 2).tolist(),
        "sum": np.full((263, 168), 1.6).tolist(),
    }
    path = tmp_path / "statistics.npz"
    np.savez(path, scales=np.ones(263))
    services = SimpleNamespace(
        settings=Settings(workspace=tmp_path, temp_relative="spill"),
        catalog=SimpleNamespace(verify=lambda key: path),
    )
    monitor = Monitor(services)
    monitor.references[cfg.version] = reference

    class Quantiles(Engine):
        def compute(self, *args):
            data, meta = super().compute(*args)
            for p in data["points"]:
                p["clipped"] = None
            for p in data["uncertainty"]:
                p.update(quantiles={"raw": [8, 7, 9], "final": [7, 8, 9]}, interval_available=True)
            return data, meta

    for origin in [end - 3 * HOUR, end - 2 * HOUR]:
        o = observation(stamp(origin))
        if not store.db.execute("SELECT 1 FROM expected WHERE source=?", [o.source_id]).fetchone():
            seed(store, o)
        sid, panel = forecasting.seal(store, origin, geography())
        forecasting.execute(store, Quantiles(), sid, panel)
        monitor.capture(store, origin, panel, sid)
        monitor.capture(store, origin, panel, sid)
        truth = observation(stamp(origin + HOUR), count=8)
        if not store.db.execute(
            "SELECT 1 FROM expected WHERE source=?", [truth.source_id]
        ).fetchone():
            store.prepare(truth, [delivery(truth)])
        store.receive(origin + 2 * HOUR)
    evaluation.match(store, end)
    monitor.evaluate(store, end, end, primary=True)
    rows = [json.loads(r[0]) for r in store.db.execute("SELECT payload FROM monitor_evidence")]
    assert rows and all(r["level"] is None for r in rows)
    assert all(r["reason"] == "insufficient_support" for r in rows)
    prediction = next(r for r in rows if r["query"]["family"] == "prediction")
    assert (
        prediction["rates"]["clipped"] is None and prediction["clipping_metadata_unavailable"] > 0
    )
    error = next(r for r in rows if r["query"]["family"] == "error" and r["metrics"])
    assert {r["scoring"] for r in error["metrics"]} == {
        "final_own",
        "final_common",
        "native_own",
        "native_common",
    }
    coverage = next(r for r in rows if r["query"]["family"] == "coverage")
    assert len({c["support_id"] for c in coverage["crossing_populations"]}) == 2
    assert coverage["mean_width"] == 2
    count = len(rows)
    monitor.evaluate(store, end, end, primary=True)
    assert store.db.execute("SELECT count(*) FROM monitor_evidence").fetchone()[0] == count
    store.close()
