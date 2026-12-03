"""Supervised new baseline publication; original 2025 publications stay unchanged."""

import json
import os
import sys
from pathlib import Path
from time import perf_counter

from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.ml_resources import run_bounded


def main():
    evidence = Path("data/tmp/phase04-stage-c/preprocessing")
    if "--child" not in sys.argv:
        report = run_bounded(
            [sys.executable, "-B", __file__, "--child"],
            evidence,
            seconds=3600,
            require_worker_pid=True,
        )
        print(json.dumps(report))
        raise SystemExit(0 if report["status"] == "completed" else 1)
    write_json(evidence / "worker-pid.json", {"pid": os.getpid()})
    from flowcast.forecasting.resources import memory_snapshot
    from flowcast.preprocessing.pipeline import preprocess
    from flowcast.preprocessing.settings import PreprocessingSettings

    start = perf_counter()
    path = preprocess(
        PreprocessingSettings(temp_dir=Path("data/tmp/phase04-stage-c-spill")),
        2026,
        [1, 2, 3],
        Path("data/processed/phase04-baseline-2026-q1-v1"),
        policies=("baseline",),
    )
    write_json(
        evidence / "result.json",
        {"publication": str(path), "seconds": perf_counter() - start, "memory": memory_snapshot()},
    )


if __name__ == "__main__":
    main()
