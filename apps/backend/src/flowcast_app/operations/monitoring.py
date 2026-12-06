"""Arrival-aware compact monitoring evidence over frozen references and ledger keys."""

import json

import numpy as np
import pandas as pd

from flowcast.forecasting.features import build_features
from flowcast.forecasting.metrics import summarize
from flowcast_app.forecast import clean
from flowcast_app.operations import alerts, references
from flowcast_app.operations.codec import pack
from flowcast_app.operations.evaluation import truth_basis
from flowcast_app.operations.events import DAY, HOUR, digest, encoded, stamp
from flowcast_app.operations.state import transaction
from flowcast_app.operations.statistics import (
    SENTINELS,
    VERSION,
    adjusted_distribution,
    adjusted_mean,
    calendar_cells,
    categorize,
    histogram,
    macro_mean,
    support,
    threshold,
)


def initialize(store):
    alerts.initialize(store)
    store.db.executescript("""
        CREATE TABLE IF NOT EXISTS monitor_inputs(origin INTEGER PRIMARY KEY,snapshot
          TEXT NOT NULL,
          payload FCJSON NOT NULL);
        CREATE TABLE IF NOT EXISTS monitor_evidence(seq INTEGER PRIMARY KEY,identity TEXT
          NOT NULL,
          revision INTEGER NOT NULL,end INTEGER NOT NULL,cutoff INTEGER NOT NULL,final
          INTEGER NOT NULL,
          family TEXT NOT NULL,sentinel TEXT NOT NULL,model TEXT NOT NULL,horizon INTEGER
          NOT NULL,
          cohort TEXT NOT NULL,reason TEXT,payload FCJSON NOT NULL,checksum TEXT NOT NULL,
          UNIQUE(identity,revision));
        CREATE INDEX IF NOT EXISTS monitor_windows ON monitor_evidence(end,final);
        CREATE TABLE IF NOT EXISTS monitor_basis(end INTEGER PRIMARY KEY,basis TEXT NOT NULL);
    """)


def persist(
    store, end, cutoff, family, sentinel, model, horizon, cohort, payload, reference, primary
):
    key = digest(
        "monitor-condition-v1",
        [store.logical_run, VERSION, family, sentinel, model, horizon, cohort],
    )
    identity = digest("monitor-window-v1", [key, end, reference])
    old = store.db.execute(
        "SELECT * FROM monitor_evidence WHERE identity=? ORDER BY revision DESC LIMIT 1", [identity]
    ).fetchone()
    if old and old["final"]:
        return
    final = cutoff >= end + 7 * DAY
    content = {
        **payload,
        "final": final,
        "reference_identity": reference,
        "threshold": VERSION,
        "weekly_summary": pd.Timestamp(stamp(end)).day_of_week == 0 and end % DAY == 0,
    }
    content = clean(content)
    checksum = digest("monitor-content-v1", content)
    if old and old["checksum"] == checksum:
        return
    revision = old["revision"] + 1 if old else 0
    content["support_id"] = digest(
        "monitor-support-v1", [identity, cutoff, content.get("membership"), content.get("support")]
    )
    content["query"] = {
        "run": store.logical_run,
        "generation_run": store.info()["run"],
        "start": end - 7 * DAY,
        "end": end,
        "cutoff": cutoff,
        "family": family,
        "model": model,
        "horizon": horizon,
        "cohort": cohort,
        "source": "immutable input bins / prediction keys with eligible delivery cutoff",
    }
    with transaction(store.db):
        row = store.db.execute(
            (
                "INSERT INTO "
                "monitor_evidence(identity,revision,end,cutoff,final,family,sentinel,model,"
                "horizon,cohort,reason,payload,checksum) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)"
            ),
            [
                identity,
                revision,
                end,
                cutoff,
                int(final),
                family,
                sentinel,
                model,
                horizon,
                cohort,
                content.get("reason"),
                pack(encoded(clean(content))),
                checksum,
            ],
        )
        if not cohort.startswith("zone:"):
            alerts.observe(
                store,
                key,
                family,
                cutoff,
                content.get("level"),
                str(row.lastrowid),
                reference,
                primary=primary and old is None,
                observation_time=end,
            )


class Monitor:
    def __init__(self, services):
        self.services = services
        self.references = {}

    def reference(self, version):
        if version not in self.references:
            try:
                self.references[version] = references.load(
                    self.services.operations_workspace.root, version
                )
            except ValueError as exc:
                # Missing reference is unknown; corruption must not become healthy.
                if "Exactly one pinned" not in str(exc):
                    raise
                self.references[version] = None
        return self.references[version]

    def capture(self, store, origin, panel, snapshot):
        ref = self.reference(store.config.version)
        if ref is None:
            return
        old = store.db.execute(
            "SELECT snapshot FROM monitor_inputs WHERE origin=?", [origin]
        ).fetchone()
        if old:
            if old[0] != snapshot:
                raise ValueError("Monitoring input snapshot conflict")
            return
        frame = build_features(
            panel,
            pd.DatetimeIndex([pd.Timestamp(stamp(origin))]),
            1,
            "F04",
            settings=references.settings(self.services),
        )
        evidence = {}
        for sentinel in SENTINELS:
            definitions = ref["distributions"][f"feature/{sentinel}/1"]["bins"]
            evidence[sentinel] = [
                int(categorize([value], d)[0][0])
                for value, d in zip(frame[sentinel], definitions, strict=True)
            ]
        with transaction(store.db):
            store.db.execute(
                "INSERT INTO monitor_inputs VALUES(?,?,?)",
                [origin, snapshot, pack(encoded(evidence))],
            )

    def evaluate(self, store, end, cutoff, *, primary=True):
        ref = self.reference(store.config.version)
        if ref is None:
            persist(
                store,
                end,
                cutoff,
                "feature",
                "reference",
                "ML03",
                1,
                "all",
                {"reason": "reference_unavailable", "level": None},
                None,
                primary,
            )
            return
        cohorts = {**ref["cohorts"], **{f"zone:{z + 1}": [z] for z in range(263)}}
        start = end - 7 * DAY
        basis = digest(
            "monitor-basis-v1",
            [
                truth_basis(store, start, end, cutoff),
                ref["identity"],
                cutoff >= ref["feature_activation"],
                ref["prediction_activation"] is not None and cutoff >= ref["prediction_activation"],
                cutoff >= end + 7 * DAY,
            ],
        )
        old_basis = store.db.execute(
            "SELECT basis FROM monitor_basis WHERE end=?", [end]
        ).fetchone()
        if old_basis and old_basis[0] == basis:
            return
        feature_rows = store.db.execute(
            "SELECT * FROM monitor_inputs WHERE origin>=? AND origin<? ORDER BY origin",
            [start, end],
        ).fetchall()
        times = pd.DatetimeIndex([pd.Timestamp(stamp(r["origin"])) for r in feature_rows])
        fdata = [json.loads(r["payload"]) for r in feature_rows]
        for h in store.config.horizons:
            for sentinel in SENTINELS:
                definition = ref["distributions"][f"feature/{sentinel}/{h}"]
                current = np.zeros((263, 168, 12), dtype=np.int64)
                if len(times):
                    cells, _ = calendar_cells(times, h)
                    data = np.asarray([r[sentinel] for r in fdata])
                    for z in range(263):
                        np.add.at(current[z], (cells, data[:, z]), 1)
                self.distributions(
                    store,
                    end,
                    cutoff,
                    "feature",
                    sentinel,
                    "ML03",
                    h,
                    cohorts,
                    definition,
                    current,
                    times,
                    ref,
                    primary,
                )
            for model in ("ML03", "B05"):
                points = store.db.execute(
                    "SELECT origin,zone,payload FROM predictions WHERE origin>=? AND origin<? "
                    "AND model=? AND horizon=? ORDER BY origin,zone",
                    [start, end, model, h],
                ).fetchall()
                ptimes = pd.DatetimeIndex([pd.Timestamp(stamp(r["origin"])) for r in points])
                prediction = ref["distributions"].get(f"prediction/{model}/{h}")
                if prediction is None:
                    prediction = {
                        "bins": [{"kind": "unsupported", "edges": []} for _ in range(263)],
                        "counts": np.zeros((263, 168, 12), dtype=int).tolist(),
                    }
                current = np.zeros((263, 168, 12), dtype=np.int64)
                values = np.full((len(points) // 263, 263), np.nan)
                diagnostics = np.zeros((263, 6), dtype=int)
                for i, r in enumerate(points):
                    p = json.loads(r["payload"])
                    z = r["zone"] - 1
                    v = p.get("prediction")
                    values[i // 263, z] = v if v is not None else np.nan
                    diagnostics[z] += [
                        1,
                        int(p.get("prediction_available", False)),
                        int(bool(p.get("clipped"))),
                        int(p.get("prediction_status") == "failed"),
                        int(v == 0),
                        int(p.get("clipped") is not None),
                    ]
                unique = ptimes[::263]
                cells, _ = (
                    calendar_cells(unique, h) if len(unique) else (np.array([], dtype=int), None)
                )
                for z in range(263):
                    small = histogram(values[:, z], cells, prediction["bins"][z])
                    current[z, :, : small.shape[1]] = small
                self.distributions(
                    store,
                    end,
                    cutoff,
                    "prediction",
                    "final",
                    model,
                    h,
                    cohorts,
                    prediction,
                    current,
                    unique,
                    ref,
                    primary,
                    diagnostics,
                    np.isfinite(values),
                )
            self.errors(store, end, cutoff, h, cohorts, ref, primary)
        if store.config.uncertainty:
            self.coverage(store, end, cutoff, cohorts, ref, primary)
        alerts.expire(store, cutoff)
        store.db.execute("INSERT OR REPLACE INTO monitor_basis VALUES(?,?)", [end, basis])

    def distributions(
        self,
        store,
        end,
        cutoff,
        family,
        sentinel,
        model,
        h,
        cohorts,
        definition,
        current,
        times,
        ref,
        primary,
        diagnostics=None,
        validity=None,
    ):
        reference = np.asarray(definition["counts"])
        reference = reference.copy()
        finite_current = current.copy()
        for z, d in enumerate(definition["bins"]):
            if d["kind"] == "unsupported":
                reference[z] = 0
            if family == "prediction":
                missing_index = categorize([], d)[1]
                reference[z, :, missing_index] = 0
                finite_current[z, :, missing_index] = 0
        for cohort, zones in cohorts.items():
            summary = adjusted_distribution(reference[zones], finite_current[zones])
            # Missing is a valid feature category; predictions require finite values.
            valid_counts = current[zones].sum(axis=(1, 2))
            missing = sum(
                int(current[z, :, categorize([], definition["bins"][z])[1]].sum()) for z in zones
            )
            scheduled = int(valid_counts.sum())
            finite = scheduled - missing
            sample_times = times.repeat(len(zones))
            selected_validity = (
                validity[:, zones].reshape(-1)
                if validity is not None
                else np.ones(len(sample_times), dtype=bool)
            )
            supported = (
                support(
                    sample_times,
                    selected_validity,
                    per_zone=cohort.startswith("zone:"),
                )
                if len(times)
                else {"rows": 0, "hours": 0, "dates": 0, "supported": False}
            )
            if family == "prediction":
                supported["rows"] = finite
                supported["supported"] = supported["supported"] and finite >= (
                    144 if cohort.startswith("zone:") else 1000
                )
            reason = None
            activation = (
                ref["feature_activation"] if family == "feature" else ref["prediction_activation"]
            )
            if activation is None:
                reason = "reference_unavailable"
            elif cutoff < activation:
                reason = "reference_not_active"
            elif end - 7 * DAY < store.config.start - HOUR or end > store.config.end - HOUR:
                reason = "warmup_partial_window"
            elif not supported["supported"] or summary["common_cell_weight"] < 0.85:
                reason = "insufficient_support"
            payload = {
                **summary,
                "reason": reason,
                "support": supported,
                "scheduled": scheduled,
                "finite": finite,
                "missing": missing,
                "missing_fraction": missing / scheduled if scheduled else None,
                "numeric_reference_supported": any(
                    definition["bins"][z]["kind"] != "unsupported" for z in zones
                ),
                "level": None if reason else threshold(family, summary["distance"]),
                "membership": digest(
                    "monitor-bin-members-v1",
                    [family, sentinel, h, cohort, [str(t) for t in times], zones],
                ),
            }
            if reason in ("reference_not_active", "reference_unavailable"):
                payload["distance"] = None
            if diagnostics is not None:
                totals = diagnostics[zones].sum(axis=0).tolist()
                n = totals[0]
                payload["rates"] = {
                    k: v / n if n else None
                    for k, v in zip(
                        ("available", "clipped", "failed", "zero"), totals[1:5], strict=True
                    )
                }
                payload["rates"]["clipped"] = totals[2] / totals[5] if totals[5] else None
                payload["clipping_metadata_available"] = totals[5]
                payload["clipping_metadata_unavailable"] = n - totals[5]
            zone_distances = [
                adjusted_distribution(reference[[z]], finite_current[[z]])["distance"]
                for z in zones
            ]
            defined = [v for v in zone_distances if v is not None]
            payload["macro_zone_distance"] = float(np.mean(defined)) if defined else None
            persist(
                store,
                end,
                cutoff,
                family,
                sentinel,
                model,
                h,
                cohort,
                payload,
                ref["identity"],
                primary,
            )

    def errors(self, store, end, cutoff, h, cohorts, ref, primary):
        rows = store.db.execute(
            "SELECT p.model,p.zone,p.target,p.payload,o.actual,o.available FROM predictions p "
            "JOIN outcomes o ON o.prediction=p.id WHERE p.target>=? AND p.target<? AND "
            "p.horizon=? AND p.kind='point' ORDER BY p.target,p.zone,p.model",
            [end - 7 * DAY, end, h],
        ).fetchall()
        if not rows:
            for model in ("ML03", "B05"):
                for cohort in cohorts:
                    ss = {"rows": 0, "hours": 0, "dates": 0, "supported": False}
                    reason = self.reason(store, end, cutoff, ref, ss, 0)
                    persist(
                        store,
                        end,
                        cutoff,
                        "error",
                        "MAE",
                        model,
                        h,
                        cohort,
                        {
                            "current": None,
                            "reference": None,
                            "reason": reason,
                            "level": None,
                            "support": ss,
                            "matched": 0,
                            "otherwise_scoreable": 0,
                            "retention": 0,
                            "undefined_reason": "empty_support",
                            "metrics": [],
                        },
                        ref["identity"],
                        primary,
                    )
            return
        arrays = {}
        for model in ("ML03", "B05"):
            subset = [r for r in rows if r["model"] == model]
            times = pd.DatetimeIndex([pd.Timestamp(stamp(r["target"])) for r in subset])
            cells, local = calendar_cells(times, 0)
            zones = np.array([r["zone"] - 1 for r in subset])
            actual = np.array([r["actual"] if r["available"] else np.nan for r in subset])
            predictions = np.array(
                [json.loads(r["payload"]).get("prediction") for r in subset], dtype=float
            )
            arrays[model] = (times, cells, zones, actual, predictions)
        native = {
            model: np.array(
                [
                    json.loads(r["payload"]).get("native_prediction")
                    for r in rows
                    if r["model"] == model
                ],
                dtype=float,
            )
            for model in arrays
        }
        scales_path = self.services.catalog.verify("statistics-" + store.config.version)
        with np.load(scales_path, allow_pickle=False) as data:
            scales = data["scales" if "scales" in data else "mase_scales"].copy()
        paired = (
            np.isfinite(arrays["ML03"][3])
            & np.isfinite(arrays["ML03"][4])
            & np.isfinite(arrays["B05"][4])
        )
        for model, (times, cells, zones, actual, predictions) in arrays.items():
            source = ref["errors"].get(f"{model}/{h}")
            if source is None:
                source = {
                    "count": np.zeros((263, 168), dtype=int).tolist(),
                    "sum": np.zeros((263, 168)).tolist(),
                }
            for cohort, selected in cohorts.items():
                mask = np.isin(zones, selected)
                error = np.abs(predictions[mask] - actual[mask])
                summary = adjusted_mean(
                    error,
                    zones[mask],
                    cells[mask],
                    np.array(source["count"]),
                    np.array(source["sum"]),
                )
                matched = summary.pop("mask")
                ss = support(times[mask], matched, per_zone=cohort.startswith("zone:"))
                reason = self.reason(store, end, cutoff, ref, ss, summary["retention"])
                both = mask & paired
                paired_mae = {
                    m: float(np.mean(np.abs(a[4][both] - a[3][both]))) if both.any() else None
                    for m, a in arrays.items()
                }
                payload = {
                    **summary,
                    "support": ss,
                    "reason": reason,
                    "level": None
                    if reason
                    else threshold("error", summary["current"], summary["reference"]),
                    "unadjusted_mae": float(np.nanmean(error))
                    if np.isfinite(error).any()
                    else None,
                    "paired_final_common": {"count": int(both.sum()), "MAE": paired_mae},
                    "absolute_increase": summary["current"] - summary["reference"]
                    if summary["current"] is not None and summary["reference"] is not None
                    else None,
                    "relative_increase": (summary["current"] - summary["reference"])
                    / summary["reference"]
                    if summary["current"] is not None
                    and summary["reference"] is not None
                    and summary["reference"] > 0
                    else None,
                    "relative_undefined_reason": "zero_reference"
                    if summary["reference"] == 0
                    else "empty_support"
                    if summary["reference"] is None
                    else None,
                    "metrics": [],
                    "membership": digest(
                        "error-members-v1",
                        [
                            model,
                            h,
                            cohort,
                            [str(t) for t in times[mask][matched]],
                            zones[mask][matched].tolist(),
                        ],
                    ),
                }
                if reason in ("reference_not_active", "reference_unavailable"):
                    payload.update(
                        current=None, reference=None, absolute_increase=None, relative_increase=None
                    )
                # Reuse accepted formulas on identical own/common native/final support.
                for mode, current_values in [
                    ("final", {m: a[4] for m, a in arrays.items()}),
                    ("native", native),
                ]:
                    common = (
                        np.isfinite(actual)
                        & np.isfinite(current_values["ML03"])
                        & np.isfinite(current_values["B05"])
                    )
                    for rule, valid in [
                        ("own", np.isfinite(actual) & np.isfinite(current_values[model])),
                        ("common", common),
                    ]:
                        y = actual.reshape(-1, 263)[:, selected]
                        p = current_values[model].reshape(-1, 263)[:, selected]
                        valid_grid = valid.reshape(-1, 263)[:, selected]
                        values = summarize(
                            y, p, scales[selected], np.array(selected) + 1, valid_grid
                        )
                        values = values[
                            values.aggregation.eq("per_zone")
                            if cohort.startswith("zone:")
                            else ~values.aggregation.eq("per_zone")
                        ]
                        payload["metrics"].extend(
                            [
                                {
                                    **x,
                                    "scoring": mode + "_" + rule,
                                    "support_id": digest(
                                        "monitor-metric-support-v1",
                                        [
                                            store.logical_run,
                                            store.config.identity,
                                            ref["identity"],
                                            end,
                                            cutoff,
                                            model,
                                            h,
                                            cohort,
                                            mode,
                                            rule,
                                            valid[mask].tolist(),
                                        ],
                                    ),
                                }
                                for x in clean(values.to_dict("records"))
                            ]
                        )
                persist(
                    store,
                    end,
                    cutoff,
                    "error",
                    "MAE",
                    model,
                    h,
                    cohort,
                    payload,
                    ref["identity"],
                    primary,
                )

    @staticmethod
    def reason(store, end, cutoff, ref, ss, retention):
        if ref["prediction_activation"] is None:
            return "reference_unavailable"
        if cutoff < ref["prediction_activation"]:
            return "reference_not_active"
        if end - 7 * DAY < store.config.start or end > store.config.end:
            return "warmup_partial_window"
        if not ss["supported"] or retention < 0.85:
            return "insufficient_support"
        return None

    def coverage(self, store, end, cutoff, cohorts, ref, primary):
        source = ref["coverage"]
        if source is None:
            source = {
                "count": np.zeros((263, 168), dtype=int).tolist(),
                "sum": np.zeros((263, 168)).tolist(),
            }
        rows = store.db.execute(
            "SELECT p.*,o.actual,o.available FROM predictions p JOIN outcomes o ON "
            "o.prediction=p.id WHERE p.kind='interval' AND p.target>=? AND p.target<? ORDER BY "
            "p.target,p.zone",
            [end - 7 * DAY, end],
        ).fetchall()
        if not rows:
            return
        times = pd.DatetimeIndex([pd.Timestamp(stamp(r["target"])) for r in rows])
        cells, _ = calendar_cells(times, 0)
        zones = np.array([r["zone"] - 1 for r in rows])
        payloads = [json.loads(r["payload"]) for r in rows]
        actual = np.array([r["actual"] if r["available"] else np.nan for r in rows])
        raw = np.array([p["quantiles"]["raw"] for p in payloads], dtype=float)
        q = np.array([p["quantiles"]["final"] for p in payloads], dtype=float)
        complete = np.isfinite(q).all(axis=1)
        valid = complete & np.isfinite(actual)
        included = np.where(
            valid, ((actual >= q[:, 0]) & (actual <= q[:, 2])).astype(float), np.nan
        )
        crossing = np.isfinite(raw).all(axis=1) & (
            (raw[:, 0] > raw[:, 1]) | (raw[:, 1] > raw[:, 2])
        )
        for cohort, selected in cohorts.items():
            mask = np.isin(zones, selected)
            summary = adjusted_mean(
                included[mask],
                zones[mask],
                cells[mask],
                np.array(source["count"]),
                np.array(source["sum"]),
            )
            matched = summary.pop("mask")
            ss = support(times[mask], matched, per_zone=cohort.startswith("zone:"))
            reason = self.reason(store, end, cutoff, ref, ss, summary["retention"])
            score = mask & valid
            pinball = {}
            macro_pinball = {}
            for kind, values in [("raw", raw), ("final", q)]:
                for i, alpha in enumerate((0.1, 0.5, 0.9)):
                    finite = score & np.isfinite(values[:, i])
                    error = actual[finite] - values[finite, i]
                    pinball[f"{kind}_q{int(alpha * 100)}"] = (
                        float(np.maximum(alpha * error, (alpha - 1) * error).mean())
                        if finite.any()
                        else None
                    )
                    errors = actual - values[:, i]
                    losses = np.maximum(alpha * errors, (alpha - 1) * errors)
                    macro_pinball[f"{kind}_q{int(alpha * 100)}"] = macro_mean(
                        losses, zones, score, selected
                    )
            cross = []
            for population, validity in [
                ("all_finite", np.isfinite(raw).all(axis=1)),
                ("available_target", np.isfinite(raw).all(axis=1) & np.isfinite(actual)),
            ]:
                m = mask & validity
                cross.append(
                    {
                        "population": population,
                        "count": int(m.sum()),
                        "crossing_count": int((crossing & m).sum()),
                        "crossing_rate": int((crossing & m).sum()) / int(m.sum())
                        if m.any()
                        else None,
                        "macro_crossing_rate": macro_mean(
                            crossing.astype(float), zones, m, selected
                        ),
                        "support_id": digest(
                            "monitor-crossing-v1",
                            [
                                store.logical_run,
                                end,
                                cutoff,
                                cohort,
                                population,
                                [r["id"] for r, v in zip(rows, m, strict=True) if v],
                            ],
                        ),
                    }
                )
            result = {
                **summary,
                "support": ss,
                "reason": reason,
                "level": None
                if reason
                else threshold("coverage", summary["current"], summary["reference"]),
                "nominal_coverage": 0.8,
                "calibration": "none",
                "scored": int(score.sum()),
                "scheduled": int(mask.sum()),
                "interval_available": int((mask & complete).sum()),
                "empirical_coverage": float(included[score].mean()) if score.any() else None,
                "coverage_decrease": summary["reference"] - summary["current"]
                if summary["reference"] is not None and summary["current"] is not None
                else None,
                "interval_availability_fraction": int((mask & complete).sum()) / int(mask.sum())
                if mask.any()
                else None,
                "mean_width": float((q[score, 2] - q[score, 0]).mean()) if score.any() else None,
                "pinball": pinball,
                "macro": {
                    "coverage": macro_mean(included, zones, score, selected),
                    "mean_width": macro_mean(q[:, 2] - q[:, 0], zones, score, selected),
                    "pinball": macro_pinball,
                },
                "crossing_populations": cross,
            }
            if reason in ("reference_not_active", "reference_unavailable"):
                result.update(current=None, reference=None, coverage_decrease=None)
            persist(
                store,
                end,
                cutoff,
                "coverage",
                "empirical",
                "U01",
                1,
                cohort,
                result,
                ref["identity"],
                primary,
            )
