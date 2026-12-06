"""Bounded Checkpoint C integration on the new two-origin storage-parity run."""

import json
from pathlib import Path
from time import perf_counter

import numpy as np
from flowcast_app.config import Settings
from flowcast_app.operations import evaluation, forecasting, health, monitoring
from flowcast_app.operations.monitoring import Monitor
from flowcast_app.operations.resources import Budgets
from flowcast_app.operations.state import Store
from flowcast_app.service import Services


def main():
    root = Path.cwd()
    services = Services(Settings(temp_relative="data/tmp/phase06c-spill"))
    store = Store(root / "data/operations/phase06/4bd843c8672142c9a3f9befc4b71b5ed/run.sqlite")
    if store.read_only:
        raise ValueError("Never mutate accepted B evidence")
    budgets = Budgets(services.operations_workspace.root, root / "data/tmp/phase06c-spill", root)
    budgets.start()
    started = perf_counter()
    before = store.path.stat().st_size
    try:
        evaluation.initialize(store)
        monitoring.initialize(store)
        health.initialize(store)
        monitor = Monitor(services)
        original = [
            tuple(row) for row in store.db.execute("SELECT id,result_hash FROM jobs ORDER BY id")
        ]
        baseline = store.db.execute(
            "SELECT payload,cutoff FROM windows WHERE end=? AND final=1", [store.config.end]
        ).fetchone()
        baseline_payload = json.loads(baseline["payload"])
        with services.resources.admit(heavy=True):
            for row in store.db.execute("SELECT origin FROM snapshots ORDER BY origin").fetchall():
                sid, panel = forecasting.seal(store, row[0], services.observations.geography)
                monitor.capture(store, row[0], panel, sid)
            monitor.evaluate(store, store.config.end, store.info()["clock"], primary=False)
            with np.load(
                services.catalog.verify("statistics-" + store.config.version), allow_pickle=False
            ) as data:
                scales = data["scales"].copy()
            scores = evaluation.metrics(
                store, store.config.start, store.config.end, baseline["cutoff"], scales
            )
            assert scores["point_metrics"] == baseline_payload["point_metrics"]
            assert scores["uncertainty_metrics"] == baseline_payload["uncertainty_metrics"]
        assert original == [
            tuple(row) for row in store.db.execute("SELECT id,result_hash FROM jobs ORDER BY id")
        ]
        store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        result = {
            "run": store.info()["run"],
            "wall_seconds": perf_counter() - started,
            "database_before": before,
            "database_after": store.path.stat().st_size,
            "input_rows": store.db.execute("SELECT count(*) FROM monitor_inputs").fetchone()[0],
            "evidence_rows": store.db.execute("SELECT count(*) FROM monitor_evidence").fetchone()[
                0
            ],
            "reasons": dict(
                store.db.execute("SELECT reason,count(*) FROM monitor_evidence GROUP BY reason")
            ),
            "final_rows": store.db.execute(
                "SELECT count(*) FROM monitor_evidence WHERE final=1"
            ).fetchone()[0],
            "point_metric_rows_identical": len(scores["point_metrics"]),
            "uncertainty_metric_rows_identical": len(scores["uncertainty_metrics"]),
            "prediction_jobs_unchanged": True,
            "resources": budgets.close(),
        }
        path = root / "data/processed/phase06c-verification-v1/monitor-small-integration.json"
        with path.open("x", encoding="utf-8") as file:
            json.dump(result, file, indent=2)
        print(json.dumps(result), flush=True)
    finally:
        budgets.close()
        store.close()
        services.close()


if __name__ == "__main__":
    main()
