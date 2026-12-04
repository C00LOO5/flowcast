"""Bounded synthetic SQLite process-crash contracts; not real-artifact F06 runs."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

from flowcast_app.operations import forecasting
from flowcast_app.operations.events import encoded
from flowcast_app.operations.interventions import CRASH_BOUNDARY, CRASH_STAGES, crash_hook
from flowcast_app.operations.resources import Budgets
from flowcast_app.operations.state import Store

# Reuse the explicit network-free synthetic engine/observations used by unit tests.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps/backend/tests"))
from test_operational_events import config, observation  # noqa: E402
from test_operational_forecasting import Engine  # noqa: E402
from test_operational_state import delivery  # noqa: E402


class FixtureEngine(Engine):
    def compute(self, *args):
        data, meta = super().compute(*args)
        for row in data["points"]:
            row["classification"] = "synthetic_fixture; not estimator output"
        return data, meta


def worker(path, stage, resume):
    cfg = config(
        "none" if stage == "control" else "crash_" + stage,
        horizons=(1,),
        uncertainty=False,
        seed=6004,
    )
    db = (
        Store(path / "fixture.sqlite")
        if resume
        else Store(
            path / "fixture.sqlite",
            cfg,
            {"classification": "synthetic_fixture"},
            "synthetic_fixture",
        )
    )
    budgets = Budgets(path, path / "spill")
    budgets.start()
    try:
        forecasting.initialize(db)
        if resume:
            db.recover()
        else:
            for zone in range(1, 264):
                o = observation("2026-02-10T04:00:00Z", zone=zone)
                db.prepare(o, [delivery(o)])
            db.checkpoint(CRASH_BOUNDARY, 0)
        db.change("running", "synthetic one-boundary contract")
        fault = (
            (lambda event: None)
            if stage == "control"
            else crash_hook(db, budgets, stage, lambda evidence: None)
        )
        budgets.check(db)
        fault("before_ingestion")
        db.receive(CRASH_BOUNDARY)
        fault("after_ingestion")
        engine = FixtureEngine()
        sid, panel = forecasting.seal(db, CRASH_BOUNDARY - 3600_000_000, engine.geography)
        forecasting.execute(db, engine, sid, panel, fault)
        db.checkpoint(CRASH_BOUNDARY, 7)
        db.change("paused", "synthetic contract complete, not seven-day replay")
        db.validate(full=True)
        digest = hashlib.sha256()
        count = 0
        for row in db.db.execute("SELECT id,payload FROM predictions ORDER BY id"):
            value = json.loads(row["payload"])
            value.pop("snapshot_id")
            digest.update(encoded([row["id"], value]).encode())
            count += 1
        jobs = list(db.db.execute("SELECT * FROM jobs"))
        for job in jobs:
            forecasting.verify_publication(db, job)
        result = {
            "classification": "synthetic_fixture; one boundary, h1, no trained model/U01",
            "stage": stage,
            "prediction_rows": count,
            "normalized_payload_sha256": digest.hexdigest(),
            "accepted_rows": db.db.execute("SELECT count(*) FROM accepted").fetchone()[0],
            "jobs": len(jobs),
            "resources": budgets.close(),
        }
        db.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        (path / "result.json").write_text(encoded(result), encoding="utf-8")
    finally:
        budgets.close()
        db.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--stage", choices=["control", *CRASH_STAGES])
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.worker:
        worker(args.worker, args.stage, args.resume)
        return
    root = Path.cwd()
    fixtures = root / "data/tmp" / ("phase06c-physical-crashes-" + uuid4().hex)
    fixtures.mkdir()
    results = []
    for stage in ("control", *CRASH_STAGES):
        path = fixtures / stage
        path.mkdir()
        command = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--worker",
            str(path),
            "--stage",
            stage,
        ]
        with (path / "worker.log").open("w", encoding="utf-8") as log:
            first = subprocess.run(
                command,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=60,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            assert first.returncode == (0 if stage == "control" else 73), (stage, first.returncode)
            if stage != "control":
                recovered = subprocess.run(
                    [*command, "--resume"],
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=60,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                )
                assert recovered.returncode == 0, (stage, recovered.returncode)
        result = json.loads((path / "result.json").read_text())
        assert (
            result["prediction_rows"] == 526
            and result["accepted_rows"] == 263
            and result["jobs"] == 1
        )
        results.append(
            {
                **result,
                "observed_first_exit": first.returncode,
                "fixture_path": path.relative_to(root).as_posix(),
            }
        )
    assert len({r["normalized_payload_sha256"] for r in results}) == 1
    result = {
        "classification": "synthetic durability contracts; real seven-day F06 unstarted",
        "same_normalized_payloads": True,
        "cases": results,
    }
    destination = root / "data/processed/phase06c-verification-v1/process-crash-contracts.json"
    with destination.open("x", encoding="utf-8") as target:
        json.dump(result, target, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
