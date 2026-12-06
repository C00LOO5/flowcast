"""Frozen F07/F09a-b synthetic controls; no estimator or resource exhaustion."""

import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from flowcast_app.errors import AppError
from flowcast_app.forecast import now
from flowcast_app.operations import alerts, forecasting, health, resources
from flowcast_app.operations.events import HOUR, Configuration, encoded, instant
from flowcast_app.operations.limits import selected
from flowcast_app.operations.state import Store, Workspace


def main():
    root = Path("data/processed/phase06c-verification-v1") / ("synthetic-controls-" + uuid4().hex)
    root.mkdir()
    config = Configuration(instant("2026-02-09T05Z"), instant("2026-02-16T05Z"), seed=6004)
    boundary = instant("2026-02-10T05Z")
    results = {
        "classification": "synthetic_fixture; controls/health only; no estimator output",
        "actual_at_utc": now(),
    }
    with Workspace(root.resolve()) as host:
        store = host.create(config, {"classification": "synthetic_fixture:F07"})
        store.checkpoint(boundary, 7)
        store.change("paused")
        store.command("start", store.info()["revision"], "start")
        revision = store.info()["revision"]
        first = store.command("pause-twice", revision, "pause")
        second = store.command("pause-twice", revision, "pause")
        assert first == second and store.info()["revision"] == revision + 1
        conflicts = []
        for identity, rev, action in [
            ("pause-twice", revision, "stop"),
            ("stale", revision, "pause"),
        ]:
            try:
                store.command(identity, rev, action)
                raise AssertionError("Expected command conflict")
            except AppError as exc:
                assert exc.status == 409
                conflicts.append(exc.code)
        store.change("stopped", "synthetic fixture ended without forecasting")
        store.close()
        candidates = []
        for _ in range(2):
            candidate = host.create(config, {"classification": "synthetic_fixture:F07-race"})
            candidate.change("paused")
            candidates.append(candidate.info()["run"])
            candidate.close()
        barrier = threading.Barrier(2)

        def compete(run):
            db = Store(host.root / run / "run.sqlite")
            try:
                barrier.wait(timeout=5)
                host.activate(run)
                db.command("race", db.info()["revision"], "resume")
                return "running"
            except AppError as exc:
                assert exc.status == 409
                return exc.code
            finally:
                db.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            race = list(pool.map(compete, candidates))
        assert sorted(race) == ["active_run_conflict", "running"]
        try:
            Workspace(root.resolve())
            raise AssertionError("Expected headless/HTTP host ownership conflict")
        except AppError as exc:
            assert exc.code == "workspace_owned"
        for run in candidates:
            db = Store(host.root / run / "run.sqlite")
            db.change("stopped", "synthetic control fixture complete")
            db.close()
        results["F07"] = {
            "boundary": boundary,
            "duplicate_result_equal": first == second,
            "conflicts": conflicts,
            "race": race,
            "host_ownership": "workspace_owned",
            "forecast_jobs": 0,
        }

    store = Store(
        root / "health.sqlite",
        config,
        {"classification": "synthetic_fixture:F09"},
        "synthetic_fixture",
    )
    try:
        health.initialize(store)
        forecasting.initialize(store)
        store.db.execute(
            "INSERT INTO snapshots VALUES('synthetic',?,?,?,?)",
            [boundary - HOUR, 0, "synthetic-no-features", "{}"],
        )
        store.db.execute(
            "INSERT INTO jobs VALUES('synthetic61','synthetic',1,'completed',NULL,?)",
            [
                encoded(
                    {
                        "operational_compute_seconds": 61,
                        "classification": "synthetic_fixture; injected duration, not elapsed",
                    }
                )
            ],
        )
        health.boundary(store, boundary)
        episode = dict(
            store.db.execute("SELECT * FROM episodes WHERE family='inference'").fetchone()
        )
        assert episode["state"] == "open" and episode["severity"] == 2
        assert store.db.execute("SELECT state FROM jobs").fetchone()[0] == "completed"
        results["F09a"] = {
            "reported_duration_seconds": 61,
            "actual_sleep_seconds": 0,
            "alert_state": episode["state"],
            "job_state": "completed",
            "interpretation": "Soft-budget reporting after completion, no cancellation",
        }
        budgets = resources.Budgets(root, root / "spill")
        budgets.storage = selected(config)
        checks = []
        for rss, available, free, expected in [
            (7 * 1024**3, 8 * 1024**3, 40 * 1024**3, "memory"),
            (512 * 1024**2, 2 * 1024**3, 40 * 1024**3, "available_memory"),
            (512 * 1024**2, 8 * 1024**3, 19 * 1024**3, "disk"),
        ]:
            with (
                patch.object(resources, "process_rss", return_value=rss),
                patch.object(resources, "system_memory", return_value=available),
                patch.object(
                    resources.shutil, "disk_usage", return_value=SimpleNamespace(free=free)
                ),
            ):
                try:
                    budgets.check(resume=True)
                    raise AssertionError("Expected synthetic resource rejection")
                except RuntimeError as exc:
                    checks.append(
                        {
                            "case": expected,
                            "rss": rss,
                            "available": available,
                            "free": free,
                            "result": str(exc),
                        }
                    )
        alerts.observe(store, "resource", "resource", boundary, 2, "synthetic sampler breach")
        alerts.observe(
            store, "resource", "resource", boundary + HOUR, 0, "ordinary healthy observation"
        )
        assert (
            store.db.execute("SELECT state FROM episodes WHERE key='resource'").fetchone()[0]
            == "open"
        )
        with (
            patch.object(resources, "process_rss", return_value=512 * 1024**2),
            patch.object(resources, "system_memory", return_value=8 * 1024**3),
            patch.object(
                resources.shutil, "disk_usage", return_value=SimpleNamespace(free=40 * 1024**3)
            ),
        ):
            budgets.check(resume=True)
        alerts.observe(
            store,
            "resource",
            "resource",
            boundary + 2 * HOUR,
            0,
            "explicit verified resume",
            verified_recovery=True,
        )
        assert (
            store.db.execute("SELECT state FROM episodes WHERE key='resource'").fetchone()[0]
            == "resolved"
        )
        results["F09b"] = {
            "checks": checks,
            "resource_alert_requires_verified_recovery": True,
            "real_resource_exhaustion": False,
        }
        store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        store.close()
    (root / "results.json").write_text(encoded(results), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
