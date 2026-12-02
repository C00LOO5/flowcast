"""Bounded pre-expansion resource check; candidate scores are not final selection."""

import json
import time
from pathlib import Path

from flowcast.forecasting.data import load_panel
from flowcast.forecasting.models import select_alpha
from flowcast.forecasting.protocol import BOUNDS
from flowcast.forecasting.resources import memory_snapshot
from flowcast.forecasting.settings import ForecastSettings


def main(destination):
    started = time.perf_counter()
    panel = load_panel(ForecastSettings(), through_month=9)
    training = panel.times < BOUNDS["training"][1]
    val = panel.times >= BOUNDS["validation"][0]
    val_indices = val.nonzero()[0][:24]
    tick = time.perf_counter()
    result = select_alpha(
        panel.values[training, :16],
        panel.times[training],
        panel.values[val_indices, :16],
        panel.times[val_indices],
    )
    record = {
        "purpose": "bounded measurement, not final alpha selection",
        "zones": 16,
        "training_hours": int(training.sum()),
        "validation_hours": len(val_indices),
        "model_seconds": time.perf_counter() - tick,
        "total_seconds": time.perf_counter() - started,
        "memory": memory_snapshot(),
        "selection_diagnostic": result,
        "spill_bytes": 0,
        "spill_note": "Array-based loader/SES; no DuckDB spill connection used",
    }
    with Path(destination).open("x", encoding="utf-8") as file:
        json.dump(record, file, indent=2)
    print(json.dumps(record))


if __name__ == "__main__":
    import sys

    main(sys.argv[1])
