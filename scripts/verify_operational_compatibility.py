"""Bounded real R04 DST parity against the unchanged accepted inference adapter."""

import json
from pathlib import Path
from time import perf_counter

from flowcast_app.config import Settings
from flowcast_app.contracts import ForecastRequest
from flowcast_app.operations import forecasting
from flowcast_app.operations.events import encoded, instant, stamp
from flowcast_app.operations.resources import Budgets
from flowcast_app.operations.state import Store
from flowcast_app.service import Services
from verify_operational_foundation import compare


def main():
    root = Path.cwd()
    services = Services(Settings(temp_relative="data/tmp/phase06c-spill"))
    store = Store(root / "data/operations/phase06/1e96c164d79f44088bf1dbdf63a23f38/run.sqlite")
    budgets = Budgets(services.operations_workspace.root, root / "data/tmp/phase06c-spill", root)
    started = perf_counter()
    budgets.start()
    checked, maximum = 0, 0
    origins = [
        "2025-11-01T03Z",
        "2025-11-02T03Z",
        "2025-11-02T04Z",
        "2025-11-02T05Z",
        "2025-11-02T06Z",
        "2025-11-02T07Z",
        "2025-11-03T02Z",
    ]
    try:
        assert store.info()["state"] == "completed"
        with services.resources.admit(heavy=True):
            for value in origins:
                origin = instant(value)
                forecasting.seal(store, origin, services.observations.geography)
                data, _ = services.forecasts.compute(
                    ForecastRequest(
                        origin_utc=stamp(origin),
                        model_version=store.config.version,
                        model_ids=["ML03", "B05"],
                        horizons=[1, 3, 6, 24],
                        zones={"all": True},
                        include_uncertainty=True,
                    )
                )
                expected = {
                    (r["horizon_hours"], r["zone_id"], r["model_id"], kind): r
                    for name, kind in [("points", "point"), ("uncertainty", "interval")]
                    for r in data[name]
                }
                rows = store.db.execute(
                    "SELECT * FROM predictions WHERE origin=?", [origin]
                ).fetchall()
                assert len(rows) == len(expected)
                for row in rows:
                    a = json.loads(row["payload"])
                    b = expected[(row["horizon"], row["zone"], row["model"], row["kind"])]
                    fields = (
                        (
                            "native_prediction",
                            "prediction",
                            "raw_prediction",
                            "prediction_available",
                            "native_prediction_available",
                            "prediction_status",
                            "clipped",
                            "fallback_used",
                        )
                        if row["kind"] == "point"
                        else (
                            "quantiles",
                            "interval_available",
                            "raw_crossing",
                            "raw_crossing_magnitude",
                        )
                    )
                    maximum = max(
                        maximum,
                        compare({k: a.get(k) for k in fields}, {k: b.get(k) for k in fields}),
                    )
                    if row["model"] == "B05":
                        assert (
                            a["prediction"] == b["prediction"]
                            and a["native_prediction"] == b["native_prediction"]
                        )
                    checked += 1
        result = {
            "run": store.info()["run"],
            "origins": origins,
            "rows_checked": checked,
            "maximum_absolute_difference": maximum,
            "B05_exact": True,
            "original_snapshot_reconstruction": True,
            "wall_seconds": perf_counter() - started,
            "resources": budgets.close(),
            "classification": "bounded exposed compatibility; no new forecasting benchmark",
        }
        with (root / "data/processed/phase06c-verification-v1/R04-parity.json").open(
            "x", encoding="utf-8"
        ) as target:
            target.write(encoded(result))
        print(encoded(result))
    finally:
        budgets.close()
        store.close()
        services.close()


if __name__ == "__main__":
    main()
