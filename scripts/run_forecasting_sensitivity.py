"""Frozen-parameter validation sensitivity; no additional model selection."""

import json
import time
from pathlib import Path

import pandas as pd

from flowcast.forecasting.data import load_panel
from flowcast.forecasting.resources import memory_snapshot
from flowcast.forecasting.sensitivity import paired_results
from flowcast.forecasting.settings import HORIZONS, ForecastSettings
from flowcast.preprocessing.pipeline import code_provenance
from flowcast.preprocessing.storage import file_digest


def main(configuration, destination):
    root = Path(destination)
    root.mkdir()
    frozen = json.loads(Path(configuration).read_text())
    started = time.perf_counter()
    baseline = load_panel(ForecastSettings(), through_month=10)
    r3 = load_panel(ForecastSettings(), "r3", through_month=10)
    if baseline.provenance["manifest_sha256"] != frozen["data_manifest_sha256"]:
        raise ValueError("Frozen input identity mismatch")
    metrics = []
    counts = []
    for h in HORIZONS:
        left, right, _, table, count = paired_results(
            baseline, r3, "validation", h, frozen["selected_alpha"]
        )
        if left.failed.any() or right.failed.any():
            raise ValueError("Sensitivity model failure")
        metrics.append(table)
        counts.append(count)
        print(f"Paired validation horizon {h} complete", flush=True)
    pd.concat(metrics, ignore_index=True).to_csv(root / "metrics.csv", index=False)
    pd.concat(counts, ignore_index=True).to_csv(root / "coverage.csv", index=False)
    record = {
        "configuration_sha256": file_digest(Path(configuration)),
        "seconds": time.perf_counter() - started,
        "memory": memory_snapshot(),
        "code": code_provenance(),
        "input_provenance": {"baseline": baseline.provenance, "r3": r3.provenance},
        "note": "Retrospective R3 inputs; baseline scoring targets and scales; no retuning",
    }
    (root / "execution.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "input_provenance"}))


if __name__ == "__main__":
    import sys

    main(sys.argv[1], sys.argv[2])
