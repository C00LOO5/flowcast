"""Sequential supervised frozen full-year refits; no tuning or 2026 fit access."""

import argparse
import json
import os
import sys
from pathlib import Path

from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.ml_resources import run_bounded, system_memory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=Path)
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()
    if args.task:
        destination = args.task.parent / "execution"
        write_json(destination / "worker-pid.json", {"pid": os.getpid()})
        from flowcast.forecasting.ml_stage_c_fit import execute_refit

        execute_refit(json.loads(args.task.read_text()), destination)
        return
    from flowcast.forecasting.ml_stage_c_ledger import (
        ROOT,
        STAGE_B,
        RefitLedger,
        accepted_configuration,
        tasks,
    )

    config, _ = accepted_configuration()
    ledger = RefitLedger(STAGE_B / "fit-ledger.json")
    count = 0
    for task in tasks(config):
        prior = ledger.read()["entries"].get(task["id"])
        if prior:
            if prior["status"] != "completed":
                raise ValueError("Earlier experimental attempt unresolved; no automatic retry")
            continue
        if count >= args.limit:
            break
        if system_memory() < 4 * 1024**3:
            raise RuntimeError("Insufficient preflight memory; no attempt allocated or fit started")
        destination = ROOT / "fits" / task["id"]
        destination.mkdir(parents=True, exist_ok=False)
        write_json(destination / "task.json", task)
        ledger.reserve(task)
        report = run_bounded(
            [sys.executable, "-B", __file__, "--task", str(destination / "task.json")],
            destination / "execution",
            seconds=3600,
            require_worker_pid=True,
        )
        if (destination / "execution/result.json").exists():
            report["result"] = json.loads((destination / "execution/result.json").read_text())
        ledger.finish(task["id"], report)
        print(json.dumps({"task": task["id"], **report}), flush=True)
        if report["status"] != "completed":
            raise SystemExit(1)
        count += 1
        if (ROOT / "pause-after-current").exists():
            break


if __name__ == "__main__":
    main()
