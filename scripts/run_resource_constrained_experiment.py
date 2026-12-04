"""Protocol030 managed operator; no arbitrary periods, models or resource relaxations."""

import argparse
import json
import subprocess
import tracemalloc
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from flowcast_app.config import Settings
from flowcast_app.forecast import now
from flowcast_app.operations import scopes
from flowcast_app.operations.events import encoded, stamp
from flowcast_app.operations.experiment_policy import SCENARIOS, Case, load
from flowcast_app.operations.interventions import InferenceFault, crash_hook
from flowcast_app.operations.limits import projection
from flowcast_app.operations.runner import Runner
from flowcast_app.service import Services
from operational_diagnostics import Diagnostics

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "data/processed/phase06c-resource-constrained-v1"
R02 = "4462215a1cc94d7f810a00546142bb5c"
STAGES = {
    "F06a": "before_ingestion",
    "F06b": "after_ingestion",
    "F06c": "before_publish",
    "F06d": "after_publish",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["primary", *SCENARIOS])
    parser.add_argument("--resume")
    parser.add_argument("--install-scope", action="store_true")
    parser.add_argument("--segment-seconds", type=int, default=3600)
    parser.add_argument("--trace-origins", type=int, choices=range(4), default=0)
    args = parser.parse_args()
    if not 60 <= args.segment_seconds <= 7200:
        parser.error("Segment must be60..7200 seconds")
    if args.install_scope and args.case != "primary":
        parser.error("Only the existing primary run accepts its fixed continuation scope")
    if args.case == "F07":
        parser.error("F07 requires the separate real command-race driver")
    if args.case == "primary" and args.resume not in (None, R02):
        parser.error("Primary must preserve the accepted R02 physical identity")
    EVIDENCE.mkdir(exist_ok=True)
    attempts = EVIDENCE / "attempts"
    attempts.mkdir(exist_ok=True)
    attempt = uuid4().hex
    path = attempts / f"{args.case}-{attempt}.json"
    record = {
        "protocol": scopes.PROTOCOL,
        "case": args.case,
        "actual_started_utc": now(),
        "source_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "amendment_commit": "bd8b443b8a2194f208d54c8f5dc39eb399e7e10f",
        "classification": "exposed historical operational evaluation",
        "state": "preflight",
        "run": args.resume or (R02 if args.case == "primary" else None),
        "trace_origins_requested": args.trace_origins,
        "timing_caveat": "tracemalloc, when enabled, adds profiling overhead",
    }

    def save():
        path.write_text(encoded(record), encoding="utf-8")

    save()
    diagnostic = Diagnostics(attempts / f"{args.case}-{attempt}-resources.jsonl")
    services = store = runner = None
    began = perf_counter()
    try:
        services = Services(Settings(temp_relative="data/tmp/phase06c-resource-constrained-spill"))
        runner = Runner(services)
        if args.case == "primary":
            store = runner.host.open(R02)
            if args.install_scope:
                record["scope"] = scopes.install(store)
            elif scopes.load(store) is None:
                raise ValueError("Explicit installation of the prospective scope required")
            record["scope"] = scopes.load(store)
            record["admission_projection"] = scopes.estimate(store)
        else:
            case = Case(args.case)
            store = (
                runner.host.open(args.resume)
                if args.resume
                else runner.create(case.config, case=case)
            )
            if load(store) != case:
                raise ValueError("Resumed experiment case mismatch")
            record["event_policy"] = case.definition
            record["event_policy_identity"] = case.identity
            record["admission_projection"] = projection(case.config)
        record.update(
            run=store.info()["run"],
            configuration=json.loads(store.info()["config"]),
            anchors=json.loads(store.info()["anchors"]),
            state="running",
            before_origins=store.db.execute("SELECT count(*) FROM snapshots").fetchone()[0],
        )
        diagnostic.store_path = store.path
        diagnostic.record("before_execution")
        save()
        print(encoded({"case": args.case, "run": record["run"], "attempt": str(path)}), flush=True)
        if args.case == "F08":
            runner.engine = InferenceFault(runner.engine, store)

        def crash(evidence):
            record.update(state="crash_injected", crash=evidence)
            diagnostic.record("owned_crash_boundary")
            diagnostic.close()
            save()

        fault = (
            crash_hook(store, runner.budgets, STAGES[args.case], crash)
            if args.case in STAGES
            else lambda stage: None
        )
        if args.trace_origins:
            tracemalloc.start(1)
        traced = 0
        last_clock = None
        segment_began = perf_counter()

        def stop():
            nonlocal traced, last_clock
            info = store.info()
            if tracemalloc.is_tracing() and info["phase"] == 7 and info["clock"] != last_clock:
                last_clock = info["clock"]
                traced += 1
                diagnostic.record("quiescent_origin")
                if traced >= args.trace_origins:
                    tracemalloc.stop()
                    diagnostic.record("tracing_disabled")
            return perf_counter() - segment_began >= args.segment_seconds

        result = runner.run(store, fault=fault, stop=stop)
        record.update(state=result["state"], execution=result)
    except BaseException as exc:
        record["error"] = {"type": type(exc).__name__, "message": str(exc)[:1000]}
        if runner is not None:
            record["failed_creation"] = getattr(runner, "failed_creation", None)
            if record["failed_creation"] is not None:
                record.update(run=record["failed_creation"]["run"], state="failed")
        raise
    finally:
        if tracemalloc.is_tracing():
            diagnostic.record("tracing_stopped_at_exit")
            tracemalloc.stop()
        diagnostic.close()
        if runner is not None:
            record["resources"] = getattr(runner, "measurements", runner.budgets.close())
        if store is not None:
            info = store.info()
            record.update(
                state=info["state"],
                reason=info["reason"],
                clock=stamp(info["clock"]),
                phase=info["phase"],
                populations={
                    t: store.db.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
                    for t in (
                        "snapshots",
                        "jobs",
                        "predictions",
                        "deliveries",
                        "accepted",
                        "outcomes",
                        "windows",
                        "monitor_evidence",
                        "episodes",
                        "transitions",
                    )
                },
                outcome_status=dict(
                    store.db.execute("SELECT status,count(*) FROM outcomes GROUP BY status")
                ),
            )
            record["wal_checkpoint"] = list(
                store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
            )
            database = store.path
            store.close()
            record["settled_database_bytes"] = database.stat().st_size
            wal = Path(str(database) + "-wal")
            record["terminal_wal_bytes"] = wal.stat().st_size if wal.exists() else 0
        if services is not None:
            services.close()
        record.update(actual_ended_utc=now(), total_wall_seconds=perf_counter() - began)
        save()
        print(encoded(record), flush=True)


if __name__ == "__main__":
    main()
