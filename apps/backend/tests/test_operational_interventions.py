import json
from dataclasses import replace
from types import SimpleNamespace

import pytest
from flowcast_app.operations import interventions
from flowcast_app.operations.contracts import RunCreate
from flowcast_app.operations.events import DAY, HOUR, deliveries, instant
from flowcast_app.operations.state import Store
from test_operational_events import config, observation


def test_process_exit_hooks_are_not_http_run_options():
    with pytest.raises(ValueError):
        RunCreate(
            creation_id="synthetic",
            start_utc="2026-02-09T05:00:00Z",
            end_utc="2026-02-16T05:00:00Z",
            scenario="crash_before_ingestion",
        )


@pytest.mark.parametrize(
    "zone,delay", [(1, 25 * HOUR), (161, 7 * DAY), (263, 7 * DAY + 1_000_000), (2, 0)]
)
def test_frozen_late_truth_offsets_preserve_canonical_payload(zone, delay):
    o = observation("2026-02-10T05:00:00Z", zone=zone)
    cfg = config("late_truth")
    ds = deliveries(o, cfg)
    assert len(ds) == 1 and ds[0].arrival == o.start + HOUR + delay
    assert ds[0].observation == o and ds[0].expected_checksum == o.checksum
    assert cfg.scenario_id != config().scenario_id


@pytest.mark.parametrize("stage", interventions.CRASH_STAGES)
def test_owned_crash_hook_is_boundary_specific_and_never_repeats(tmp_path, monkeypatch, stage):
    db = Store(tmp_path / "run.sqlite", config("crash_" + stage), {}, "synthetic_fixture")
    calls = []
    budgets = SimpleNamespace(close=lambda: {"synthetic_fixture": True})

    def exit_worker(code):
        raise SystemExit(code)  # Intercepted unit fixture; no real crash claimed.

    monkeypatch.setattr(interventions.os, "_exit", exit_worker)
    fault = interventions.crash_hook(db, budgets, stage, calls.append)
    fault(stage)
    assert not calls
    db.checkpoint(interventions.CRASH_BOUNDARY, 0)
    fault("unrelated")
    with pytest.raises(SystemExit) as exc:
        fault(stage)
    assert exc.value.code == 73 and len(calls) == 1
    assert calls[0]["stage"] == stage and calls[0]["checkpoint_phase"] == 0
    marker = json.loads((tmp_path / ("crash-" + stage + ".json")).read_text())
    assert marker["resources_before_exit"] == {"synthetic_fixture": True}
    fault(stage)
    assert len(calls) == 1
    assert db.db.execute("SELECT count(*) FROM injections").fetchone()[0] == 1
    db.change("paused")
    backup = (tmp_path / "backup.sqlite").resolve()
    db.backup(backup)
    (tmp_path / ("crash-" + stage + ".json")).unlink()
    restored = Store(backup)
    interventions.crash_hook(restored, budgets, stage, calls.append)(stage)
    assert len(calls) == 1  # Durable SQLite marker survives without the external JSON.
    restored.close()
    with pytest.raises(ValueError):
        interventions.crash_hook(db, budgets, "arbitrary", calls.append)
    db.close()


def test_ml03_fault_preserves_independent_b05_and_other_jobs(tmp_path, monkeypatch):
    cfg = config("inference")
    db = Store(tmp_path / "run.sqlite", cfg, {}, "synthetic_fixture")
    b05 = [
        {
            "model_id": "B05",
            "zone_id": z,
            "prediction": float(z),
            "native_prediction": float(z),
            "classification": "synthetic_fixture",
        }
        for z in range(1, 264)
    ]

    class StatisticalAdapter:
        def __init__(self, *args):
            pass

        def compute(self, request):
            assert request.model_ids == ["B05"] and request.horizons == [3]
            assert not request.include_uncertainty
            return {"points": b05.copy(), "uncertainty": []}, {}

    monkeypatch.setattr(interventions, "Forecasts", StatisticalAdapter)
    delegated = []

    def normal(*args):
        delegated.append(args)
        return {"synthetic_fixture": "unaffected job"}, {}

    engine = SimpleNamespace(
        geography=None, services=SimpleNamespace(catalog=None, registry=None), compute=normal
    )
    adapter = interventions.InferenceFault(engine, db)
    data, metadata = adapter.compute(cfg, instant("2026-02-10T04Z"), 3, None, "snapshot")
    assert not delegated and metadata["exception_type"] == "RuntimeError"
    assert [r for r in data["points"] if r["model_id"] == "B05"] == b05
    failed = [r for r in data["points"] if r["model_id"] == "ML03"]
    assert len(failed) == 263 and all(r["prediction_status"] == "failed" for r in failed)
    assert all(r["prediction"] is None and not r["fallback_used"] for r in failed)
    for current in (replace(cfg, scenario="none"), cfg):
        adapter.compute(current, instant("2026-02-10T03Z"), 3, None, "snapshot")
    adapter.compute(cfg, instant("2026-02-10T04Z"), 1, None, "snapshot")
    assert len(delegated) == 3
    db.close()
