"""Frozen cross-year schedules and shared causal caches, without legacy changes."""

import json
from pathlib import Path

import pandas as pd

from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.features import build_features, feature_contract, registry
from flowcast.forecasting.ml_data import (
    DATASET_VERSION,
    Dataset,
    Fold,
    InputScope,
    load_ml_panel,
    source_identity,
    verify_identity,
)
from flowcast.forecasting.ml_inference import load_freeze
from flowcast.forecasting.protocol import TIMEZONE, boundary
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.preprocessing.storage import file_digest

STAGE_B = Path("data/processed/phase04-stage-b-v1")
ROOT = Path("data/processed/phase04-stage-c-v1")
CANONICAL = Path("data/processed/phase02-remediation-2025-v1")
Q1 = Path("data/processed/phase04-baseline-2026-q1-v1")
FREEZE_HASH = "2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217"
A = Fold("A-historical", boundary("2025-01-01"), boundary("2025-09-01"), boundary("2026-01-01"))
B = Fold("B", boundary("2025-01-01"), boundary("2026-01-01"), boundary("2026-04-01"))


def accepted_freeze():
    path = STAGE_B / "experiment-freeze-v1"
    if file_digest(path / "configuration.json") != FREEZE_HASH:
        raise ValueError("Accepted freeze anchor mismatch")
    config, root = load_freeze(path)
    if (
        config["validation_selection"]["ml_winner"] != "ML03"
        or config["statistics"]["preselected"] != "B05"
        or config["feature_contract"]["feature_set"] != "F04"
    ):
        raise ValueError("Frozen summary discrepancy")
    return config, root


def panel_for(experiment="training"):
    scopes = [InputScope(CANONICAL, tuple(f"2025-{m:02}" for m in range(1, 13)))]
    if experiment == "B":
        scopes.append(InputScope(Q1, ("2026-01", "2026-02", "2026-03")))
    elif experiment not in ("training", "A"):
        raise ValueError("Unknown frozen input scope")
    return load_ml_panel(scopes, reference_override=Path("data/raw/taxi_zone_lookup.csv"))


def cache_paths(panel, root, horizon, start, end, *, settings=None, legacy=STAGE_B):
    """Reuse verified 2025 caches; publish only missing months, preserving unavailable rows."""
    settings = settings or PreprocessingSettings(temp_dir=Path("data/tmp/phase04-stage-c-spill"))
    result = []
    current = {
        k: v for p in panel.provenance["publications"] for k, v in p["consumed_hashes"].items()
    }
    periods = sorted(
        set(panel.local[(panel.times >= start) & (panel.times < end)].strftime("%Y-%m"))
    )
    for period in periods:
        old = (
            Path(legacy) / "features" / f"h{horizon:02}-{'F05' if horizon == 1 else 'F04'}" / period
        )
        destination = Path(root) / "features" / f"h{horizon:02}-F04" / period
        if (old / "manifest.json").exists():
            m = json.loads((old / "manifest.json").read_text())
            verify_identity(m["source_identity"])
            hashes = {
                k: v
                for p in m["input_provenance"]["publications"]
                for k, v in p["consumed_hashes"].items()
            }
            if m["horizon"] != horizon or any(current.get(k) != v for k, v in hashes.items()):
                raise ValueError("Legacy cache input/horizon mismatch")
            if file_digest(old / "features.parquet") != m["sha256"]:
                raise ValueError("Legacy cache hash mismatch")
            result.append(old / "features.parquet")
            continue
        month = pd.Timestamp(period + "-01", tz=TIMEZONE)
        targets = panel.times[
            (panel.times >= month.tz_convert("UTC"))
            & (panel.times < (month + pd.offsets.MonthBegin()).tz_convert("UTC"))
            & (panel.times >= panel.times[0] + pd.Timedelta(hours=horizon))
        ]
        context_start = max(panel.times[0], targets[0] - pd.Timedelta(hours=horizon + 671))
        context_end = targets[-1] - pd.Timedelta(hours=horizon)
        context_periods = set(
            panel.local[(panel.times >= context_start) & (panel.times <= context_end)].strftime(
                "%Y-%m"
            )
        )
        hashes = {k: v for k, v in current.items() if k.split("/")[1] in context_periods}
        if (destination / "manifest.json").exists():
            m = json.loads((destination / "manifest.json").read_text())
            verify_identity(m["source_identity"])
            if (
                m["context_inputs"] != hashes
                or m["horizon"] != horizon
                or file_digest(destination / "features.parquet") != m["sha256"]
            ):
                raise ValueError("Cross-year feature cache identity mismatch")
        else:
            destination.mkdir(parents=True, exist_ok=False)
            frames = [
                build_features(
                    panel, chunk - pd.Timedelta(hours=horizon), horizon, "F04", settings=settings
                )
                for chunk in (targets[i : i + 168] for i in range(0, len(targets), 168))
            ]
            frame = pd.concat(frames, ignore_index=True)
            frame.to_parquet(destination / "features.parquet", index=False)
            write_json(
                destination / "manifest.json",
                {
                    "version": "phase04-cross-year-feature-base-v1",
                    "feature_set": "F04",
                    "horizon": horizon,
                    "period": period,
                    "rows": len(frame),
                    "context_inputs": hashes,
                    "reference_sha256": panel.provenance["publications"][0]["reference_sha256"],
                    "sha256": file_digest(destination / "features.parquet"),
                    "source_identity": source_identity(
                        [
                            "src/flowcast/forecasting/features.py",
                            "src/flowcast/forecasting/ml_stage_c_data.py",
                        ]
                    ),
                },
            )
        result.append(destination / "features.parquet")
    return result


def materialize(panel, paths, fold, role, horizon, *, evaluation_start=None):
    start = fold.fit_start if role == "training" else (evaluation_start or fold.fit_end)
    end = fold.fit_end if role == "training" else fold.evaluation_end
    lower = start if role == "training" else start + pd.Timedelta(hours=horizon - 1)
    columns = ["origin_utc", "target_timestamp_utc", "horizon_hours"] + [
        f.name for f in registry("F04")
    ]
    frames = [
        pd.read_parquet(
            p,
            columns=columns,
            filters=[("target_timestamp_utc", ">=", lower), ("target_timestamp_utc", "<", end)],
        )
        for p in paths
    ]
    frame = pd.concat(frames, ignore_index=True)
    positions = panel.times.get_indexer(frame.target_timestamp_utc)
    zones = pd.Index(panel.zones).get_indexer(frame.zone_id)
    if (positions < 0).any() or (zones < 0).any():
        raise ValueError("Feature keys absent from historical input grid")
    labels = frame[["zone_id", "origin_utc", "horizon_hours", "target_timestamp_utc"]].copy()
    labels["actual"] = pd.array(panel.values[positions, zones], dtype="Int64")
    for name, array in (
        ("target_available", panel.available),
        ("source_coverage_available", panel.coverage),
        ("dst_ambiguous", panel.ambiguous),
    ):
        labels[name] = array[positions, zones]
    excluded = int((~labels.target_available).sum()) if role == "training" else 0
    if role == "training":
        keep = labels.target_available
        frame, labels = (
            frame.loc[keep].reset_index(drop=True),
            labels.loc[keep].reset_index(drop=True),
        )
    return Dataset(
        frame,
        labels,
        {
            "version": DATASET_VERSION,
            "protocol": "phase04-v1",
            "experiment_id": f"phase04-{fold.name}",
            "scope_version": "phase04-input-scope-v1",
            "feature_set": "F04",
            "feature_contract": feature_contract("F04"),
            "target_policy": "baseline",
            "fold": fold.name,
            "role": role,
            "fit_start": str(fold.fit_start),
            "fit_end": str(fold.fit_end),
            "target_start": str(start),
            "target_end": str(end),
            "horizon": horizon,
            "unavailable_training_labels_excluded": excluded,
            "boundary_excluded_keys": (horizon - 1) * len(panel.zones)
            if role == "evaluation"
            else 0,
            "input_provenance": panel.provenance,
        },
    ).validate()
