"""Bounded retained-artifact R01 parity, batch scoring and original-snapshot checks.

Run with the existing isolated backend Python. No fitting, downloads or source mutation.
Results are operational exposed-history engineering evidence, not a new benchmark.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from flowcast_app.config import Settings
from flowcast_app.contracts import ReplayQuery
from flowcast_app.forecast import clean
from flowcast_app.operations.events import HOUR, instant, stamp
from flowcast_app.operations.forecasting import FrozenForecasts, seal
from flowcast_app.operations.runner import Runner
from flowcast_app.service import Services

from flowcast.forecasting.metrics import summarize


def compare(a, b):
    if isinstance(a, dict):
        assert set(a) == set(b), (a.keys(), b.keys())
        return max((compare(a[k], b[k]) for k in a), default=0)
    if isinstance(a, list):
        assert len(a) == len(b)
        return max((compare(x, y) for x, y in zip(a, b, strict=True)), default=0)
    if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)):
        assert np.isclose(a, b, rtol=1e-6, atol=1e-6), (a, b)
        return abs(a - b)
    assert a == b, (a, b)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    services = Services(Settings(temp_relative="data/tmp/phase06"))
    runner = Runner(services)
    store = services.operations_workspace.open(args.run_id)
    try:
        assert store.info()["state"] == "completed"
        store.validate(full=True)
        assert json.loads(store.info()["anchors"]) == runner.anchors(store.config)
        db = store.db
        cfg = store.config
        assert cfg.start == instant("2026-02-03T05:00:00Z")
        assert cfg.end == instant("2026-02-05T05:00:00Z")
        assert cfg.horizons == (1, 3, 6, 24) and cfg.uncertainty
        result = {
            "run_id": args.run_id,
            "interpretation": "exposed historical operational evaluation",
            "configuration": json.loads(store.info()["config"]),
            "counts": {},
        }
        for table in (
            "expected",
            "deliveries",
            "accepted",
            "snapshots",
            "jobs",
            "predictions",
            "outcomes",
            "windows",
        ):
            result["counts"][table] = db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        assert result["counts"]["expected"] == 189360
        assert result["counts"]["deliveries"] == 189360
        assert result["counts"]["accepted"] == 189360
        assert result["counts"]["snapshots"] == 48
        assert result["counts"]["jobs"] == 192
        assert result["counts"]["predictions"] == 113616
        assert dict(db.execute("SELECT state,count(*) FROM jobs GROUP BY state")) == {
            "completed": 192
        }
        result["outcomes"] = dict(
            db.execute("SELECT status,count(*) FROM outcomes GROUP BY status")
        )
        assert result["outcomes"] == {"matched_on_time": 97836, "outside_period": 15780}
        result["delivery_dispositions"] = dict(
            db.execute("SELECT disposition,count(*) FROM deliveries GROUP BY disposition")
        )
        assert result["delivery_dispositions"] == {"applied": 189360}
        assert db.execute("SELECT sum(overdue) FROM expected").fetchone()[0] == 0
        result["parity"] = {"points": 0, "intervals": 0, "maximum_absolute_difference": 0}
        point_fields = (
            "native_prediction",
            "prediction",
            "raw_prediction",
            "prediction_available",
            "native_prediction_available",
            "fallback_used",
            "fallback_id",
            "prediction_status",
            "clipped",
        )
        interval_fields = (
            "quantiles",
            "lower",
            "upper",
            "interval_available",
            "raw_crossing",
            "raw_crossing_magnitude",
            "nominal_coverage",
            "calibration",
        )
        for first in range(cfg.start - HOUR, cfg.end - HOUR, 8 * HOUR):
            last = min(cfg.end - HOUR, first + 8 * HOUR)
            request = ReplayQuery(
                evidence_id="B-2026",
                origin_start_utc=stamp(first),
                origin_end_utc=stamp(last),
                model_ids="ML03,B05",
                horizons="1,3,6,24",
                all_zones=True,
                include_uncertainty=True,
            )
            with services.resources.admit():
                data, _ = services.evidence.replay(request)
            retained = {}
            for kind, name in [("point", "points"), ("interval", "uncertainty")]:
                for row in data[name]:
                    key = (
                        instant(row["origin_utc"]),
                        row["horizon_hours"],
                        row["zone_id"],
                        row["model_id"],
                        kind,
                    )
                    retained[key] = row
            operational = db.execute(
                "SELECT * FROM predictions WHERE origin>=? AND origin<? ORDER BY id", [first, last]
            ).fetchall()
            assert len(operational) == len(retained)
            for row in operational:
                actual = json.loads(row["payload"])
                expected = retained[
                    (row["origin"], row["horizon"], row["zone"], row["model"], row["kind"])
                ]
                fields = point_fields if row["kind"] == "point" else interval_fields
                if row["model"] == "B05":
                    assert actual["prediction"] == expected["prediction"]
                    assert actual["native_prediction"] == expected["native_prediction"]
                difference = compare(
                    {k: actual.get(k) for k in fields}, {k: expected.get(k) for k in fields}
                )
                result["parity"]["maximum_absolute_difference"] = max(
                    result["parity"]["maximum_absolute_difference"], difference
                )
                result["parity"]["points" if row["kind"] == "point" else "intervals"] += 1
        # Reconstruct the very first issuance after every later observation is present.
        with services.resources.admit(heavy=True):
            sid, panel = seal(store, cfg.start - HOUR, services.observations.geography)
            engine = FrozenForecasts(services)
            reconstructed = 0
            for h in cfg.horizons:
                data, _ = engine.compute(cfg, cfg.start - HOUR, h, panel, sid)
                for kind, name, fields in [
                    ("point", "points", point_fields),
                    ("interval", "uncertainty", interval_fields),
                ]:
                    for row in data[name]:
                        payload = db.execute(
                            "SELECT payload FROM predictions WHERE origin=? AND horizon=? "
                            "AND zone=? "
                            "AND model=? AND kind=?",
                            [cfg.start - HOUR, h, row["zone_id"], row["model_id"], kind],
                        ).fetchone()[0]
                        original = json.loads(payload)
                        compare(
                            {k: row.get(k) for k in fields}, {k: original.get(k) for k in fields}
                        )
                        reconstructed += 1
        result["original_snapshot_reconstruction"] = {
            "rows": reconstructed,
            "snapshot": sid,
            "later_observations_present": True,
            "verification_only_computation": True,
            "prediction_ledger_modified": False,
            "attempts_first_origin": db.execute(
                "SELECT count(*) FROM attempts a JOIN jobs j ON j.id=a.job "
                "JOIN snapshots s ON s.id=j.snapshot WHERE s.origin=?",
                [cfg.start - HOUR],
            ).fetchone()[0],
        }
        final = db.execute(
            "SELECT payload FROM windows WHERE start=? AND end=? AND final=1 "
            "ORDER BY revision DESC LIMIT 1",
            [cfg.start, cfg.end],
        ).fetchone()
        assert final
        final = json.loads(final[0])
        metric_index = {
            (
                x["horizon"],
                x["model_id"],
                x["scoring_mode"],
                x["support"],
                x["metric"],
                x["aggregation"],
                x["zone_id"],
            ): x
            for x in final["point_metrics"]
        }
        scales = runner.scales(cfg.version)
        checked = 0
        for h in cfg.horizons:
            for model in ("ML03", "B05"):
                frame = pd.read_sql_query(
                    "SELECT p.target,p.zone,p.payload,o.actual,o.available FROM predictions p "
                    "JOIN outcomes o ON o.prediction=p.id WHERE p.kind='point' "
                    "AND p.model=? AND p.horizon=? "
                    "AND p.target>=? AND p.target<? ORDER BY p.target,p.zone",
                    db,
                    params=[model, h, cfg.start, cfg.end],
                )
                n = len(frame) // 263
                y = np.array(
                    [
                        v if ok else np.nan
                        for v, ok in zip(frame.actual, frame.available, strict=True)
                    ],
                    dtype=float,
                ).reshape(n, 263)
                for mode, column in [("native", "native_prediction"), ("final", "prediction")]:
                    predicted = np.array(
                        [json.loads(v)[column] for v in frame.payload], dtype=float
                    ).reshape(n, 263)
                    batch = clean(
                        summarize(y, predicted, scales, np.arange(1, 264)).to_dict("records")
                    )
                    for r in batch:
                        selected = metric_index[
                            (h, model, mode, "own", r["metric"], r["aggregation"], r["zone_id"])
                        ]
                        a, b = selected["value"], r["value"]
                        assert (a is None and b is None) or (
                            a is not None
                            and b is not None
                            and np.isclose(a, b, atol=1e-12, rtol=1e-12)
                        )
                        assert selected["sample_count"] == r["sample_count"]
                        checked += 1
        result["batch_metric_agreement"] = {
            "checked_values": checked,
            "atol": 1e-12,
            "rtol": 1e-12,
            "limitation": "Shared accepted metric formulas; hand controls are synthetic tests.",
        }
        crossing = [
            x for x in final["uncertainty_metrics"] if x["aggregation"] == "pooled_crossing"
        ]
        assert len(crossing) == 2 and len({x["support_id"] for x in crossing}) == 2
        result["crossing_populations"] = crossing
        result["cache_after_bounded_reconstruction"] = {
            "resident": len(services.registry.cache),
            "hits": services.registry.hits,
            "misses": services.registry.misses,
        }
        times = [
            json.loads(r[0])["operational_compute_seconds"]
            for r in db.execute("SELECT computation FROM jobs")
        ]
        result["job_latency_seconds"] = {
            "count": len(times),
            "median": float(np.median(times)),
            "p95": float(np.quantile(times, 0.95, method="inverted_cdf")),
            "max": max(times),
            "sum": sum(times),
        }
        target = args.evidence / "r01-verification.json"
        with target.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(result, indent=2))
        print(
            json.dumps({k: v for k, v in result.items() if k not in ("configuration",)}, indent=2)
        )
    finally:
        store.close()
        services.close()


if __name__ == "__main__":
    main()
