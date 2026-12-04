"""Frozen operator-only interventions; successful values use accepted inference."""

import json
import os

from flowcast_app.contracts import ForecastRequest
from flowcast_app.forecast import Forecasts, now
from flowcast_app.operations.events import instant, stamp
from flowcast_app.operations.forecasting import History, failed_result
from flowcast_app.operations.state import transaction

CRASH_BOUNDARY = instant("2026-02-10T05Z")
CRASH_STAGES = ("before_ingestion", "after_ingestion", "before_publish", "after_publish")


def crash_hook(store, budgets, selected, report):
    """Exit only this explicitly launched worker after fsynced pre-crash evidence."""
    if selected not in CRASH_STAGES:
        raise ValueError("Frozen F06 crash stage required")
    store.db.execute(
        "CREATE TABLE IF NOT EXISTS injections(stage TEXT PRIMARY KEY,payload TEXT NOT NULL)"
    )
    marker = store.path.parent / ("crash-" + selected + ".json")

    def fault(stage):
        if stage != selected or store.info()["clock"] != CRASH_BOUNDARY:
            return
        if store.db.execute("SELECT 1 FROM injections WHERE stage=?", [stage]).fetchone():
            return
        evidence = {
            "schema": "phase06-fault-injections-v1",
            "run": store.info()["run"],
            "stage": stage,
            "pid": os.getpid(),
            "actual_at_utc": now(),
            "simulated_boundary": CRASH_BOUNDARY,
            "checkpoint_phase": store.info()["phase"],
            "resources_before_exit": budgets.close(),
            "planned_exit_code": 73,
            "classification": "owned-worker pre-exit capture; confirm exit73 separately",
        }
        with transaction(store.db):
            store.db.execute(
                "INSERT INTO injections VALUES(?,?)",
                [stage, json.dumps(evidence, sort_keys=True, allow_nan=False)],
            )
        with marker.open("x", encoding="utf-8") as target:
            json.dump(evidence, target, sort_keys=True, allow_nan=False)
            target.flush()
            os.fsync(target.fileno())
        report(evidence)
        os._exit(73)

    return fault


class InferenceFault:
    def __init__(self, engine, store):
        self.engine, self.store = engine, store
        self.geography = engine.geography

    def compute(self, config, origin, horizon, panel, snapshot):
        if config.scenario != "inference" or origin != instant("2026-02-10T04Z") or horizon != 3:
            return self.engine.compute(config, origin, horizon, panel, snapshot)
        started = now()
        try:
            raise RuntimeError("Frozen F08 ML03 h3 exception before estimator output")
        except RuntimeError as exc:
            # B05 is independently computed by the same frozen statistical adapter.
            service = Forecasts(
                self.engine.services.catalog,
                self.engine.services.registry,
                History(panel, origin, snapshot),
            )
            request = ForecastRequest(
                origin_utc=stamp(origin),
                model_version=config.version,
                model_ids=["B05"],
                horizons=[horizon],
                zones={"all": True},
                include_uncertainty=False,
            )
            data, meta = service.compute(request)
            failed = failed_result(self.store, {"origin": origin, "horizon": horizon})
            data["points"] = [r for r in failed["points"] if r["model_id"] == "ML03"] + data[
                "points"
            ]
            meta.update(
                computation_started_at_utc=started,
                computation_completed_at_utc=now(),
                exception_type=type(exc).__name__,
                scenario="F08",
                diagnostic_message=str(exc),
                injected_model="ML03",
                injected_horizon=3,
            )
            return data, meta
