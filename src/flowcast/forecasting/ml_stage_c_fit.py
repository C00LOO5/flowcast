"""Exactly fifteen frozen full-2025 refits, appending the existing fit ledger."""

import gc
import threading
from pathlib import Path
from time import perf_counter

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.ml_common import verify_roundtrip
from flowcast.forecasting.ml_data import source_identity
from flowcast.forecasting.ml_stage_c_data import (
    ROOT,
    B,
    accepted_freeze,
    cache_paths,
    materialize,
    panel_for,
)
from flowcast.forecasting.ml_stage_c_ledger import tasks
from flowcast.forecasting.ml_stage_c_ridge import fit_bounded_ridge
from flowcast.forecasting.quantiles import QuantileConfig, fit_quantile, load_quantile
from flowcast.forecasting.resources import memory_snapshot
from flowcast.forecasting.ridge import RidgeConfig, load_ridge
from flowcast.forecasting.trees import TreeConfig, fit_tree, load_tree
from flowcast.preprocessing.storage import file_digest


def execute_refit(task, destination, root=ROOT):
    destination = Path(destination)
    config, _ = accepted_freeze()
    expected = {t["id"]: t for t in tasks(config)}
    if expected.get(task["id"]) != task:
        raise ValueError("Refit must exactly match frozen task")
    started = perf_counter()
    stop = threading.Event()
    storage = {"sampled_peak_spill_bytes": 0, "sampling_seconds": 0.05}

    def sample_storage():
        while not stop.wait(0.05):
            size = sum(
                p.stat().st_size
                for p in Path("data/tmp/phase04-stage-c-spill").rglob("*")
                if p.is_file()
            )
            storage["sampled_peak_spill_bytes"] = max(storage["sampled_peak_spill_bytes"], size)

    threading.Thread(target=sample_storage, daemon=True).start()
    panel = panel_for("training")  # The refit worker never loads 2026 observations or labels.
    paths = cache_paths(panel, root, task["horizon"], B.fit_start, B.fit_end)
    data = materialize(panel, paths, B, "training", task["horizon"])
    prepared = perf_counter()
    write_json(
        destination / "fit-start.json",
        {
            "at_utc": now(),
            "task": task,
            "training_rows": len(data.features),
            "metadata": data.metadata,
        },
    )
    family = task["model_id"]
    if family == "ML01":
        model = fit_bounded_ridge(data, RidgeConfig(**task["configuration"]))
        loader = load_ridge
        iterations = max(model.fitting["iterations"])
    elif family == "U01":
        model = fit_quantile(
            data, QuantileConfig(**task["configuration"]), config["development_selection"]["ML02"]
        )
        loader = load_quantile
        iterations = model.fitting["selected_iteration"]
    else:
        model = fit_tree(
            data,
            TreeConfig(**task["configuration"]),
            mode="fixed",
            iterations=task["iterations"],
            selection=config["development_selection"][family],
        )
        loader = load_tree
        iterations = model.fitting["selected_iteration"]
    fitted = perf_counter()
    check = data.features.iloc[-512:].copy()
    model.save(destination / "model", check)
    restored = loader(destination / "model")
    roundtrip = verify_roundtrip(model.predict(check), restored.predict(check))
    result = {
        "task": task,
        "status": "completed",
        "materialization_seconds": prepared - started,
        "fit_seconds": fitted - prepared,
        "total_worker_seconds": perf_counter() - started,
        "memory": memory_snapshot(),
        "training_rows": len(data.features),
        "fitted_matrix_shape": model.fitting["matrix_shape"],
        "selected_iteration": iterations,
        "roundtrip": roundtrip,
        "threads": 4,
        "input_provenance": panel.provenance,
        "convergence_status": "lsqr_tolerance"
        if family == "ML01"
        else model.fitting["stop_reason"],
        "model_manifest_sha256": file_digest(destination / "model/manifest.json"),
        "cache_bytes": sum(
            p.stat().st_size for p in (Path(root) / "features").rglob("*") if p.is_file()
        ),
        "residual_spill_bytes": sum(
            p.stat().st_size
            for p in Path("data/tmp/phase04-stage-c-spill").rglob("*")
            if p.is_file()
        ),
    }
    stop.set()
    result["temporary_storage"] = storage
    write_json(destination / "result.json", result)
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-refit-v1",
            "completed_at_utc": now(),
            "source_identity": source_identity(
                [
                    "src/flowcast/forecasting/ml_stage_c_fit.py",
                    "src/flowcast/forecasting/ml_stage_c_ridge.py",
                ]
            ),
            "artifact_hashes": {"result.json": file_digest(destination / "result.json")},
        },
    )
    del data, panel, model, restored
    gc.collect()
    return result
