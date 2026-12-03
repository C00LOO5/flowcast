"""Predefined cumulative feature selection, without model/hyperparameter retuning."""

import json
from pathlib import Path

import pandas as pd

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.ml_selection import verified_records
from flowcast.preprocessing.storage import file_digest


def publish_ablation_selection(root):
    root = Path(root)
    records = verified_records(root, "ablation")
    if (
        {r["task"]["feature_set"] for r in records} != {f"F{i:02}" for i in range(1, 6)}
        or len(records) != 5
        or len({r["result"]["support_sha256"] for r in records}) != 1
        or any(r["task"]["model_id"] != "ML02" or r["task"]["horizon"] != 1 for r in records)
        or len(
            {
                (
                    r["task"]["candidate"],
                    r["task"]["iterations"],
                    json.dumps(r["task"]["selection"], sort_keys=True),
                )
                for r in records
            }
        )
        != 1
    ):
        raise ValueError(
            "Ablation requires exactly the five ML02 h1 feature sets on common support"
        )
    rows = []
    previous = None
    for entry in sorted(records, key=lambda e: e["task"]["feature_set"]):
        task, result = entry["task"], entry["result"]
        path = Path(entry["artifact_path"])
        metrics = pd.read_parquet(path / "metrics.parquet")
        pooled = metrics[metrics.aggregation == "pooled"].set_index("metric").value.to_dict()
        row = {
            "feature_set": task["feature_set"],
            **pooled,
            "features": result["raw_feature_dimensions"],
            "sample_count": result["sample_count"],
            "fit_seconds": result["fit_seconds"],
            "model_bytes": sum(p.stat().st_size for p in (path / "model").iterdir()),
            "coverage": result["clipping"][0]["final_available"] / result["evaluation_rows"],
            "absolute_improvement_from_previous": None
            if previous is None
            else previous - result["mae"],
            "relative_improvement_from_previous": None
            if previous is None or previous == 0
            else (previous - result["mae"]) / previous,
        }
        rows.append(row)
        previous = result["mae"]
    best = min(rows, key=lambda r: (r["mae"], r["feature_set"]))
    chosen = next(r for r in records if r["task"]["feature_set"] == best["feature_set"])
    destination = root / "ablation-selection-v1"
    destination.mkdir(exist_ok=False)
    pd.DataFrame(rows).to_csv(destination / "ablation.csv", index=False)
    write_json(
        destination / "selection.json",
        {
            "feature_set": best["feature_set"],
            "mae": best["mae"],
            "model_id": "ML02",
            "artifact_path": chosen["artifact_path"],
            "model_manifest_sha256": chosen["result"]["model_manifest_sha256"],
            "support_sha256": chosen["result"]["support_sha256"],
            "limitation": "ML02-led additions shared across families; no causal claim",
        },
    )
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-ablation-selection-v1",
            "completed_at_utc": now(),
            "artifact_hashes": {
                n: file_digest(destination / n) for n in ("selection.json", "ablation.csv")
            },
        },
    )
    return best
