import json

import numpy as np
import pytest
from flowcast_app.operations import evaluation, forecasting
from flowcast_app.operations.events import DAY, HOUR
from flowcast_app.operations.state import Store
from test_operational_events import config, observation
from test_operational_forecasting import Engine, geography, seed
from test_operational_state import delivery


@pytest.fixture
def scored(tmp_path):
    db = Store(tmp_path / "run.sqlite", config(horizons=(1,), uncertainty=False), {}, "test")
    forecasting.initialize(db)
    evaluation.initialize(db)
    o = observation()
    seed(db, o)
    sid, panel = forecasting.seal(db, o.start, geography())
    forecasting.execute(db, Engine(), sid, panel)
    yield db, o
    db.close()


def test_delayed_scoring_hand_calculated_support_and_revisions(scored):
    db, o = scored
    start = o.start + HOUR
    end = start + HOUR
    early = evaluation.window(db, start, end, end, np.ones(263))
    values = json.loads(early["payload"])
    assert values["counts"] == {"pending": 526}
    assert all(r["value"] is None for r in values["point_metrics"])
    outcome = observation("2026-02-10T13:00:00Z", count=5)
    d = delivery(outcome, 25 * HOUR)
    db.prepare(outcome, [d])
    db.receive(d.arrival)
    late = evaluation.window(db, start, end, d.arrival, np.ones(263))
    assert late["revision"] == 1
    values = json.loads(late["payload"])
    mae = [
        r for r in values["point_metrics"] if r["metric"] == "mae" and r["aggregation"] == "pooled"
    ]
    assert len(mae) == 8 and all(r["value"] == 2 and r["sample_count"] == 1 for r in mae)
    bias = [
        r
        for r in values["point_metrics"]
        if r["metric"] == "mean_signed_error" and r["aggregation"] == "pooled"
    ]
    assert all(r["value"] == 2 for r in bias)
    assert evaluation.window(db, start, end, d.arrival + 1, np.ones(263))["revision"] == 1
    final = evaluation.window(db, start, end, end + 7 * DAY, np.ones(263))
    assert final["final"] and final["revision"] == 2
    assert evaluation.window(db, start, end, end + 8 * DAY, np.ones(263)) == final
    assert db.db.execute("SELECT count(*) FROM outcomes").fetchone()[0] == 526
    with pytest.raises(ValueError):
        evaluation.window(db, end, start, end, np.ones(263))
    with pytest.raises(ValueError):
        evaluation.window(db, start, end, start, np.ones(263))


def test_matching_cursor_never_skips_an_interrupted_final_batch(scored, monkeypatch):
    db, o = scored
    original = evaluation._save_matches

    def interrupted(*args):
        raise RuntimeError("interrupted final association batch")

    monkeypatch.setattr(evaluation, "_save_matches", interrupted)
    with pytest.raises(RuntimeError):
        evaluation.match(db, o.start + 2 * HOUR)
    assert db.db.execute("SELECT high FROM matching_cursor").fetchone()[0] == 0
    monkeypatch.setattr(evaluation, "_save_matches", original)
    evaluation.match(db, o.start + 2 * HOUR)
    assert db.db.execute("SELECT count(*) FROM outcomes").fetchone()[0] == 526
    assert db.db.execute("SELECT high FROM matching_cursor").fetchone()[0] == 526
    evaluation.match(db, o.start + 2 * HOUR)
    assert db.db.execute("SELECT count(*) FROM outcomes").fetchone()[0] == 526


@pytest.mark.parametrize(
    "delay,expected", [(7 * DAY, "matched_late"), (7 * DAY + 1, "beyond_deadline_unscored")]
)
def test_exact_outcome_deadline_and_pending_never_zero(scored, delay, expected):
    db, o = scored
    out = observation("2026-02-10T13:00:00Z", count=0)
    d = delivery(out, delay)
    db.prepare(out, [d])
    db.receive(d.arrival)
    evaluation.match(db, d.arrival)
    row = db.db.execute("SELECT * FROM outcomes WHERE status=? LIMIT 1", [expected]).fetchone()
    assert row and row["actual"] == (0 if expected == "matched_late" else None)
    assert row["available"] == (expected == "matched_late")
    assert (
        db.db.execute("SELECT count(*) FROM outcomes WHERE status='missing_final'").fetchone()[0]
        == 524
    )


def test_uncertainty_crossing_populations_and_undefined_metrics(scored):
    db, o = scored
    # Add an independently identified synthetic U01 triple, including one unavailable target.
    job = db.db.execute("SELECT id FROM jobs").fetchone()[0]
    for zone, raw in [(161, [9, 5, 1]), (1, [1, 2, 3])]:
        db.db.execute(
            "INSERT INTO predictions VALUES(?,?,?,?,?,?,?,?,?)",
            [
                f"interval-{zone}",
                job,
                o.start,
                o.start + HOUR,
                1,
                zone,
                "U01",
                "interval",
                json.dumps({"quantiles": {"raw": raw}}),
            ],
        )
    outcome = observation("2026-02-10T13:00:00Z", count=5)
    d = delivery(outcome)
    db.prepare(outcome, [d])
    db.receive(d.arrival)
    result = evaluation.metrics(db, o.start + HOUR, o.start + 2 * HOUR, d.arrival, np.zeros(263))
    crossing = {
        r["population"]: r
        for r in result["uncertainty_metrics"]
        if r["aggregation"] == "pooled_crossing"
    }
    assert crossing["all_finite"]["sample_count"] == 2
    assert crossing["available_target"]["sample_count"] == 1
    assert crossing["all_finite"]["crossing_rate"] == 0.5
    assert crossing["available_target"]["crossing_rate"] == 1
    pooled = next(r for r in result["uncertainty_metrics"] if r["aggregation"] == "pooled")
    assert pooled["coverage"] == 1 and pooled["mean_width"] == 8
    assert pooled["final_pinball_q10"] == pytest.approx(0.4)
    assert any(r["undefined_reason"] == "undefined_training_scale" for r in result["point_metrics"])


def test_source_unavailable_rejection_outside_period(scored):
    from dataclasses import replace

    db, o = scored
    out = replace(observation("2026-02-10T13:00:00Z"), coverage=False, available=False, count=None)
    d = delivery(out)
    db.prepare(out, [d])
    db.receive(d.arrival)
    bad = observation("2026-02-10T13:00:00Z", zone=1)
    db.prepare(bad, [replace(delivery(bad), observation=replace(bad, count=-1))])
    db.receive(d.arrival)
    evaluation.match(db, d.arrival)
    statuses = dict(db.db.execute("SELECT status,count(*) FROM outcomes GROUP BY status"))
    assert statuses["source_unavailable"] == 2 and statuses["rejected_only_pending"] == 2
    db.db.execute("UPDATE predictions SET target=?", [db.config.end])
    evaluation.match(db, d.arrival)
    assert (
        db.db.execute("SELECT count(*) FROM outcomes WHERE status='outside_period'").fetchone()[0]
        == 526
    )


def test_native_final_common_own_and_zero_denominators(scored):
    db, o = scored
    outcome = observation("2026-02-10T13:00:00Z", count=0)
    d = delivery(outcome)
    db.prepare(outcome, [d])
    db.receive(d.arrival)
    row = db.db.execute(
        "SELECT id,payload FROM predictions WHERE model='B05' AND zone=161"
    ).fetchone()
    value = json.loads(row["payload"])
    value.update(
        native_prediction=None,
        native_prediction_available=False,
        fallback_used=True,
        fallback_id="B01",
        prediction_status="fallback",
    )
    db.db.execute("UPDATE predictions SET payload=? WHERE id=?", [json.dumps(value), row["id"]])
    result = evaluation.metrics(db, o.start + HOUR, o.start + 2 * HOUR, d.arrival, np.zeros(263))
    pooled = [r for r in result["point_metrics"] if r["aggregation"] == "pooled"]
    assert (
        next(
            r
            for r in pooled
            if r["model_id"] == "ML03"
            and r["scoring_mode"] == "native"
            and r["support"] == "own"
            and r["metric"] == "mae"
        )["sample_count"]
        == 1
    )
    assert all(
        r["sample_count"] == 0
        for r in pooled
        if r["scoring_mode"] == "native" and r["support"] == "common"
    )
    assert all(
        r["undefined_reason"] == "zero_actual_sum"
        for r in pooled
        if r["scoring_mode"] == "final" and r["metric"] == "wape"
    )
    assert all(
        r["value"] == 7 for r in pooled if r["scoring_mode"] == "final" and r["metric"] == "mae"
    )
    assert next(r for r in result["prediction_counts"] if r["model"] == "B05")["fallback"] == 1


def test_soft_read_budget_closes_page_before_failure(scored, monkeypatch):
    db, o = scored
    times = iter([0, 2])
    monkeypatch.setattr(evaluation, "perf_counter", lambda: next(times))
    with pytest.raises(RuntimeError):
        evaluation.match(db, o.start + 2 * HOUR)
    assert db.db.execute("SELECT count(*) FROM outcomes").fetchone()[0] == 0
