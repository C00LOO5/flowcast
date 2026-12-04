"""Delayed exact-key scoring and append-only rolling evidence; no drift/alerts."""

import json
from time import perf_counter

import numpy as np
import pandas as pd

from flowcast.forecasting.metrics import summarize
from flowcast.forecasting.ml_uncertainty import uncertainty_metrics
from flowcast_app.forecast import clean
from flowcast_app.operations.events import DAY, HOUR, digest, encoded
from flowcast_app.operations.state import transaction


def initialize(store):
    store.db.executescript("""
        CREATE TABLE IF NOT EXISTS outcomes(prediction TEXT PRIMARY KEY REFERENCES predictions(id),
          delivery INTEGER REFERENCES deliveries(seq),status TEXT NOT NULL,actual INTEGER,
          available INTEGER NOT NULL,release INTEGER,cutoff INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS windows(identity TEXT NOT NULL,revision INTEGER NOT NULL,
          start INTEGER NOT NULL,end INTEGER NOT NULL,cutoff INTEGER NOT NULL,
          final INTEGER NOT NULL,
          checksum TEXT NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(identity,revision));
    """)


def prediction_pages(store):
    upper = store.db.execute("SELECT coalesce(max(rowid),0) FROM predictions").fetchone()[0]
    last = ""
    while True:
        started = perf_counter()
        page = store.db.execute(
            "SELECT p.id,p.target,p.zone,d.seq,d.arrival,d.payload FROM predictions p "
            "LEFT JOIN accepted a ON a.start=p.target AND a.zone=p.zone "
            "LEFT JOIN deliveries d ON d.seq=a.seq WHERE p.rowid<=? AND p.id>? "
            "ORDER BY p.id LIMIT 2630",
            [upper, last],
        ).fetchall()
        if perf_counter() - started > 1:
            raise RuntimeError("SQLite read soft budget exceeded after completion")
        if not page:
            break
        last = page[-1]["id"]
        yield from page


def match(store, cutoff):
    rows = prediction_pages(store)
    batch = []
    for r in rows:
        target = r["target"]
        release = r["arrival"]
        status = "pending"
        actual = None
        available = False
        if not store.config.start <= target < store.config.end:
            status = "outside_period"
        elif release is not None and release <= cutoff and target + HOUR <= cutoff:
            if release > target + HOUR + 7 * DAY:
                status = "beyond_deadline_unscored"
            else:
                o = json.loads(r["payload"])
                available = o["available"]
                actual = o["count"] if available else None
                status = (
                    ("matched_on_time" if release == target + HOUR else "matched_late")
                    if available
                    else "source_unavailable"
                )
        elif cutoff >= target + HOUR + 7 * DAY:
            status = "missing_final"
        elif store.db.execute(
            "SELECT 1 FROM deliveries WHERE start=? AND zone=? "
            "AND arrival<=? AND disposition IN ('rejected_invalid','quarantined_conflict') LIMIT 1",
            [target, r["zone"], cutoff],
        ).fetchone():
            status = "rejected_only_pending"
        batch.append(
            (
                r["id"],
                r["seq"] if release is not None and release <= cutoff else None,
                status,
                actual,
                int(available),
                release if release is not None and release <= cutoff else None,
                cutoff,
            )
        )
        if len(batch) == 2630:
            _save_matches(store, batch)
            batch = []
    _save_matches(store, batch)


def _save_matches(store, batch):
    with transaction(store.db):
        store.db.executemany(
            "INSERT INTO outcomes VALUES(?,?,?,?,?,?,?) ON CONFLICT(prediction) "
            "DO UPDATE SET delivery=excluded.delivery,status=excluded.status,"
            "actual=excluded.actual,"
            "available=excluded.available,release=excluded.release,cutoff=excluded.cutoff",
            batch,
        )


def metrics(store, start, end, cutoff, scales):
    match(store, cutoff)
    rows = store.db.execute(
        "SELECT p.*,o.status,o.actual,o.available FROM predictions p "
        "JOIN outcomes o ON o.prediction=p.id WHERE p.target>=? AND p.target<? "
        "ORDER BY p.target,p.zone,p.model",
        [start, end],
    ).fetchall()
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    result = []
    members = []
    prediction_counts = []
    provenance = [store.info()["run"], json.loads(store.info()["anchors"])]
    for h in store.config.horizons:
        points = [r for r in rows if r["kind"] == "point" and r["horizon"] == h]
        times = sorted({r["target"] for r in points})
        if not times:
            continue
        positions = {t: i for i, t in enumerate(times)}
        actual = np.full((len(times), 263), np.nan)
        values = {m: np.full(actual.shape, np.nan) for m in ("ML03", "B05")}
        native = {m: np.full(actual.shape, np.nan) for m in values}
        for r in points:
            i, z = positions[r["target"]], r["zone"] - 1
            data = json.loads(r["payload"])
            if r["available"]:
                actual[i, z] = r["actual"]
            if data["prediction_available"]:
                values[r["model"]][i, z] = data["prediction"]
            if data["native_prediction_available"]:
                native[r["model"]][i, z] = data["native_prediction"]
        for model in values:
            subset = [json.loads(r["payload"]) for r in points if r["model"] == model]
            prediction_counts.append(
                {
                    "model": model,
                    "horizon": h,
                    "scheduled": len(subset),
                    "native_available": sum(bool(r["native_prediction_available"]) for r in subset),
                    "final_available": sum(bool(r["prediction_available"]) for r in subset),
                    "failed": sum(r.get("prediction_status") == "failed" for r in subset),
                    "fallback": sum(bool(r.get("fallback_used", False)) for r in subset),
                }
            )
        for mode, arrays in [("native", native), ("final", values)]:
            common = np.isfinite(actual) & np.isfinite(arrays["ML03"]) & np.isfinite(arrays["B05"])
            for model, pred in arrays.items():
                for support, mask in [
                    ("own", np.isfinite(actual) & np.isfinite(pred)),
                    ("common", common),
                ]:
                    keys = [[times[i], int(z + 1)] for i, z in zip(*np.where(mask), strict=True)]
                    member_id = digest("support-members-v1", keys)
                    support_id = digest(
                        "support-v1",
                        [
                            provenance,
                            store.config.identity,
                            start,
                            end,
                            cutoff,
                            h,
                            model,
                            mode,
                            support,
                            member_id,
                        ],
                    )
                    summary = summarize(actual, pred, np.asarray(scales), np.arange(1, 264), mask)
                    summary["model_id"] = model
                    summary["horizon"] = h
                    summary["scoring_mode"] = mode
                    summary["support"] = support
                    summary["support_id"] = support_id
                    result.extend(clean(summary.to_dict("records")))
                    members.append(
                        {
                            "model": model,
                            "horizon": h,
                            "mode": mode,
                            "support": support,
                            "membership_digest": member_id,
                            "query": {
                                "target_start": start,
                                "target_end": end,
                                "cutoff": cutoff,
                                "rule": "eligible outcome; finite prediction; common=ML03&B05",
                            },
                            "sample_count": len(keys),
                        }
                    )
    intervals = [r for r in rows if r["kind"] == "interval"]
    uncertainty = []
    if intervals:
        raw = np.array(
            [json.loads(r["payload"])["quantiles"]["raw"] for r in intervals], dtype=float
        )
        ref = pd.DataFrame(
            {
                "zone_id": [r["zone"] for r in intervals],
                "actual": [r["actual"] if r["available"] else np.nan for r in intervals],
            }
        )
        uncertainty = [
            r
            for r in clean(uncertainty_metrics(ref, raw)[0].to_dict("records"))
            if r["aggregation"] != "macro"
        ]
        finite = np.isfinite(raw).all(axis=1)
        available = ref.actual.notna().to_numpy()
        crossing = finite & ((raw[:, 0] > raw[:, 1]) | (raw[:, 1] > raw[:, 2]))
        for population, mask in [("all_finite", finite), ("available_target", finite & available)]:
            uncertainty.append(
                {
                    "aggregation": "pooled_crossing",
                    "population": population,
                    "sample_count": int(mask.sum()),
                    "crossing_count": int((crossing & mask).sum()),
                    "crossing_rate": float(crossing[mask].mean()) if mask.any() else None,
                    "undefined_reason": None if mask.any() else "empty_support",
                    "support_id": digest(
                        "crossing-support-v1",
                        [
                            provenance,
                            store.config.identity,
                            start,
                            end,
                            cutoff,
                            population,
                            [r["id"] for r, v in zip(intervals, mask, strict=True) if v],
                        ],
                    ),
                }
            )
        zone_rows = [r for r in uncertainty if r["aggregation"] == "per_zone"]
        fields = [
            "coverage",
            "mean_width",
            "mean_pinball",
            *[f"{kind}_pinball_q{q}" for kind in ("raw", "final") for q in (10, 50, 90)],
        ]
        uncertainty.append(
            {
                "aggregation": "macro",
                "group": "all",
                **{
                    field: float(np.mean([r[field] for r in zone_rows if r[field] is not None]))
                    if any(r[field] is not None for r in zone_rows)
                    else None
                    for field in fields
                },
                "defined_zone_count": sum(r["sample_count"] > 0 for r in zone_rows),
            }
        )
    return {
        "counts": counts,
        "prediction_counts": prediction_counts,
        "window_status": "complete" if end - start >= 7 * DAY else "warmup_partial_window",
        "point_metrics": result,
        "supports": members,
        "uncertainty_metrics": uncertainty,
        "scheduled": len(rows),
    }


def window(store, start, end, cutoff, scales):
    if start >= end or cutoff < end:
        raise ValueError("Invalid monitoring window/cutoff")
    identity = digest("window-v1", [store.config.identity, start, end])
    old = store.db.execute(
        "SELECT * FROM windows WHERE identity=? ORDER BY revision DESC LIMIT 1", [identity]
    ).fetchone()
    if old and old["final"]:
        return dict(old)
    payload = metrics(store, start, end, cutoff, scales)
    final = cutoff >= end + 7 * DAY
    # Cutoffs/support IDs are provenance; unchanged membership/scientific results do not
    # create a new revision merely because the same window was queried again.
    comparison = json.loads(encoded(payload))
    for group in (comparison["point_metrics"], comparison["uncertainty_metrics"]):
        for row in group:
            row.pop("support_id", None)
    for row in comparison["supports"]:
        row["query"].pop("cutoff")
    checksum = digest("window-content-v1", [comparison, final])
    if old and old["checksum"] == checksum:
        return dict(old)
    revision = old["revision"] + 1 if old else 0
    with transaction(store.db):
        store.db.execute(
            "INSERT INTO windows VALUES(?,?,?,?,?,?,?,?)",
            [identity, revision, start, end, cutoff, int(final), checksum, encoded(payload)],
        )
    return dict(
        store.db.execute(
            "SELECT * FROM windows WHERE identity=? AND revision=?", [identity, revision]
        ).fetchone()
    )
