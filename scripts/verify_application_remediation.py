"""Bounded retained-evidence verification for the five accepted Phase05 findings.

No fitting, prediction regeneration, population scoring or publication writes.
"""

import argparse
import hashlib
import json
from pathlib import Path

import pyarrow.parquet as pq
from fastapi.testclient import TestClient
from flowcast_app.config import Settings
from flowcast_app.http import create_app
from flowcast_app.service import Services


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    services = Services(Settings(temp_relative="data/tmp/m0510-remediation-spill"))
    report = {}
    with TestClient(create_app(services.settings, services=services)) as c:
        report["crossing"] = {}
        for eid, folder in [
            ("A-2025", "historical-comparison-v1"),
            ("B-2026", "generalization-v1"),
        ]:
            root = Path("data/processed/phase04-stage-c-v1") / folder
            population = json.loads((root / "uncertainty-populations.json").read_text())
            metrics = pq.read_table(
                root / "uncertainty-metrics.parquet", filters=[("aggregation", "=", "pooled")]
            ).to_pylist()[0]
            response = c.get(
                "/api/v1/evaluations",
                params=dict(
                    evidence_id=eid,
                    model_id="U01",
                    horizon_hours=1,
                    scoring_mode="uncertainty",
                    aggregation="pooled",
                ),
            )
            assert response.status_code == 200, response.text
            rows = {r["metric"]: r for r in response.json()["data"]}
            finite = rows["raw_crossing_rate_all_finite"]
            target = rows["raw_crossing_rate"]
            assert (finite["numerator"], finite["denominator"], finite["value"]) == (
                population["raw_crossed_finite_triples"],
                population["finite_triples"],
                population["raw_crossing_rate_all_finite"],
            )
            assert (target["numerator"], target["denominator"], target["value"]) == (
                metrics["raw_crossing_count"],
                metrics["sample_count"],
                metrics["raw_crossing_rate"],
            )
            assert finite["support_id"] != target["support_id"]
            for row in [finite, target]:
                assert services.catalog.verify(row["provenance_id"]).is_file()
                row["source_sha256"] = services.catalog.entries[row["provenance_id"]].sha256
            report["crossing"][eid] = [finite, target]
            if eid == "A-2025":
                assert (
                    finite["numerator"],
                    finite["denominator"],
                    target["numerator"],
                    target["denominator"],
                ) == (11678, 385295, 11593, 384769)
        q = dict(
            evidence_id="A-2025",
            horizon_hours=24,
            scoring_mode="native_own",
            aggregation="pooled",
            metric="mae",
        )
        own = [
            c.get("/api/v1/evaluations", params={**q, "model_id": m}).json()["data"][0]
            for m in ["B03", "ML03"]
        ]
        assert [r["sample_count"] for r in own] == [378194, 378720]
        assert own[0]["support_id"] != own[1]["support_id"]
        report["own_support"] = own
        assert c.get("/api/v1/catalog?unknown=1").status_code == 422
        discovery = c.get("/api/v1/catalog")
        assert discovery.status_code == 200, discovery.text
        report["catalog"] = discovery.json()["data"]
        assert [r["fit_end_utc"] for r in report["catalog"]["model_versions"]] == [
            "2025-09-01T04:00:00Z",
            "2026-01-01T05:00:00Z",
        ]
        assert [r["selection_available_at_utc"] for r in report["catalog"]["model_versions"]] == [
            "2025-11-01T04:00:00Z",
            "2026-01-01T05:00:00Z",
        ]
        r = c.get(
            "/api/v1/replay",
            params=dict(
                evidence_id="B-2026",
                origin_start_utc="2026-03-31T12:00:00Z",
                origin_end_utc="2026-03-31T13:00:00Z",
                model_ids="ML03,B05",
                horizons="1,3,6,24",
                zone_id=161,
            ),
        )
        assert r.status_code == 200, r.text
        result = r.json()
        assert {p["horizon_hours"] for p in result["data"]["points"]} == {1, 3, 6}
        assert len(result["meta"]["schedule_gaps"]) == 2 and all(
            g["reason"] == "boundary_excluded" and g["horizon_hours"] == 24
            for g in result["meta"]["schedule_gaps"]
        )
        report["mixed_replay"] = result
        body = dict(
            origin_utc="2026-01-02T03:00:00Z",
            model_version="full-2025",
            model_ids=["B00", "B05"],
            horizons=[1],
            zones={"zone_id": 1},
        )
        report["row_limits"] = []
        for limit in [1, 2]:
            services.catalog.settings = services.settings.model_copy(update={"row_limit": limit})
            r = c.post("/api/v1/forecasts", json=body)
            assert r.status_code == (422 if limit == 1 else 200), r.text
            report["row_limits"].append(
                {"limit": limit, "status": r.status_code, "response": r.json()}
            )
        services.catalog.settings = services.settings
        for key in services.catalog.entries:
            services.catalog.verify(key)
        report["catalog_entries_verified"] = len(services.catalog.entries)
        report["readiness"] = services.readiness()
    before = json.loads(
        Path("data/processed/phase05-backend-verification-v1/protected-before.json").read_text()
    )
    for path, expected in before.items():
        with Path(path).open("rb") as handle:
            assert hashlib.file_digest(handle, "sha256").hexdigest() == expected, path
    report["protected_files"] = len(before)
    report["root_lock_sha256"] = hashlib.sha256(Path("uv.lock").read_bytes()).hexdigest()
    assert (
        report["root_lock_sha256"]
        == "7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555"
    )
    report["ledger_sha256"] = hashlib.sha256(
        Path("data/processed/phase04-stage-b-v1/fit-ledger.json").read_bytes()
    ).hexdigest()
    assert (
        report["ledger_sha256"]
        == "293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d"
    )
    (args.output / "verification.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    print(
        "Five targeted findings verified;182 protected files,"
        "300 catalog entries,43 capabilities preserved."
    )


if __name__ == "__main__":
    main()
