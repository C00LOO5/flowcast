"""Publish bounded descriptive Phase04 tables/figures; never select or fit models."""

import json

import pandas as pd
from matplotlib.figure import Figure

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.ml_data import source_identity
from flowcast.forecasting.ml_inference import read_publication
from flowcast.forecasting.ml_stage_c_data import FREEZE_HASH, ROOT, STAGE_B
from flowcast.preprocessing.storage import file_digest


def markdown(frame):
    def value(x):
        if pd.isna(x):
            return "undefined"
        return f"{x:.6f}" if isinstance(x, float) else str(x)

    return "\n".join(
        [
            "| " + " | ".join(map(str, frame.columns)) + " |",
            "|" + "---|" * len(frame.columns),
            *[
                "| " + " | ".join(value(x) for x in row) + " |"
                for row in frame.itertuples(index=False, name=None)
            ],
        ]
    )


def main():
    destination = ROOT / "final-analysis-v1"
    destination.mkdir(exist_ok=False)
    periods = {
        "validation": STAGE_B / "final-validation-v1",
        "historical": ROOT / "historical-comparison-v1",
        "generalization": ROOT / "generalization-v1",
    }
    all_metrics = []
    interval = []
    activity = []
    comparisons = []
    for period, path in periods.items():
        read_publication(path)
        data = pd.read_parquet(path / "metrics.parquet")
        column = "mode" if period == "validation" else "scoring_mode"
        data = data[data[column] == "final_common"].copy()
        data["period"] = period
        all_metrics.append(data)
        if period == "validation":
            q = pd.read_parquet(STAGE_B / "uncertainty-validation-v1/metrics.parquet")
        else:
            q = pd.read_parquet(path / "uncertainty-metrics.parquet")
        interval.append(q[q.aggregation == "pooled"].assign(period=period))
        activity.append(q[q.aggregation == "activity"].assign(period=period))
        if period != "validation":
            comparisons.append(pd.read_parquet(path / "paired.parquet").assign(period=period))
    metrics = pd.concat(all_metrics, ignore_index=True)
    pooled = metrics[metrics.aggregation == "pooled"]
    pooled.to_csv(destination / "point-pooled.csv", index=False)
    metrics[metrics.aggregation == "macro"].to_csv(destination / "point-macro.csv", index=False)
    intervals = pd.concat(interval, ignore_index=True)
    intervals.to_csv(destination / "uncertainty-pooled.csv", index=False)
    pd.concat(activity, ignore_index=True).to_csv(
        destination / "uncertainty-activity.csv", index=False
    )
    pd.concat(comparisons, ignore_index=True).to_csv(
        destination / "paired-improvements.csv", index=False
    )
    tables = []
    retrospective = []
    for period in periods:
        subset = pooled[(pooled.period == period) & (pooled.metric == "mae")]
        table = subset.pivot(index="model_id", columns="horizon", values="value").reset_index()
        tables += [f"## {period}", "", markdown(table), ""]
        for h, group in subset[subset.model_id.str.startswith("B")].groupby("horizon"):
            best = group.sort_values(["value", "model_id"]).iloc[0]
            retrospective.append(
                {
                    "period": period,
                    "horizon": int(h),
                    "retrospective_best_observed_statistical": best.model_id,
                    "mae": float(best.value),
                    "preselected_comparator": "B05",
                    "primary_model": "ML03",
                }
            )
    (destination / "point-tables.md").write_text("\n".join(tables), encoding="utf-8")
    pd.DataFrame(retrospective).to_csv(
        destination / "retrospective-statistical-controls.csv", index=False
    )
    fig = Figure(figsize=(14, 4.5), layout="constrained")
    axes = fig.subplots(1, 3)
    for ax, period in zip(axes, periods, strict=True):
        for model in ("B05", "ML01", "ML02", "ML03"):
            group = pooled[
                (pooled.period == period) & (pooled.metric == "mae") & (pooled.model_id == model)
            ].sort_values("horizon")
            ax.plot(range(4), group.value, marker="o", label=model)
        ax.set(
            title=period,
            xlabel="Elapsed UTC horizon (hours)",
            ylabel="MAE (pickups/hour)",
            xticks=range(4),
            xticklabels=["1", "3", "6", "24"],
        )
        ax.grid(alpha=0.25)
    axes[-1].legend()
    fig.savefig(destination / "mae-by-period-horizon.png", dpi=150)
    fig = Figure(figsize=(8, 4.5), layout="constrained")
    ax = fig.subplots()
    for period, group in pd.concat(activity, ignore_index=True).groupby("period"):
        order = ["zero", "(0,1]", "(1,10]", ">10"]
        values = group.set_index("group").reindex(order)
        ax.plot(order, values.coverage, marker="o", label=period)
    ax.axhline(0.8, color="black", linestyle="--", label="nominal80%; not calibrated")
    ax.set(
        ylabel="Empirical inclusive interval coverage",
        xlabel="Training-defined activity group",
        ylim=(0, 1.05),
    )
    ax.legend()
    fig.savefig(destination / "interval-coverage-by-activity.png", dpi=150)
    ledger = json.loads((STAGE_B / "fit-ledger.json").read_text())
    resources = []
    for entry in ledger["entries"].values():
        if entry["task"]["purpose"] != "refit":
            continue
        result = entry["result"]
        resources.append(
            {
                "key": entry["task"]["key"],
                "training_rows": result["training_rows"],
                "preparation_seconds": result["materialization_seconds"],
                "fit_seconds": result["fit_seconds"],
                "supervised_wall_seconds": entry["wall_seconds"],
                "native_peak_rss_bytes": result["memory"]["peak_rss_bytes"],
                "sampled_peak_rss_bytes": entry["sampled_peak_rss_bytes"],
                "iterations": result["selected_iteration"],
                "convergence_status": result["convergence_status"],
                "roundtrip_max_abs": result["roundtrip"]["max_absolute_difference"],
            }
        )
    pd.DataFrame(resources).to_csv(destination / "refit-resources.csv", index=False)
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-final-analysis-v1",
            "completed_at_utc": now(),
            "freeze_sha256": FREEZE_HASH,
            "primary_model": "ML03",
            "preselected_comparator": "B05",
            "selection": "none; retrospective minima are descriptive only",
            "source_identity": source_identity(["scripts/analyze_ml_stage_c.py"]),
            "input_manifest_hashes": {
                period: file_digest(path / "manifest.json") for period, path in periods.items()
            },
            "artifact_hashes": {
                p.name: file_digest(p) for p in destination.iterdir() if p.is_file()
            },
        },
    )
    print(destination)


if __name__ == "__main__":
    main()
