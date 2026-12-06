"""Frozen Checkpoint C controls/data faults, one durable managed execution at a time."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from flowcast_app.config import Settings
from flowcast_app.forecast import now
from flowcast_app.operations.events import Configuration, encoded, instant, stamp
from flowcast_app.operations.interventions import InferenceFault, crash_hook
from flowcast_app.operations.limits import projection, revise, selected
from flowcast_app.operations.resources import size
from flowcast_app.operations.runner import Runner
from flowcast_app.service import Services

CONTROLS = {
    "R02": ("2026-02-01T05:00:00Z", "2026-03-01T05:00:00Z", "full-2025", 6003),
    "R03": ("2026-02-09T05:00:00Z", "2026-02-16T05:00:00Z", "full-2025", 6004),
    "R04": ("2025-11-01T04:00:00Z", "2025-11-03T04:00:00Z", "original-2025-jan-aug", 6005),
}
FAULTS = {"F01": "duplicates", "F02": "delays", "F03": "outage", "F04": "drops", "F05": "invalid"}
CRASHES = {
    "F06a": "before_ingestion",
    "F06b": "after_ingestion",
    "F06c": "before_publish",
    "F06d": "after_publish",
}
FAULTS.update({k: "crash_" + v for k, v in CRASHES.items()})
FAULTS.update({"F08": "inference", "F09c": "late_truth"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=list(CONTROLS) + list(FAULTS))
    parser.add_argument("--resume", help="Existing physical run identity; never reinitialize")
    parser.add_argument(
        "--revise-storage", action="store_true", help="Explicit paused-run conditional readmission"
    )
    parser.add_argument(
        "--segment-seconds",
        type=int,
        default=3600,
        help="Cooperative wall-time segment, 60..7200 seconds; resume full scope",
    )
    args = parser.parse_args()
    if not 60 <= args.segment_seconds <= 7200:
        parser.error("--segment-seconds must be60..7200")
    if args.revise_storage and not args.resume:
        parser.error("--revise-storage requires --resume")
    a, b, version, seed = CONTROLS.get(args.experiment, CONTROLS["R03"])
    config = Configuration(
        instant(a),
        instant(b),
        version=version,
        seed=seed,
        scenario=FAULTS.get(args.experiment, "none"),
    )
    root = Path.cwd()
    evidence = root / "data/processed/phase06c-verification-v1/experiments"
    evidence.mkdir(parents=True, exist_ok=True)
    attempt = evidence / f"{args.experiment}-{uuid4().hex}.json"
    record = {
        "experiment": args.experiment,
        "classification": "exposed historical operational evaluation",
        "started_actual_utc": now(),
        "configuration": asdict(config),
        "simulation_identity": config.identity,
        "scenario_identity": config.scenario_id,
        "storage_policy": asdict(selected(config)),
        "projection": projection(config),
        "state": "preflight",
        "run": args.resume,
    }

    def save():
        attempt.write_text(encoded(record), encoding="utf-8")

    save()
    services = Services(Settings(temp_relative="data/tmp/phase06c-spill"))
    runner, store = Runner(services), None
    started = perf_counter()
    try:
        store = runner.host.open(args.resume) if args.resume else runner.create(config)
        if store.config != config:
            raise ValueError("Frozen experiment configuration does not match resumed run")
        if args.revise_storage:
            record["storage_readmission"] = revise(store, runner.budgets)
        record.update(
            run=store.info()["run"], state="running", anchors=json.loads(store.info()["anchors"])
        )
        save()
        print(
            encoded(
                {
                    "experiment": args.experiment,
                    "run": store.info()["run"],
                    "evidence": str(attempt),
                }
            ),
            flush=True,
        )
        segment_started = perf_counter()
        if args.experiment == "F08":
            runner.engine = InferenceFault(runner.engine, store)

        def capture_crash(evidence):
            record.update(state="crash_injected", crash=evidence)
            save()

        fault = (
            crash_hook(store, runner.budgets, CRASHES[args.experiment], capture_crash)
            if args.experiment in CRASHES
            else lambda stage: None
        )
        result = runner.run(
            store,
            fault=fault,
            stop=lambda: perf_counter() - segment_started >= args.segment_seconds,
        )
        store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        record.update(
            state=result["state"],
            execution=result,
            resources=runner.measurements,
            end_clock=stamp(store.info()["clock"]),
            database_bytes=store.path.stat().st_size,
            run_bytes=size(store.path.parent),
        )
        record["populations"] = {
            table: store.db.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
            for table in (
                "expected",
                "schedule",
                "deliveries",
                "accepted",
                "snapshots",
                "jobs",
                "predictions",
                "outcomes",
                "windows",
                "monitor_inputs",
                "monitor_evidence",
                "episodes",
                "transitions",
            )
        }
        record["monitoring_reasons"] = dict(
            store.db.execute("SELECT reason,count(*) FROM monitor_evidence GROUP BY reason")
        )
        record["outcome_status"] = dict(
            store.db.execute("SELECT status,count(*) FROM outcomes GROUP BY status")
        )
        record["alert_states"] = dict(
            store.db.execute("SELECT state,count(*) FROM episodes GROUP BY state")
        )
        print(encoded(record), flush=True)
    except Exception as exc:
        failure = getattr(runner, "failed_creation", None)
        record.update(
            state="failed" if store is None else store.info()["state"],
            error={"type": type(exc).__name__, "message": str(exc)[:1000]},
            failed_creation=failure,
        )
        if failure is not None:
            record["run"] = failure["run"]
        raise
    finally:
        record.update(ended_actual_utc=now(), total_wall_seconds=perf_counter() - started)
        if store:
            record.update(
                run=store.info()["run"],
                durable_state=store.info()["state"],
                durable_clock=stamp(store.info()["clock"]),
                database_bytes=store.path.stat().st_size,
            )
            store.close()
        record.setdefault("resources", runner.budgets.close())
        services.close()
        save()


if __name__ == "__main__":
    main()
