"""Run one explicitly budgeted Stage A experimental pilot, once per model family."""

import argparse
import json
import os
import sys
from pathlib import Path
from time import perf_counter

from flowcast.forecasting.ml_resources import run_bounded


def child(model_id, destination, dataset):
    (destination / "worker-pid.tmp").write_text(json.dumps({"pid": os.getpid()}))
    (destination / "worker-pid.tmp").replace(destination / "worker-pid.json")
    import pandas as pd

    from flowcast.forecasting.features import feature_contract, registry
    from flowcast.forecasting.ml_common import verify_roundtrip
    from flowcast.forecasting.ml_data import Dataset, read_dataset
    from flowcast.forecasting.resources import memory_snapshot
    from flowcast.forecasting.ridge import RidgeConfig, fit_ridge, load_ridge

    started = perf_counter()
    features, labels, metadata = [], [], None
    for batch in read_dataset(dataset):
        keep = (
            batch.features.target_timestamp_utc < pd.Timestamp("2025-01-16T05:00Z")
        ) & batch.features.zone_id.isin(range(1, 33))
        if not keep.any():
            break
        columns = ["origin_utc", "target_timestamp_utc", "horizon_hours"]
        columns += [f.name for f in registry("F03")]
        features.append(batch.features.loc[keep, columns])
        labels.append(batch.labels.loc[keep])
        metadata = {
            **batch.metadata,
            "feature_set": "F03",
            "feature_contract": feature_contract("F03"),
            "target_end": "2025-01-16T05:00:00+00:00",
        }
    data = Dataset(
        pd.concat(features, ignore_index=True), pd.concat(labels, ignore_index=True), metadata
    ).validate()
    prepared = perf_counter()
    if model_id == "ML01":
        model = fit_ridge(data, RidgeConfig(max_iter=200), pilot=True)
        loader = load_ridge
    else:
        from flowcast.forecasting.trees import TreeConfig, fit_tree, load_tree

        model = fit_tree(data, TreeConfig(model_id=model_id), mode="pilot", iterations=100)
        loader = load_tree
    fitted = perf_counter()
    check_features = data.features.iloc[:512]
    manifest = model.save(destination / "model", check_features)
    restored = loader(destination / "model")
    check = verify_roundtrip(model.predict(check_features), restored.predict(check_features))
    prediction = model.predict(data.features)
    report = {
        "model_id": model_id,
        "samples": len(data.features),
        "feature_set": "F03",
        "raw_feature_columns": len(registry("F03")),
        "zones": 32,
        "horizon": 1,
        "period": "January 1-15 2025, available labels; no accuracy selection",
        "preparation_seconds": prepared - started,
        "fit_seconds": fitted - prepared,
        "total_seconds": perf_counter() - started,
        "memory": memory_snapshot(),
        "clipped": int(prediction.clipped.sum()),
        "clipping_frequency": float(prediction.clipped.mean()),
        "coverage": float(prediction.prediction_available.mean()),
        "raw_min": float(prediction.raw_prediction.min()),
        "raw_max": float(prediction.raw_prediction.max()),
        "roundtrip": check,
        "fitting": model.fitting,
        "configuration": manifest["configuration"],
        "experimental_fits": 1,
        "limitation": "Training diagnostics, not validation accuracy",
    }
    (destination / "result.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "fitting"}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_id", choices=["ML01", "ML02", "ML03"])
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--dataset", type=Path, default=Path("data/processed/phase04-stage-a-january-v3")
    )
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.child:
        child(args.model_id, args.destination, args.dataset)
        return
    ledger_path = Path("data/tmp/phase04-stage-a/pilot-ledger.json")
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {}
    previous = ledger.get(args.model_id)
    if (previous is not None and previous["status"] != "blocked_preflight") or (
        previous is None and len(ledger) >= 3
    ):
        raise ValueError("Pilot allocation already attempted; no unapproved retry")
    history = (
        []
        if previous is None
        else [
            *previous.get("preflight_history", []),
            {k: v for k, v in previous.items() if k != "preflight_history"},
        ]
    )
    ledger[args.model_id] = {
        "status": "attempted",
        "destination": str(args.destination),
        "preflight_history": history,
    }
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    command = [
        sys.executable,
        "-B",
        str(Path(__file__)),
        args.model_id,
        str(args.destination),
        "--dataset",
        str(args.dataset),
        "--child",
    ]
    try:
        report = run_bounded(command, args.destination, require_worker_pid=True)
    except RuntimeError:
        report = json.loads((args.destination / "preflight.json").read_text())
    ledger[args.model_id].update(report)
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    print(json.dumps(report))
    if report["status"] != "completed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
