"""Sequential Stage B fits with an explicit ledger and corrected worker supervision."""

import argparse
import json
import os
import sys
from pathlib import Path

from flowcast.forecasting.experiment_ledger import FitLedger, write_json
from flowcast.forecasting.ml_resources import run_bounded


def tasks_development():
    for fold in ("D1", "D2"):
        for model in ("ML01", "ML02", "ML03"):
            for candidate in ("R01", "R02", "R03") if model == "ML01" else ("T1", "T2", "T3"):
                yield {
                    "id": f"development-{fold}-{model}-{candidate}",
                    "purpose": "development",
                    "model_id": model,
                    "candidate": candidate,
                    "fold": fold,
                    "feature_set": "F03",
                    "horizon": 1,
                }


def tasks_for_phase(root, phase):
    if phase == "development":
        yield from tasks_development()
        return
    selection_root = Path(root) / "development-selection-v1"
    from flowcast.preprocessing.storage import file_digest

    manifest = json.loads((selection_root / "manifest.json").read_text())
    if (
        file_digest(selection_root / "selection.json")
        != manifest["artifact_hashes"]["selection.json"]
    ):
        raise ValueError("Development selection identity mismatch")
    selected = json.loads((selection_root / "selection.json").read_text())
    if phase == "ablation":
        configurations = [("ML02", f"F{i:02}", 1, None) for i in range(1, 6)]
    else:
        ablation_root = Path(root) / "ablation-selection-v1"
        m = json.loads((ablation_root / "manifest.json").read_text())
        if file_digest(ablation_root / "selection.json") != m["artifact_hashes"]["selection.json"]:
            raise ValueError("Ablation selection identity mismatch")
        features = json.loads((ablation_root / "selection.json").read_text())["feature_set"]
        if phase == "quantile":
            configurations = [("U01", features, 1, alpha) for alpha in (0.1, 0.5, 0.9)]
        elif phase == "point":
            configurations = [(model, features, 1, None) for model in ("ML01", "ML03")]
            configurations += [
                (model, features, h, None) for h in (3, 6, 24) for model in ("ML01", "ML02", "ML03")
            ]
        else:
            raise ValueError("Unsupported Stage B phase")
    for model, features, horizon, alpha in configurations:
        inherited = selected["ML02" if model == "U01" else model]
        task_id = f"{phase}-A-{model}-{features}-h{horizon:02}"
        if alpha is not None:
            task_id += f"-q{int(alpha * 100):02}"
        yield {
            "id": task_id,
            "purpose": phase,
            "model_id": model,
            "candidate": inherited["candidate"],
            "fold": "A",
            "feature_set": features,
            "horizon": horizon,
            "alpha": alpha,
            "iterations": inherited.get("fixed_iterations"),
            "selection": inherited,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/processed/phase04-stage-b-v1"))
    parser.add_argument(
        "--dataset", type=Path, default=Path("data/processed/phase02-remediation-2025-v1")
    )
    parser.add_argument("--limit", type=int, default=37)
    parser.add_argument(
        "--phase", choices=["development", "ablation", "quantile", "point"], default="development"
    )
    parser.add_argument("--task", type=Path)
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args()
    if args.child:
        # Handshake precedes heavy imports, including pandas and sklearn.
        destination = args.task.parent / "execution"
        (destination / "worker-pid.tmp").write_text(json.dumps({"pid": os.getpid()}))
        (destination / "worker-pid.tmp").replace(destination / "worker-pid.json")
        from flowcast.forecasting.stage_b import execute_fit

        execute_fit(json.loads(args.task.read_text()), destination, args.root, args.dataset)
        return
    args.root.mkdir(parents=True, exist_ok=True)
    ledger = FitLedger(args.root / "fit-ledger.json")
    completed = 0
    for task in tasks_for_phase(args.root, args.phase):
        existing = ledger.read()["entries"].get(task["id"])
        if existing:
            if existing["status"] != "completed":
                raise ValueError("Unresolved earlier attempt; no automatic retry")
            continue
        if completed >= args.limit:
            break
        task_root = args.root / "fits" / task["id"]
        task_root.mkdir(parents=True, exist_ok=False)
        write_json(task_root / "task.json", task)
        ledger.reserve(task)
        command = [
            sys.executable,
            "-B",
            str(Path(__file__)),
            "--child",
            "--task",
            str(task_root / "task.json"),
            "--root",
            str(args.root),
            "--dataset",
            str(args.dataset),
        ]
        try:
            report = run_bounded(
                command, task_root / "execution", seconds=3600, require_worker_pid=True
            )
        except RuntimeError:
            report = json.loads((task_root / "execution/preflight.json").read_text())
        result_path = task_root / "execution/result.json"
        if result_path.exists():
            report["result"] = json.loads(result_path.read_text())
        ledger.finish(task["id"], report)
        print(
            json.dumps(
                {
                    "task": task["id"],
                    "status": report["status"],
                    "wall_seconds": report.get("wall_seconds"),
                    "result": {
                        k: v
                        for k, v in report.get("result", {}).items()
                        if k in ("mae", "fit_seconds", "training_rows", "memory")
                    },
                }
            ),
            flush=True,
        )
        if report["status"] != "completed":
            raise SystemExit(1)
        completed += 1
        if (args.root / "pause-after-current").exists():
            print("Scheduler paused after completed fit; no next allocation reserved.", flush=True)
            break


if __name__ == "__main__":
    main()
