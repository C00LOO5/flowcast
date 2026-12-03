"""Phase 04 input scopes, fold-safe datasets and transparent source identities."""

import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from flowcast.config import PROJECT_ROOT
from flowcast.forecasting.data import SCHEMA, Panel, validate_frame
from flowcast.forecasting.features import build_features, feature_contract, registry
from flowcast.forecasting.protocol import TIMEZONE, boundary
from flowcast.preprocessing.inputs import ZoneReference, validate_reference
from flowcast.preprocessing.storage import file_digest

PROTOCOL = "phase04-v1"
DATASET_VERSION = "phase04-dataset-v1"
KEY = ["zone_id", "origin_utc", "horizon_hours"]


def source_identity(paths, root=PROJECT_ROOT):
    root = Path(root).resolve()
    records = {}
    for relative in paths:
        path = (root / relative).resolve()
        if (
            Path(relative).is_absolute()
            or not path.is_relative_to(root)
            or str(relative) in records
        ):
            raise ValueError("Invalid source identity path")
        raw = path.read_bytes()
        raw.decode("utf-8")
        records[str(relative)] = {
            "exact": hashlib.sha256(raw).hexdigest(),
            "normalized": hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(),
        }
    if not records:
        raise ValueError("Empty source identity")
    git = {}
    try:
        for name, command in (
            ("revision", ["rev-parse", "HEAD"]),
            ("tree", ["rev-parse", "HEAD^{tree}"]),
            ("dirty", ["status", "--porcelain"]),
        ):
            git[name] = subprocess.check_output(
                ["git", "-C", str(root), *command], text=True, stderr=subprocess.DEVNULL
            ).strip()
        git["dirty"] = bool(git["dirty"])
    except (OSError, subprocess.CalledProcessError):
        git = {"revision": None, "tree": None, "dirty": None}
    return {
        "version": "source-identity-v1",
        "normalization": "utf8-crlf-to-lf-v1",
        "files": records,
        "git": git,
        "python": sys.version,
        "versions": {name: version(name) for name in ("duckdb", "numpy", "pandas", "pyarrow")},
    }


def verify_identity(identity, root=PROJECT_ROOT):
    if (
        identity.get("version") != "source-identity-v1"
        or identity.get("normalization") != "utf8-crlf-to-lf-v1"
    ):
        raise ValueError("Unsupported source identity")
    current = source_identity(identity["files"], root)
    outcomes = {}
    for path, hashes in identity["files"].items():
        now = current["files"][path]
        if now["exact"] == hashes["exact"]:
            outcomes[path] = "exact"
        elif now["normalized"] == hashes["normalized"]:
            outcomes[path] = "portable_line_endings"
        else:
            raise ValueError(f"Source identity mismatch: {path}")
    return outcomes


@dataclass(frozen=True)
class InputScope:
    root: Path
    periods: tuple[str, ...]


def load_ml_panel(scopes, *, reference_override=None):
    """Consume explicit baseline partitions; original manifests are never mutated."""
    pieces, all_times, provenance = [], [], []
    reference_digest = None
    contract = ZoneReference()
    for scope in scopes:
        root = Path(scope.root)
        manifest_path = root / "manifest.json"
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        periods = tuple(scope.periods)
        if (
            m["schema_version"] != 1
            or m["coverage_policy"] != "adr-010-citywide-positive"
            or m["settings"]["timezone"] != TIMEZONE
            or "baseline" not in m["output_policies"]
            or not periods
            or periods != tuple(sorted(set(periods)))
            or not set(periods) <= {v["period"] for v in m["months"]}
        ):
            raise ValueError("Invalid versioned input scope")
        ref = m["reference"]
        reference = (
            Path(reference_override) if reference_override is not None else Path(ref["path"])
        )
        digest = file_digest(reference)
        if (
            digest != ref["sha256"]
            or ref["snapshot"] != contract.snapshot
            or set(ref["expected_ids"]) != contract.expected_ids
            or set(ref["special_ids"]) != contract.special_ids
            or (reference_digest is not None and digest != reference_digest)
        ):
            raise ValueError("Reference digest/snapshot mismatch")
        reference_digest = digest
        zones = np.array(validate_reference(reference), dtype=np.int32)
        hashes = {}
        for period in periods:
            start = pd.Timestamp(period + "-01", tz=TIMEZONE)
            if start.strftime("%Y-%m") != period:
                raise ValueError("Noncanonical source period")
            times = pd.date_range(
                start, start + pd.offsets.MonthBegin(), freq="h", inclusive="left"
            ).tz_convert("UTC")
            relative = f"baseline/{period}/utc.parquet"
            path = root / relative
            hashes[relative] = file_digest(path)
            if m["artifact_hashes"].get(relative) != hashes[relative]:
                raise ValueError("Consumed partition digest mismatch")
            table = pq.read_table(path)
            if table.column_names != list(SCHEMA) or any(
                table.schema.field(k).type != v for k, v in SCHEMA.items()
            ):
                raise ValueError("UTC partition schema mismatch")
            pieces.append(validate_frame(table.to_pandas(), times, zones, "baseline"))
            all_times.append(times)
        provenance.append(
            {
                "root": str(root.resolve()),
                "periods": list(periods),
                "manifest_sha256": file_digest(manifest_path),
                "consumed_hashes": hashes,
                "reference_original": ref["path"],
                "reference_resolved": str(reference),
                "reference_sha256": digest,
            }
        )
    if not pieces:
        raise ValueError("Empty input scope")
    times = all_times[0].append(all_times[1:])
    if not times.equals(pd.date_range(times[0], times[-1], freq="h")):
        raise ValueError("Input scope has overlapping or discontinuous UTC periods")
    geography = pd.read_csv(reference, keep_default_na=False).set_index("LocationID").loc[zones]
    values, available, coverage, ambiguous = (
        np.concatenate([piece[i] for piece in pieces]) for i in range(4)
    )
    return Panel(
        times,
        times.tz_convert(TIMEZONE).tz_localize(None),
        zones,
        values,
        available,
        coverage,
        ambiguous,
        "baseline",
        {"version": "phase04-input-scope-v1", "publications": provenance},
        geography,
    )


@dataclass(frozen=True)
class Fold:
    name: str
    fit_start: pd.Timestamp
    fit_end: pd.Timestamp
    evaluation_end: pd.Timestamp


FOLDS = {
    "D1": Fold("D1", boundary("2025-01-01"), boundary("2025-06-01"), boundary("2025-07-01")),
    "D2": Fold("D2", boundary("2025-01-01"), boundary("2025-07-01"), boundary("2025-08-01")),
    "A": Fold("A", boundary("2025-01-01"), boundary("2025-09-01"), boundary("2025-11-01")),
}


@dataclass
class Dataset:
    features: pd.DataFrame
    labels: pd.DataFrame
    metadata: dict

    def validate(self):
        f, y, m = self.features, self.labels, self.metadata
        expected = ["origin_utc", "target_timestamp_utc", "horizon_hours"]
        expected += [v.name for v in registry(m["feature_set"])]
        if (
            m.get("version") != DATASET_VERSION
            or m.get("target_policy") != "baseline"
            or m.get("protocol") != PROTOCOL
            or m["role"] not in ("training", "evaluation")
            or list(f.columns) != expected
            or len(f) != len(y)
            or f.empty
            or f[KEY].duplicated().any()
            or not f[KEY].equals(y[KEY])
            or not f.target_timestamp_utc.equals(y.target_timestamp_utc)
        ):
            raise ValueError("Invalid dataset identity, schema or keys")
        if (
            not f.horizon_hours.isin([1, 3, 6, 24]).all()
            or not (f.horizon_hours == m["horizon"]).all()
            or not (
                f.target_timestamp_utc == f.origin_utc + pd.to_timedelta(f.horizon_hours, unit="h")
            ).all()
            or not np.array_equal(y.actual.notna(), y.target_available)
            or (y.actual.dropna() < 0).any()
            or not (y.target_available == (y.source_coverage_available & ~y.dst_ambiguous)).all()
        ):
            raise ValueError("Invalid target/horizon/availability semantics")
        start, end = pd.Timestamp(m["target_start"]), pd.Timestamp(m["target_end"])
        if not ((f.target_timestamp_utc >= start) & (f.target_timestamp_utc < end)).all():
            raise ValueError("Targets outside declared fitting/evaluation scope")
        if m["role"] == "training":
            if (
                not y.target_available.all()
                or (f.target_timestamp_utc >= pd.Timestamp(m["fit_end"])).any()
            ):
                raise ValueError("Training label unavailable by fitting cutoff")
        elif (f.origin_utc < pd.Timestamp(m["fit_end"]) - pd.Timedelta(hours=1)).any():
            raise ValueError("Parameters unavailable at evaluation issuance")
        for definition in registry(m["feature_set"]):
            if str(f[definition.name].dtype) != definition.dtype:
                raise ValueError(f"Feature dtype mismatch: {definition.name}")
        numeric = f[[v.name for v in registry(m["feature_set"]) if v.dtype == "float32"]]
        if np.isinf(numeric.to_numpy()).any():
            raise ValueError("Infinite feature value")
        return self


def dataset_batches(
    panel,
    fold,
    role,
    horizon=1,
    feature_set="F05",
    *,
    chunk_hours=168,
    target_start=None,
    target_end=None,
    settings=None,
):
    """Yield one horizon and bounded origin batch; fitting labels are joined afterwards."""
    if role not in ("training", "evaluation") or horizon not in (1, 3, 6, 24) or chunk_hours < 1:
        raise ValueError("Invalid dataset request")
    lower = fold.fit_start if role == "training" else fold.fit_end
    upper = fold.fit_end if role == "training" else fold.evaluation_end
    start = lower if target_start is None else pd.Timestamp(target_start)
    end = upper if target_end is None else pd.Timestamp(target_end)
    if not lower <= start < end <= upper:
        raise ValueError("Requested targets outside approved fold")
    eligible_start = max(start, panel.times[0] + pd.Timedelta(hours=horizon))
    if role == "evaluation":
        eligible_start = max(eligible_start, fold.fit_end + pd.Timedelta(hours=horizon - 1))
    targets = panel.times[(panel.times >= eligible_start) & (panel.times < end)]
    for i in range(0, len(targets), chunk_hours):
        chunk = targets[i : i + chunk_hours]
        f = build_features(
            panel, chunk - pd.Timedelta(hours=horizon), horizon, feature_set, settings=settings
        )
        tpos = panel.times.get_indexer(f.target_timestamp_utc)
        zpos = pd.Index(panel.zones).get_indexer(f.zone_id)
        y = f[KEY + ["target_timestamp_utc"]].copy()
        y["actual"] = pd.array(panel.values[tpos, zpos], dtype="Int64")
        for name, array in (
            ("target_available", panel.available),
            ("source_coverage_available", panel.coverage),
            ("dst_ambiguous", panel.ambiguous),
        ):
            y[name] = array[tpos, zpos]
        excluded = int((~y.target_available).sum()) if role == "training" else 0
        if role == "training":
            keep = y.target_available
            f, y = f.loc[keep].reset_index(drop=True), y.loc[keep].reset_index(drop=True)
        if f.empty:
            continue
        metadata = {
            "version": DATASET_VERSION,
            "protocol": PROTOCOL,
            "experiment_id": "phase04-development",
            "scope_version": "phase04-input-scope-v1",
            "feature_set": feature_set,
            "feature_contract": feature_contract(feature_set),
            "target_policy": "baseline",
            "fold": fold.name,
            "role": role,
            "fit_start": str(fold.fit_start),
            "fit_end": str(fold.fit_end),
            "target_start": str(start),
            "target_end": str(end),
            "horizon": horizon,
            "boundary_excluded_keys": (horizon - 1) * len(panel.zones)
            if role == "evaluation"
            else 0,
            "unavailable_training_labels_excluded": excluded,
            "input_provenance": panel.provenance,
        }
        yield Dataset(f, y, metadata).validate()


def _sequence(batch, previous):
    signature = {
        k: v for k, v in batch.metadata.items() if k != "unavailable_training_labels_excluded"
    }
    lower, upper = batch.features.origin_utc.min(), batch.features.origin_utc.max()
    if previous is not None and (lower <= previous[0] or signature != previous[1]):
        raise ValueError("Overlapping or inconsistent dataset parts")
    return upper, signature


def publish_dataset(batches, destination):
    """Publish bounded parts without concatenating horizons or overwriting evidence."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    parts = []
    previous = None
    for i, batch in enumerate(batches):
        batch.validate()
        previous = _sequence(batch, previous)
        hashes = {}
        for name, frame in (("features", batch.features), ("labels", batch.labels)):
            relative = f"{i:04}-{name}.parquet"
            frame.to_parquet(destination / relative, index=False)
            hashes[relative] = file_digest(destination / relative)
        parts.append({"metadata": batch.metadata, "rows": len(batch.features), "hashes": hashes})
    if not parts:
        raise ValueError("Cannot publish an empty dataset")
    manifest = {
        "version": DATASET_VERSION,
        "parts": parts,
        "source_identity": source_identity(
            ["src/flowcast/forecasting/features.py", "src/flowcast/forecasting/ml_data.py"]
        ),
    }
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def read_dataset(destination):
    destination = Path(destination)
    manifest = json.loads((destination / "manifest.json").read_text(encoding="utf-8"))
    if manifest["version"] != DATASET_VERSION:
        raise ValueError("Unsupported dataset publication")
    verify_identity(manifest["source_identity"])
    expected = {"manifest.json"} | {k for p in manifest["parts"] for k in p["hashes"]}
    if {str(p.relative_to(destination)) for p in destination.iterdir()} != expected:
        raise ValueError("Dataset publication inventory mismatch")
    previous = None
    for part in manifest["parts"]:
        frames = []
        for relative, digest in part["hashes"].items():
            path = (destination / relative).resolve()
            if not path.is_relative_to(destination.resolve()) or file_digest(path) != digest:
                raise ValueError("Dataset artifact digest mismatch")
        for name in ("features", "labels"):
            relative = next(k for k in part["hashes"] if k.endswith(f"-{name}.parquet"))
            frames.append(pd.read_parquet(destination / relative))
        batch = Dataset(*frames, part["metadata"]).validate()
        previous = _sequence(batch, previous)
        if len(batch.features) != part["rows"]:
            raise ValueError("Dataset row count mismatch")
        yield batch
