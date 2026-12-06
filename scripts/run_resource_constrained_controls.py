"""Protocol030 F07 real paused-run controls and exclusive competing-start evidence."""

import argparse
import json
import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from flowcast_app.config import Settings
from flowcast_app.errors import AppError
from flowcast_app.forecast import now
from flowcast_app.operations.events import encoded
from flowcast_app.operations.experiment_policy import Case
from flowcast_app.operations.runner import Runner
from flowcast_app.operations.state import Store
from flowcast_app.service import Services
from operational_diagnostics import Diagnostics
from run_resource_constrained_experiment import EVIDENCE
from verify_resource_constrained_experiment import final_fault, open_run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", required=True)
    args = parser.parse_args()
    control, _ = open_run(args.control)
    assert control.execute("SELECT state FROM state").fetchone()[0] == "completed"
    attempt = uuid4().hex
    path = EVIDENCE / "attempts" / f"F07-{attempt}.json"
    record = {
        "case": "F07",
        "protocol": "phase06-resource-constrained-v1",
        "control": args.control,
        "actual_started_utc": now(),
        "source_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "classification": "real-artifact commands/parity; separate initialized contender retained",
    }
    diagnostic = Diagnostics(path.with_name(path.stem + "-resources.jsonl"))
    services = Services(Settings(temp_relative="data/tmp/phase06c-resource-constrained-spill"))
    runner = Runner(services)
    case = Case("F07")
    store = contender = None
    began = perf_counter()

    def save():
        path.write_text(encoded(record), encoding="utf-8")

    try:
        store = runner.create(case.config, case=case)
        record.update(
            run=store.info()["run"],
            event_policy=case.definition,
            event_policy_identity=case.identity,
        )
        diagnostic.store_path = store.path
        save()

        def pause(stage):
            if stage != "before_ingestion" or record.get("pause_results"):
                return
            revision = store.info()["revision"]
            first = store.command("F07-pause", revision, "pause")
            second = store.command("F07-pause", revision, "pause")
            assert first == second
            conflicts = []
            for identity, action in [("F07-pause", "stop"), ("F07-stale", "pause")]:
                try:
                    store.command(identity, revision, action)
                    raise AssertionError("Expected409 command conflict")
                except AppError as exc:
                    assert exc.status == 409
                    conflicts.append(exc.code)
            record["pause_results"] = {
                "first": first,
                "duplicate": second,
                "conflicts": conflicts,
                "revision_before": revision,
            }
            save()

        first = runner.run(store, fault=pause)
        assert first["state"] == "paused"
        assert store.db.execute("SELECT count(*) FROM snapshots").fetchone()[0] == 1
        contender = runner.create(case.config, case=case)
        candidates = [store.info()["run"], contender.info()["run"]]
        record["contender"] = candidates[1]
        barrier = threading.Barrier(2)

        def compete(run):
            db = Store(runner.host.root / run / "run.sqlite")
            try:
                revision = db.info()["revision"]
                barrier.wait(timeout=10)
                with runner.host.lock:
                    runner.host.activate(run)
                    result = db.command("F07-race", revision, "resume")
                return {"run": run, "result": "running", "command": result}
            except AppError as exc:
                assert exc.status == 409
                return {"run": run, "result": exc.code}
            finally:
                db.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            race = list(pool.map(compete, candidates))
        assert [x["result"] for x in race].count("running") == 1
        assert [x["result"] for x in race].count("active_run_conflict") == 1
        assert race[0]["result"] == "running"  # Existing paused reservation cannot be stolen.
        record["race"] = race
        contender.command("F07-contender-stop", contender.info()["revision"], "stop")
        contender.change("stopped", "F07 initialized nonwinning contender; no forecast claim")
        record["contender_origins"] = contender.db.execute(
            "SELECT count(*) FROM snapshots"
        ).fetchone()[0]
        assert record["contender_origins"] == 0
        contender.close()
        contender = None
        code = (
            "import json,sys; from pathlib import Path; "
            "from flowcast_app.operations.state import Workspace; "
            "from flowcast_app.errors import AppError\n"
            "try: Workspace(Path.cwd())\n"
            "except AppError as e:\n print(json.dumps({'code':e.code})); "
            "sys.exit(0 if e.code=='workspace_owned' else 1)\n"
            "else: sys.exit(2)\n"
        )
        process = subprocess.run(
            [sys.executable, "-B", "-c", code],
            cwd=Path.cwd(),
            capture_output=True,
            text=True,
            timeout=30,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        assert process.returncode == 0, process.stderr
        record["host_exclusion"] = json.loads(process.stdout)
        save()
        result = runner.run(store)
        assert result["state"] == "completed"
        diagnostic.close()
        record["wal_checkpoint"] = list(
            store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        )
        record["verification"] = final_fault(store.db, control, "F07")
        record["state"] = "completed"
    except BaseException as exc:
        record["error"] = {"type": type(exc).__name__, "message": str(exc)}
        record["failed_creation"] = getattr(runner, "failed_creation", None)
        if store and store.info()["state"] == "running":
            store.recover()
        raise
    finally:
        diagnostic.close()
        record.update(
            actual_ended_utc=now(),
            total_wall_seconds=perf_counter() - began,
            resources=getattr(runner, "measurements", runner.budgets.close()),
        )
        if store:
            record.update(
                state=store.info()["state"],
                run=store.info()["run"],
                settled_database_bytes=store.path.stat().st_size,
            )
            store.close()
        if contender:
            contender.close()
        control.close()
        services.close()
        save()
        print(
            encoded(
                {
                    "case": "F07",
                    "run": record.get("run"),
                    "state": record.get("state"),
                    "attempt": str(path),
                    "error": record.get("error"),
                }
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
