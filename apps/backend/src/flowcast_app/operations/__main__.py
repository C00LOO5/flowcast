"""Native headless operation; no download, fit, dashboard or drift side effects."""

import argparse
import json
from pathlib import Path
from uuid import uuid4

from flowcast_app.config import Settings
from flowcast_app.forecast import now
from flowcast_app.operations.control import control
from flowcast_app.operations.events import DAY, Configuration, encoded, instant, stamp
from flowcast_app.operations.runner import Runner
from flowcast_app.service import Services


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=["run", "resume", "step", "status", "pause", "stop", "backup", "restore"]
    )
    parser.add_argument("--start", default="2026-02-03T05:00:00Z")
    parser.add_argument("--end", help="Exclusive UTC end; defaults to start plus seven days")
    parser.add_argument("--run-id")
    parser.add_argument("--command-id")
    parser.add_argument("--expected-state-revision", type=int)
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--speed", type=int, choices=[0, 1, 60, 3600], default=0)
    parser.add_argument(
        "--version", choices=["full-2025", "original-2025-jan-aug"], default="full-2025"
    )
    args = parser.parse_args(argv)
    settings = Settings(
        **({"workspace": args.workspace} if args.workspace else {}),
        temp_relative="data/tmp/phase06",
    )
    if args.command in ("status", "pause", "stop"):
        if not args.run_id:
            parser.error("--run-id required")
        result, info = control(
            settings,
            args.run_id,
            args.command,
            args.command_id or uuid4().hex,
            args.expected_state_revision,
        )
        result.update(
            run_id=info["run"],
            simulation=True,
            mode="operational_simulation",
            interpretation="SIMULATED HISTORICAL OPERATION",
            generated_at_utc=now(),
            simulated_now_utc=stamp(info["clock"]),
        )
        print(json.dumps(result, indent=2))
        return 0
    services = Services(settings)
    store = None
    try:
        runner = Runner(services)
        if args.command == "run":
            store = runner.create(
                Configuration(
                    instant(args.start),
                    instant(args.end) if args.end else instant(args.start) + 7 * DAY,
                    version=args.version,
                )
            )
        elif args.command == "restore":
            if not args.destination:
                parser.error("--destination backup file required")
            store = runner.restore(args.destination.resolve())
        else:
            if not args.run_id:
                parser.error("--run-id required")
            store = runner.host.open(args.run_id)
        if args.command in ("run", "resume", "step"):
            result = runner.run(store, args.speed, args.command == "step")
            result["resources"] = runner.measurements
        elif args.command == "backup":
            if not args.destination:
                parser.error("--destination required")
            result = runner.backup(store, args.destination)
        else:
            result = {"state": store.info()["state"]}
        result["run_id"] = store.info()["run"]
        result.update(
            simulation=True,
            mode="operational_simulation",
            interpretation="SIMULATED HISTORICAL OPERATION",
            generated_at_utc=now(),
            simulated_now_utc=stamp(store.info()["clock"]),
        )
        if args.command in ("run", "resume", "step"):
            path = store.path.parent / f"execution-{uuid4().hex}.json"
            path.write_text(encoded(result), encoding="utf-8")
        print(json.dumps(result, indent=2))
        return 0
    finally:
        if store:
            store.close()
        services.close()


if __name__ == "__main__":
    raise SystemExit(main())
