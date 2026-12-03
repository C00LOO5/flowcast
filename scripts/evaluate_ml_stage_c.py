"""Supervised frozen evaluation/publication, with no training or selection."""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.ml_resources import run_bounded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=("A", "B", "publish-models"))
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args()
    evidence = Path("data/tmp/phase04-stage-c") / f"evaluation-{args.experiment}"
    if not args.child:
        report = run_bounded(
            [sys.executable, "-B", __file__, args.experiment, "--child"],
            evidence,
            seconds=3600,
            require_worker_pid=True,
        )
        print(json.dumps(report), flush=True)
        raise SystemExit(0 if report["status"] == "completed" else 1)
    write_json(evidence / "worker-pid.json", {"pid": os.getpid()})
    snapshot = Path("data/processed/phase04-stage-c-v1/code-snapshots") / args.experiment
    for name in (
        "src/flowcast/forecasting/ml_stage_c_evaluation.py",
        "src/flowcast/forecasting/ml_stage_c_reference.py",
    ):
        target = snapshot / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copyfile(name, target)
    from flowcast.forecasting.ml_stage_c_evaluation import (
        evaluate_experiment,
        publish_refitted_models,
    )
    from flowcast.forecasting.resources import memory_snapshot

    if args.experiment == "publish-models":
        publish_refitted_models()
    else:
        evaluate_experiment(args.experiment)
    write_json(evidence / "resource.json", memory_snapshot())


if __name__ == "__main__":
    main()
