"""Read-only bounded operational evidence and normalized scientific comparisons."""

import argparse
import json
import math
import sqlite3
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from flowcast_app.operations.codec import unpack  # noqa: F401 - registers FCJSON decoding
from flowcast_app.operations.events import HOUR, Configuration, digest, instant

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "data/processed/phase06c-resource-constrained-v1"
FIELDS = {
    "point": (
        "native_prediction",
        "prediction",
        "raw_prediction",
        "prediction_available",
        "native_prediction_available",
        "fallback_used",
        "fallback_id",
        "prediction_status",
        "clipped",
    ),
    "interval": (
        "quantiles",
        "lower",
        "upper",
        "interval_available",
        "raw_crossing",
        "raw_crossing_magnitude",
        "nominal_coverage",
        "calibration",
    ),
}


def open_run(run):
    if len(run) != 32 or any(c not in "0123456789abcdef" for c in run):
        raise ValueError("Opaque workspace run identity required")
    p = ROOT / "data/operations/phase06" / run / "run.sqlite"
    wal = Path(str(p) + "-wal")
    if wal.exists() and wal.stat().st_size:
        raise ValueError("Verification requires quiescent checkpointed WAL")
    db = sqlite3.connect(
        p.as_uri() + "?mode=ro&immutable=1", uri=True, detect_types=sqlite3.PARSE_DECLTYPES
    )
    db.row_factory = sqlite3.Row
    return db, p


def compare(a, b):
    if isinstance(a, dict):
        assert isinstance(b, dict) and a.keys() == b.keys()
        return max((compare(a[k], b[k]) for k in a), default=0)
    if isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b)
        return max((compare(x, y) for x, y in zip(a, b, strict=True)), default=0)
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        assert isinstance(b, (int, float)) and not isinstance(b, bool)
        assert math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-6), (a, b)
        return abs(a - b)
    assert a == b, (a, b)
    return 0


def publications(db):
    checked = 0
    for job in db.execute(
        "SELECT j.*,s.origin FROM jobs j JOIN snapshots s ON j.snapshot=s.id "
        "ORDER BY s.origin,j.horizon"
    ).fetchall():
        rows = [
            tuple(x)
            for x in db.execute(
                "SELECT id,job,origin,target,horizon,zone,model,kind,payload FROM predictions "
                "WHERE origin=? AND horizon=? ORDER BY CASE model WHEN 'ML03' THEN 0 "
                "WHEN 'B05' THEN 1 ELSE 2 END,zone",
                [job["origin"], job["horizon"]],
            )
        ]
        assert all(x[1] == job["id"] for x in rows)
        assert digest("prediction-population-v1", rows) == job["result_hash"]
        checked += 1
    return checked


def rows_at(db, origin, horizons=(1, 3)):
    return {
        (r["origin"], r["horizon"], r["zone"], r["model"], r["kind"]): r
        for r in db.execute("SELECT * FROM predictions WHERE origin=?", [origin])
        if r["horizon"] in horizons
    }


def reconstructed_snapshots(db, case):
    import numpy as np
    import pandas as pd
    from flowcast_app.operations.forecasting import project

    cfg = json.loads(db.execute("SELECT config FROM state").fetchone()[0])
    cfg["horizons"] = tuple(cfg["horizons"])
    store = SimpleNamespace(config=Configuration(**cfg), db=db)
    geography = pd.read_csv(ROOT / "data/raw/taxi_zone_lookup.csv", keep_default_na=False)
    geography = geography[geography.LocationID.between(1, 263)].set_index("LocationID").sort_index()
    first, last = db.execute("SELECT min(origin),max(origin) FROM snapshots").fetchone()
    special = {
        "F02": instant("2026-02-10T05Z"),
        "F03": instant("2026-02-10T09Z"),
        "F04": instant("2026-02-10T12Z"),
        "F05": instant("2026-02-10T12Z"),
        "F09c": instant("2026-02-10T06Z"),
    }.get(case, first)
    evidence = []
    for origin in sorted({first, last, special}):
        snap = db.execute("SELECT * FROM snapshots WHERE origin=?", [origin]).fetchone()
        panel, checksum = project(store, origin, snap["cutoff"], geography)
        assert checksum == snap["digest"]
        assert (
            digest(
                "snapshot-v1", [origin, snap["cutoff"], checksum, json.loads(snap["provenance"])]
            )
            == snap["id"]
        )
        if case == "F03" and origin == special:
            assert not np.isfinite(panel.values[-1]).any() and not panel.available[-1].any()
        if case == "F04" and origin == special:
            assert not np.isfinite(panel.values[-1, [0, 160, 262]]).any()
            assert not panel.available[-1, [0, 160, 262]].any()
        evidence.append(
            {"origin": origin, "snapshot": snap["id"], "cutoff": snap["cutoff"], "digest": checksum}
        )
    return {"read_only": True, "later_arrivals_present": True, "snapshots": evidence}


def scientific(left, right, case):
    checked = failed = 0
    maximum = 0
    affected_changed = affected_support_changed = 0
    affected_maximum = 0
    prefixes = {
        "F02": instant("2026-02-10T05Z"),
        "F03": instant("2026-02-10T08Z"),
        "F04": instant("2026-02-10T10Z"),
        "F05": instant("2026-02-10T12Z"),
        "F09c": instant("2026-02-10T05Z"),
    }
    for (origin,) in left.execute("SELECT DISTINCT origin FROM predictions ORDER BY origin"):
        a, b = rows_at(left, origin), rows_at(right, origin)
        assert a.keys() == b.keys()
        for key in a:
            x, y = json.loads(a[key]["payload"]), json.loads(b[key]["payload"])
            if (
                case == "F08"
                and key[0] == instant("2026-02-10T04Z")
                and key[1] == 3
                and key[3] == "ML03"
            ):
                assert x["prediction_status"] == "failed" and not x["prediction_available"]
                assert x["prediction"] is None and x["native_prediction"] is None
                failed += 1
                continue
            fields = FIELDS[key[4]]
            sx, sy = {k: x.get(k) for k in fields}, {k: y.get(k) for k in fields}
            if case in prefixes and origin >= prefixes[case] and key[3] != "B05":
                affected_changed += sx != sy
                availability = "prediction_available" if key[4] == "point" else "interval_available"
                affected_support_changed += x.get(availability) != y.get(availability)
                if (
                    key[4] == "point"
                    and x.get("prediction") is not None
                    and y.get("prediction") is not None
                ):
                    affected_maximum = max(affected_maximum, abs(x["prediction"] - y["prediction"]))
                continue
            maximum = max(maximum, compare(sx, sy))
            if key[3] == "B05":
                assert sx == sy
            checked += 1
    if case == "F08":
        assert failed == 263
    return {
        "scientific_rows_checked": checked,
        "maximum_difference": maximum,
        "typed_failed_rows": failed,
        "B05_exact_where_comparable": True,
        "scope": "All invariance/B05 rows; pre-fault other-model rows; F08 unaffected rows",
        "post_fault_changed_rows": affected_changed,
        "post_fault_prediction_availability_changes": affected_support_changed,
        "post_fault_maximum_point_difference": affected_maximum,
    }


def summary(db):
    info = dict(db.execute("SELECT * FROM state").fetchone())
    out = {
        "state": info["state"],
        "clock": info["clock"],
        "phase": info["phase"],
        "configuration": json.loads(info["config"]),
        "reason": info["reason"],
    }
    out["populations"] = {
        t: db.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
        for t in (
            "expected",
            "schedule",
            "deliveries",
            "accepted",
            "snapshots",
            "jobs",
            "predictions",
            "outcomes",
            "windows",
            "monitor_evidence",
            "episodes",
            "transitions",
        )
    }
    out["delivery_dispositions"] = dict(
        db.execute("SELECT disposition,count(*) FROM deliveries GROUP BY disposition")
    )
    out["outcome_status"] = dict(db.execute("SELECT status,count(*) FROM outcomes GROUP BY status"))
    out["job_states"] = dict(db.execute("SELECT state,count(*) FROM jobs GROUP BY state"))
    out["monitor_states"] = [
        list(x)
        for x in db.execute(
            "SELECT family,reason,final,count(*) FROM monitor_evidence GROUP BY family,reason,final"
        )
    ]
    out["alerts"] = [dict(x) for x in db.execute("SELECT * FROM episodes ORDER BY id")]
    out["transitions"] = [dict(x) for x in db.execute("SELECT * FROM transitions ORDER BY seq")]
    out["windows"] = [
        dict(x)
        for x in db.execute(
            "SELECT identity,revision,start,end,cutoff,final,checksum FROM windows "
            "ORDER BY end,revision"
        )
    ]
    out["quick_check"] = db.execute("PRAGMA quick_check").fetchone()[0]
    assert out["quick_check"] == "ok" and not db.execute("PRAGMA foreign_key_check").fetchall()
    return out


def final_metrics(db):
    cfg = json.loads(db.execute("SELECT config FROM state").fetchone()[0])
    row = db.execute(
        "SELECT * FROM windows WHERE end=? AND final=1 ORDER BY revision DESC LIMIT 1",
        [cfg["end"]],
    ).fetchone()
    assert row is not None
    body = json.loads(row["payload"])
    return {
        "identity": row["identity"],
        "revision": row["revision"],
        "cutoff": row["cutoff"],
        "window_status": body["window_status"],
        "counts": body["counts"],
        "scheduled": body["scheduled"],
        "prediction_counts": body["prediction_counts"],
        "point_metrics": [x for x in body["point_metrics"] if x["aggregation"] != "per_zone"],
        "uncertainty_metrics": [
            x for x in body["uncertainty_metrics"] if x["aggregation"] != "per_zone"
        ],
    }


def normalized_metrics(rows):
    return [{k: v for k, v in row.items() if k != "support_id"} for row in rows]


def final_fault(db, control, case):
    out = summary(db)
    assert out["state"] == "completed" and out["populations"]["snapshots"] == 12
    assert out["populations"]["predictions"] == out["populations"]["outcomes"] == 15780
    assert out["populations"]["jobs"] == 24
    assert out["outcome_status"].get("pending", 0) == 0
    assert out["outcome_status"].get("outside_period", 0) == 1052
    expected_missing = {"F03": 2630, "F04": 45, "F05": 10}
    if case in expected_missing:
        assert out["outcome_status"].get("missing_final", 0) == expected_missing[case]
    out["publication_hashes_verified"] = publications(db)
    out["reconstructed_original_information_sets"] = reconstructed_snapshots(db, case)
    out["final_evaluation"] = final_metrics(db)
    if control:
        out["control_comparison"] = scientific(db, control, case)
    if control and (case in ("F01", "F07", "F08") or case.startswith("F06")):

        def outcomes(connection):
            return [
                tuple(x)
                for x in connection.execute(
                    "SELECT p.origin,p.horizon,p.zone,p.model,p.kind,o.status,o.actual,"
                    "o.available,o.release "
                    "FROM predictions p JOIN outcomes o ON o.prediction=p.id "
                    "ORDER BY p.origin,p.horizon,p.zone,p.model,p.kind"
                )
            ]

        assert outcomes(db) == outcomes(control)
        out["normalized_outcomes_exact"] = True
        current, baseline = out["final_evaluation"], final_metrics(control)
        if case != "F08":
            a, b = (
                normalized_metrics(current["point_metrics"]),
                normalized_metrics(baseline["point_metrics"]),
            )
            out["pooled_macro_point_metric_maximum_difference"] = compare(a, b)
            out["normalized_pooled_macro_point_metrics_exact"] = a == b

        def b05_own(rows):
            return normalized_metrics(
                [x for x in rows if x["model_id"] == "B05" and x["support"] == "own"]
            )

        assert b05_own(current["point_metrics"]) == b05_own(baseline["point_metrics"])
        out["B05_own_metrics_exact"] = True
        a, b = (
            normalized_metrics(current["uncertainty_metrics"]),
            normalized_metrics(baseline["uncertainty_metrics"]),
        )
        out["pooled_macro_uncertainty_metric_maximum_difference"] = compare(a, b)
        out["normalized_pooled_macro_uncertainty_metrics_exact"] = a == b
    assert not db.execute(
        "SELECT 1 FROM accepted a JOIN deliveries d ON d.seq=a.seq "
        "JOIN expected e ON e.source=a.source "
        "WHERE d.checksum!=e.checksum LIMIT 1"
    ).fetchone()
    # Every original information set remains bounded by its issuance even after drain.
    checked = 0
    for snap in db.execute("SELECT origin,cutoff FROM snapshots"):
        assert not db.execute(
            "SELECT 1 FROM deliveries WHERE seq<=? AND arrival>? LIMIT 1",
            [snap["cutoff"], snap["origin"] + HOUR],
        ).fetchone()
        checked += 1
    out["issuance_cutoffs_checked"] = checked
    if case == "F01":
        assert out["delivery_dispositions"].get("identical_duplicate", 0) > 0
        assert (
            out["populations"]["accepted"]
            == control.execute("SELECT count(*) FROM accepted").fetchone()[0]
        )
    if case == "F02":
        inversions = db.execute(
            "SELECT count(*) FROM (SELECT start,lag(start) OVER(ORDER BY seq) AS previous "
            "FROM deliveries WHERE bootstrap=0) WHERE start<previous"
        ).fetchone()[0]
        assert inversions > 0 and out["outcome_status"].get("matched_late", 0) > 0
        out["source_order_inversions"] = inversions
    if case in ("F03", "F04"):
        assert out["outcome_status"].get("missing_final", 0) > 0
    if case == "F05":
        assert any("quarantined" in k for k in out["delivery_dispositions"])
    if case == "F09c":
        late = db.execute(
            "SELECT zone,history,disposition FROM deliveries WHERE start=? "
            "AND zone IN (1,161,263) ORDER BY zone",
            [instant("2026-02-10T05Z")],
        ).fetchall()
        assert [tuple(x) for x in late] == [
            (1, 0, "valid_outcome_only"),
            (161, 0, "valid_outcome_only"),
            (263, 0, "valid_beyond_outcome_deadline"),
        ]
        statuses = []
        for z in (1, 161, 263):
            rows = db.execute(
                "SELECT o.status,o.available,o.release,p.model FROM predictions p JOIN outcomes o "
                "ON o.prediction=p.id WHERE p.target=? AND p.horizon=1 AND p.zone=? "
                "ORDER BY p.model",
                [instant("2026-02-10T05Z"), z],
            ).fetchall()
            assert len(rows) == 3
            if z in (1, 161):
                assert all(x[0] == "matched_late" and x[1] for x in rows)
            else:
                assert all(
                    x[0] in ("beyond_deadline_unscored", "missing_final") and not x[1] for x in rows
                )
            statuses.append({"zone": z, "outcomes": [list(x) for x in rows]})
        out["late_outcome_deadlines"] = statuses
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("run")
    parser.add_argument("--control")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    db, path = open_run(args.run)
    control = None
    began = perf_counter()
    try:
        if args.control:
            control, _ = open_run(args.control)
        result = final_fault(db, control, args.case)
        result.update(
            case=args.case,
            run=args.run,
            database_bytes=path.stat().st_size,
            classification="exposed bounded engineering evaluation",
            verification_seconds=perf_counter() - began,
        )
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(
            json.dumps(
                {
                    "case": args.case,
                    "run": args.run,
                    "verified_publications": result["publication_hashes_verified"],
                    "comparison": result.get("control_comparison"),
                    "database_bytes": path.stat().st_size,
                }
            )
        )
    finally:
        db.close()
        if control:
            control.close()


if __name__ == "__main__":
    main()
