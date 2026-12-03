"""Read-back verification and immutable development selection evidence."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.ml_data import source_identity
from flowcast.forecasting.ml_evaluation import assert_alignment, select_development
from flowcast.preprocessing.storage import file_digest


def verified_records(root, purpose):
    root = Path(root)
    ledger = json.loads((root / "fit-ledger.json").read_text())
    records = []
    for task_id, entry in ledger["entries"].items():
        if entry["task"]["purpose"] != purpose:
            continue
        if entry["status"] != "completed":
            raise ValueError("Unresolved experimental attempt blocks selection")
        path = root / "fits" / task_id / "execution"
        manifest = json.loads((path / "manifest.json").read_text())
        if file_digest(path / "result.json") != manifest["result_sha256"]:
            raise ValueError("Result publication identity mismatch")
        result = json.loads((path / "result.json").read_text())
        if result != entry["result"] or result["task"] != entry["task"]:
            raise ValueError("Ledger/result/task mismatch")
        for name, digest in manifest["artifact_hashes"].items():
            if file_digest(path / name) != digest:
                raise ValueError("Experiment artifact corrupted")
        if file_digest(path / "model/manifest.json") != result["model_manifest_sha256"]:
            raise ValueError("Fitted model identity mismatch")
        model = json.loads((path / "model/manifest.json").read_text())
        task, config = entry["task"], model["configuration"]
        if (
            model["model_id"] != task["model_id"]
            or config["horizon"] != task["horizon"]
            or model["fitting"]["dataset"]["feature_set"] != task["feature_set"]
            or (
                task["model_id"] == "ML01"
                and config["alpha"] != {"R01": 1, "R02": 100, "R03": 10000}[task["candidate"]]
            )
            or (task["model_id"] != "ML01" and config["candidate"] != task["candidate"])
            or (task["model_id"] == "U01" and config["alpha"] != task["alpha"])
        ):
            raise ValueError("Fitted configuration does not match candidate identity")
        reference_path = Path(result["reference"])
        if file_digest(reference_path / "manifest.json") != result["reference_sha256"]:
            raise ValueError("Comparison reference identity mismatch")
        reference_manifest = json.loads((reference_path / "manifest.json").read_text())
        if any(
            file_digest(reference_path / name) != digest
            for name, digest in reference_manifest["artifact_hashes"].items()
        ):
            raise ValueError("Comparison reference artifact corrupted")
        prediction = pd.read_parquet(path / "predictions.parquet")
        reference = pd.read_parquet(reference_path / "reference.parquet")
        assert_alignment(prediction, reference)
        support = reference.common_final_support.to_numpy()
        raw = prediction.raw_prediction.to_numpy()
        if (
            not prediction.prediction_available.all()
            or not np.array_equal(prediction.prediction, np.maximum(0, raw))
            or not np.array_equal(prediction.clipped, raw < 0)
        ):
            raise ValueError("Prediction constraint/coverage contract mismatch")
        errors = np.abs(
            prediction.prediction.to_numpy()[support]
            - reference.actual.to_numpy(dtype=float)[support]
        )
        if len(errors) != result["sample_count"] or not np.isclose(
            errors.sum(), result["absolute_error_sum"], atol=1e-8, rtol=0
        ):
            raise ValueError("Saved MAE selection evidence mismatch")
        records.append({**entry, "artifact_path": str(path)})
    return records


def publish_development_selection(root):
    root = Path(root)
    records = verified_records(root, "development")
    selected = select_development(records)
    destination = root / "development-selection-v1"
    destination.mkdir(exist_ok=False)
    rows = []
    for entry in records:
        r, task = entry["result"], entry["task"]
        rows.append(
            {
                **task,
                "mae": r["mae"],
                "sample_count": r["sample_count"],
                "absolute_error_sum": r["absolute_error_sum"],
                "training_rows": r["training_rows"],
                "evaluation_rows": r["evaluation_rows"],
                "fit_seconds": r["fit_seconds"],
                "wall_seconds": entry["wall_seconds"],
                "peak_rss_bytes": r["memory"]["peak_rss_bytes"],
                "selected_iteration": r["selected_iteration"],
                "artifact_path": entry["artifact_path"],
                "model_manifest_sha256": r["model_manifest_sha256"],
            }
        )
    pd.DataFrame(rows).to_csv(destination / "candidates.csv", index=False)
    write_json(destination / "selection.json", selected)
    (destination / "fit-ledger.json").write_bytes((root / "fit-ledger.json").read_bytes())
    write_json(
        destination / "manifest.json",
        {
            "version": "phase04-development-selection-v1",
            "completed_at_utc": now(),
            "selection_rule": "pooled two-fold constrained h1 MAE; exact ties by candidate ID",
            "source_identity": source_identity(
                [
                    "src/flowcast/forecasting/ml_evaluation.py",
                    "src/flowcast/forecasting/ml_selection.py",
                ]
            ),
            "artifact_hashes": {
                n: file_digest(destination / n)
                for n in ("selection.json", "candidates.csv", "fit-ledger.json")
            },
        },
    )
    return selected
