"""Reuse accepted historical controls; fit/replay fixed full-year controls once."""

import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.forecasting.metrics import seasonal_scales
from flowcast.forecasting.ml_evaluation import activity, assert_alignment
from flowcast.forecasting.ml_stage_c_data import STAGE_B, B
from flowcast.forecasting.models import BaselineState, Fitted, fit
from flowcast.preprocessing.storage import file_digest

PHASE03 = Path("data/processed/phase03-test-v1")
PHASE03_HASH = "0ca5ce6182d4f987b3fb0c7c2f47a45802bfddcf77468054ad6d14de2d83e5d7"


def reference_frame(panel, start, end, horizon, scales, groups):
    targets = panel.times[
        (panel.times >= start + pd.Timedelta(hours=horizon - 1)) & (panel.times < end)
    ]
    frame = pd.MultiIndex.from_product(
        [targets, panel.zones], names=["target_timestamp_utc", "zone_id"]
    ).to_frame(index=False)
    frame["origin_utc"] = frame.target_timestamp_utc - pd.Timedelta(hours=horizon)
    frame["horizon_hours"] = np.int16(horizon)
    index = panel.times.get_indexer(targets)
    frame["actual"] = pd.array(panel.values[index].ravel(), dtype="Int64")
    frame["target_available"] = panel.available[index].ravel()
    frame["source_coverage_available"] = panel.coverage[index].ravel()
    frame["dst_ambiguous"] = panel.ambiguous[index].ravel()
    frame["mase_scale"] = np.tile(scales, len(targets))
    frame["activity_group"] = np.tile(groups, len(targets))
    frame["borough"] = frame.zone_id.map(panel.geography.Borough)
    return frame


def supports(frame):
    valid = frame.target_available.to_numpy()
    frame["common_final_support"] = valid & np.isfinite(frame[[f"B{i:02}" for i in range(7)]]).all(
        axis=1
    )
    frame["common_native_support"] = valid & np.isfinite(
        frame[[f"B{i:02}_native" for i in range(7)]]
    ).all(axis=1)
    return frame


def historical_reference(panel, horizon, *, source=PHASE03, expected_hash=PHASE03_HASH):
    source = Path(source)
    if file_digest(source / "manifest.json") != expected_hash:
        raise ValueError("Accepted Phase03 publication identity mismatch")
    m = json.loads((source / "manifest.json").read_text())
    training = panel.times < pd.Timestamp("2025-09-01T04:00Z")
    scales, groups = seasonal_scales(panel.values[training]), activity(panel.values[training])
    saved = np.load(STAGE_B / "references/A-statistics-v1/statistics.npz", allow_pickle=False)
    if not np.allclose(scales, saved["mase_scales"], rtol=0, atol=0, equal_nan=True):
        raise ValueError("January-August training-only MASE scale mismatch")
    ref = reference_frame(
        panel,
        pd.Timestamp("2025-11-01T04:00Z"),
        pd.Timestamp("2026-01-01T05:00Z"),
        horizon,
        scales,
        groups,
    )
    counts, old_native, old_final = [], None, None
    for i in range(7):
        name = f"evaluation/test/baseline/h{horizon:02}-B{i:02}.parquet"
        if file_digest(source / name) != m["artifact_hashes"][name]:
            raise ValueError("Retained statistical evaluation artifact corrupted")
        frame = pd.read_parquet(source / name)
        assert_alignment(frame, ref)
        for column in ("actual", "target_available", "source_coverage_available", "dst_ambiguous"):
            if not np.array_equal(
                frame[column].to_numpy(dtype=float, na_value=np.nan),
                ref[column].to_numpy(dtype=float, na_value=np.nan),
                equal_nan=True,
            ):
                raise ValueError("Retained statistical targets/masks differ")
        if not np.allclose(frame.mase_scale, ref.mase_scale, rtol=0, atol=0, equal_nan=True):
            raise ValueError("Retained statistical metric scale mismatch")
        if frame.failure_code.notna().any():
            raise ValueError("Accepted statistical control has failures")
        ref[f"B{i:02}"] = frame.prediction.to_numpy()
        ref[f"B{i:02}_native"] = frame.native_prediction.to_numpy()
        ref[f"B{i:02}_fallback_code"] = (
            frame.fallback_id.map({"B05": 1, "B01": 2}).fillna(0).to_numpy(dtype=np.int8)
        )
        counts.append(int(frame.fallback_used.sum()))
        old_native, old_final = (
            frame.common_native_support.to_numpy(),
            frame.common_final_support.to_numpy(),
        )
    supports(ref)
    if not np.array_equal(old_native, ref.common_native_support) or not np.array_equal(
        old_final, ref.common_final_support
    ):
        raise ValueError("Historical common-support alignment differs from accepted controls")
    return ref, {
        "fallback_counts": counts,
        "source_manifest_sha256": expected_hash,
        "statistical_fit_calls": 0,
        "reuse": "Exact retained baseline keys/targets/scales/support verified",
    }


def generalization_references(panel, root, *, fold=B):
    root = Path(root)
    statistics = root / "statistics-B-v1"
    mask = (panel.times >= fold.fit_start) & (panel.times < fold.fit_end)
    training = panel.values[mask]
    started = perf_counter()
    if (statistics / "manifest.json").exists():
        m = json.loads((statistics / "manifest.json").read_text())
        if (
            m["fit_start"] != str(fold.fit_start)
            or m["fit_end"] != str(fold.fit_end)
            or m["input_provenance"] != panel.provenance["publications"][0]
            or m["alpha"] != 1.0
            or m["preselected"] != "B05"
        ):
            raise ValueError("Full-year statistical fitting scope mismatch")
        if file_digest(statistics / "statistics.npz") != m["artifact_hashes"]["statistics.npz"]:
            raise ValueError("Full-year statistical summaries corrupted")
        with np.load(statistics / "statistics.npz", allow_pickle=False) as arrays:
            fitted = Fitted(
                arrays["zone_mean"], arrays["calendar_mean"], fold.fit_end - pd.Timedelta(hours=1)
            )
            scales, groups = arrays["scales"], arrays["activity"]
    else:
        fitted = fit(training, panel.times[mask])
        scales, groups = seasonal_scales(training), activity(training)
        statistics.mkdir(parents=True, exist_ok=False)
        np.savez(
            statistics / "statistics.npz",
            zone_mean=fitted.zone_mean,
            calendar_mean=fitted.calendar_mean,
            scales=scales,
            activity=groups,
            zones=panel.zones,
        )
        write_json(
            statistics / "manifest.json",
            {
                "version": "phase04-statistical-refit-v1",
                "completed_at_utc": now(),
                "fit_start": str(fold.fit_start),
                "fit_end": str(fold.fit_end),
                "training_positions": int(mask.sum()),
                "alpha": 1.0,
                "preselected": "B05",
                "statistical_fit_calls": 1,
                "fit_seconds": perf_counter() - started,
                "input_provenance": panel.provenance["publications"][0],
                "artifact_hashes": {"statistics.npz": file_digest(statistics / "statistics.npz")},
            },
        )
    state = BaselineState(fitted, 1.0)
    refs = {
        h: reference_frame(panel, fold.fit_end, fold.evaluation_end, h, scales, groups)
        for h in (1, 3, 6, 24)
    }
    native = {h: np.full((7, len(ref)), np.nan) for h, ref in refs.items()}
    final = {h: np.full_like(value, np.nan) for h, value in native.items()}
    fallback = {h: np.zeros(7, dtype=int) for h in refs}
    fallback_codes = {h: np.zeros_like(value, dtype=np.int8) for h, value in native.items()}
    for timestamp, observation in zip(panel.times, panel.values, strict=True):
        state.update(timestamp, observation)
        if timestamp < fold.fit_end - pd.Timedelta(hours=1):
            continue
        step = int((timestamp - (fold.fit_end - pd.Timedelta(hours=1))) / pd.Timedelta(hours=1))
        for h, ref in refs.items():
            offset = step * len(panel.zones)
            if offset >= len(ref):
                continue
            target = timestamp + pd.Timedelta(hours=h)
            for i in range(7):
                p = state.predict(f"B{i:02}", target)
                if p.failed.any():
                    raise ValueError("Statistical comparator failure")
                native[h][i, offset : offset + len(panel.zones)] = p.native
                final[h][i, offset : offset + len(panel.zones)] = p.final
                fallback_codes[h][i, offset : offset + len(panel.zones)] = p.fallback
                fallback[h][i] += (p.fallback > 0).sum()
    for h, ref in refs.items():
        for i in range(7):
            ref[f"B{i:02}"] = final[h][i]
            ref[f"B{i:02}_native"] = native[h][i]
            ref[f"B{i:02}_fallback_code"] = fallback_codes[h][i]
        supports(ref)
    return refs, {
        h: {
            "fallback_counts": fallback[h].tolist(),
            "statistical_fit_calls": 1,
            "alpha": 1.0,
            "preselected": "B05",
        }
        for h in refs
    }
