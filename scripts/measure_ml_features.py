"""Bounded January feature/dataset measurement; never trains or reads evaluation months."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from flowcast.forecasting.ml_data import (
    FOLDS,
    InputScope,
    dataset_batches,
    load_ml_panel,
    publish_dataset,
)
from flowcast.forecasting.resources import memory_snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--dataset", type=Path, default=Path("data/processed/phase02-remediation-2025-v1")
    )
    args = parser.parse_args()
    started = perf_counter()
    panel = load_ml_panel([InputScope(args.dataset, ("2025-01",))])
    loaded = perf_counter()
    batches = dataset_batches(
        panel, FOLDS["D1"], "training", feature_set="F05", target_end="2025-02-01T05:00Z"
    )
    manifest = publish_dataset(batches, args.destination)
    report = {
        "measurement": "bounded January 2025, all 263 zones, F05, h1, 168-hour chunks",
        "load_seconds": loaded - started,
        "feature_publication_seconds": perf_counter() - loaded,
        "total_seconds": perf_counter() - started,
        "memory": memory_snapshot(),
        "rows": sum(p["rows"] for p in manifest["parts"]),
        "features": 64,
        "parts": len(manifest["parts"]),
        "experimental_fits": 0,
        "artifact_bytes": sum(p.stat().st_size for p in args.destination.rglob("*") if p.is_file()),
        "limitation": "Lifetime peak RSS includes loading/publication; not full-scale evidence",
    }
    evidence = Path("data/tmp/phase04-stage-a")
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / f"{args.destination.name}-measurement.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report))


if __name__ == "__main__":
    main()
