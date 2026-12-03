"""Bounded Checkpoint B serving parity, not a Phase03/04 benchmark or audit."""

import json
from pathlib import Path

import numpy as np
from flowcast_app.config import Settings
from flowcast_app.contracts import ForecastRequest, ReplayQuery
from flowcast_app.data import iso
from flowcast_app.registry import FULL, ORIGINAL
from flowcast_app.service import Services


def verify():
    s = Services(Settings())
    populations = [
        (ORIGINAL, "A-2025", t)
        for t in ("2025-11-02T05:00:00Z", "2025-11-03T05:00:00Z", "2025-11-09T05:00:00Z")
    ]
    populations += [
        (FULL, "B-2026", t)
        for t in ("2026-01-01T04:00:00Z", "2026-03-08T06:00:00Z", "2026-03-09T06:00:00Z")
    ]
    groups = [["ML01", "ML02", "ML03"], ["B00", "B01", "B05"], ["B02", "B03", "B04"], ["B06"]]
    import pandas as pd

    details = []
    verified_provenance = set()
    count = 0
    interval_count = 0
    max_difference = 0.0
    fallback_count = 0
    for version, evidence, origin in populations:
        for models in groups:
            request = ForecastRequest(
                origin_utc=origin,
                model_version=version,
                model_ids=models,
                horizons=[1, 3, 6, 24],
                zones={"all": True},
                include_uncertainty=models[0] == "ML01",
            )
            with s.resources.admit(heavy=True):
                computed, meta = s.forecasts.compute(request)
            replay_request = ReplayQuery(
                evidence_id=evidence,
                origin_start_utc=origin,
                origin_end_utc=iso(pd.Timestamp(origin) + pd.Timedelta(hours=1)),
                model_ids=",".join(models),
                horizons="1,3,6,24",
                all_zones=True,
                include_uncertainty=request.include_uncertainty,
            )
            with s.resources.admit():
                retained, _ = s.evidence.replay(replay_request)

            def key(r):
                return (r["zone_id"], r["model_id"], r["horizon_hours"], r["origin_utc"])

            expected = {key(r): r for r in retained["points"]}
            assert len(expected) == len(computed["points"])
            for row in computed["points"]:
                saved = expected[key(row)]
                for field in (
                    "model_bundle_sha256",
                    "model_version",
                    "target_start_utc",
                    "native_prediction_available",
                    "prediction_available",
                    "fallback_used",
                    "fallback_id",
                    "prediction_status",
                ):
                    assert row[field] == saved[field], (key(row), field, row[field], saved[field])
                for field in ("prediction", "native_prediction", "raw_prediction"):
                    if field == "raw_prediction" and saved[field] is None:
                        continue
                    a, b = row[field], saved[field]
                    assert (a is None) == (b is None), (key(row), field)
                    if a is not None:
                        tolerance = 0 if row["model_id"].startswith("B") else 1e-6
                        np.testing.assert_allclose(
                            a, b, rtol=tolerance, atol=tolerance, err_msg=str((key(row), field))
                        )
                        max_difference = max(max_difference, abs(a - b))
                if saved["clipped"] is not None:
                    assert row["clipped"] == saved["clipped"]
                if saved["history_timestamp_utc"] is not None:
                    assert row["history_timestamp_utc"] == saved["history_timestamp_utc"]
                    assert row["history_age_hours"] == saved["history_age_hours"]
                for provenance in (row["provenance_id"], saved["provenance_id"]):
                    if provenance not in verified_provenance:
                        s.catalog.verify(provenance)
                        verified_provenance.add(provenance)
                count += 1
                fallback_count += int(row["fallback_used"])
            for row, saved in zip(computed["uncertainty"], retained["uncertainty"], strict=True):
                assert row["zone_id"] == saved["zone_id"]
                assert row["model_bundle_sha256"] == saved["model_bundle_sha256"]
                assert row["interval_available"] == saved["interval_available"]
                assert row["raw_crossing"] == saved["raw_crossing"]
                for field in ("raw", "constrained", "final"):
                    np.testing.assert_allclose(
                        row["quantiles"][field], saved["quantiles"][field], rtol=1e-6, atol=1e-6
                    )
                    max_difference = max(
                        max_difference,
                        max(
                            abs(a - b)
                            for a, b in zip(
                                row["quantiles"][field], saved["quantiles"][field], strict=True
                            )
                        ),
                    )
                interval_count += 1
            details.append(
                {
                    "version": version,
                    "evidence_id": evidence,
                    "origin_utc": origin,
                    "models": models,
                    "points": len(computed["points"]),
                    "intervals": len(computed["uncertainty"]),
                    "context_ids": meta["context_provenance_ids"],
                }
            )
            print(version, origin, models, "matched", flush=True)
    report = {
        "status": "passed",
        "point_rows": count,
        "point_batches": 6 * 10 * 4,
        "interval_triples": interval_count,
        "raw_quantile_values": interval_count * 3,
        "fallback_rows": fallback_count,
        "maximum_absolute_difference": max_difference,
        "statistical_tolerance": "exact",
        "ML_atol": 1e-6,
        "ML_rtol": 1e-6,
        "populations": details,
        "limitations": (
            "Six origins, all263 zones; no full evaluation population, "
            "fitting or metric reconstruction."
        ),
    }
    path = Path("data/processed/phase05-backend-verification-v1/parity.json")
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "populations"}, indent=2))
    s.close()


if __name__ == "__main__":
    verify()
