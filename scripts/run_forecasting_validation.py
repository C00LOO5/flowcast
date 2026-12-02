"""Development evidence only: never load November/December scoring targets."""

import json
import time
from pathlib import Path

import pandas as pd

from flowcast.forecasting.analysis import calendar_errors, evaluate, plot_metrics, select_model
from flowcast.forecasting.backtesting import run_backtest
from flowcast.forecasting.data import load_panel
from flowcast.forecasting.metrics import seasonal_scales
from flowcast.forecasting.models import select_alpha
from flowcast.forecasting.protocol import BOUNDS
from flowcast.forecasting.resources import memory_snapshot
from flowcast.forecasting.settings import HORIZONS, MODELS, PROTOCOL_VERSION, ForecastSettings
from flowcast.preprocessing.pipeline import code_provenance
from flowcast.preprocessing.storage import file_digest


def main(destination):
    root = Path(destination)
    root.mkdir()
    started = time.perf_counter()
    panel = load_panel(ForecastSettings(), through_month=10)
    train = panel.times < BOUNDS["training"][1]
    validation = panel.times >= BOUNDS["validation"][0]
    selection = select_alpha(
        panel.values[train], panel.times[train], panel.values[validation], panel.times[validation]
    )
    scales = seasonal_scales(panel.values[train])
    tables = []
    counts = []
    calendars = []
    for h in HORIZONS:
        result = run_backtest(panel, "validation", h, selection["selected_alpha"])
        if result.failed.any():
            raise ValueError("Validation model failures require remediation")
        actual = panel.values[result.target_indices]
        table, count = evaluate(result, actual, scales, panel.zones, "baseline")
        tables.append(table)
        counts.append(count)
        calendars.append(calendar_errors(result, panel, actual))
        print(f"Validation horizon {h} complete", flush=True)
    metrics = pd.concat(tables, ignore_index=True)
    metrics.to_csv(root / "metrics.csv", index=False)
    pd.concat(counts, ignore_index=True).to_csv(root / "coverage.csv", index=False)
    pd.concat(calendars, ignore_index=True).to_csv(root / "calendar-errors.csv", index=False)
    metrics[metrics.aggregation == "per_zone"].merge(
        panel.geography, left_on="zone_id", right_index=True, how="left"
    ).to_parquet(root / "zone-metrics.parquet", index=False)
    plot_metrics(metrics, root / "validation-mae.png")
    frozen = {
        "protocol_version": PROTOCOL_VERSION,
        "specification_version": "0.1",
        "selected_alpha": selection["selected_alpha"],
        "alpha_selection": selection,
        "selected_model": select_model(metrics),
        "models": list(MODELS),
        "horizons": list(HORIZONS),
        "final_refit": False,
        "target_policy": "baseline",
        "input_policies": ["baseline", "r3"],
        "mase_lag_hours": 168,
        "selection_metric": "pooled_common_fallback_assisted_validation_mae_h1",
        "bounds": {k: [str(t) for t in v] for k, v in BOUNDS.items()},
        "data_manifest_sha256": panel.provenance["manifest_sha256"],
        "validation_consumed_hashes": panel.provenance["consumed_hashes"],
        "code": code_provenance(),
        "source_hashes": {
            p.as_posix(): file_digest(p) for p in Path("src/flowcast/forecasting").glob("*.py")
        },
        "frozen_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "limitations": [
            "Timely hourly observations assumed",
            "Full-year EDA included test months",
            "Retrospective R3 availability unproven",
            "Coverage is a proxy",
        ],
    }
    (root / "frozen-configuration.json").write_text(json.dumps(frozen, indent=2), encoding="utf-8")
    record = {
        "seconds": time.perf_counter() - started,
        "memory": memory_snapshot(),
        "frozen_configuration_sha256": file_digest(root / "frozen-configuration.json"),
    }
    (root / "execution.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "selected_alpha": frozen["selected_alpha"],
                "selected_model": frozen["selected_model"],
                **record,
            }
        )
    )


if __name__ == "__main__":
    import sys

    main(sys.argv[1])
