"""Explicit canonical UTC loading, independent of raw-source reconstruction."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from flowcast.forecasting.protocol import TIMEZONE
from flowcast.forecasting.settings import ForecastSettings
from flowcast.preprocessing.inputs import ZoneReference, validate_reference
from flowcast.preprocessing.storage import file_digest

SCHEMA = {
    "timestamp_utc": pa.timestamp("us", tz="UTC"),
    "timestamp_local": pa.timestamp("us"),
    "zone_id": pa.int32(),
    "pickup_count": pa.int64(),
    "target_available": pa.bool_(),
    "dst_ambiguous": pa.bool_(),
    "source_coverage_available": pa.bool_(),
    "reconciliation_policy": pa.string(),
}


@dataclass
class Panel:
    times: pd.DatetimeIndex
    local: pd.DatetimeIndex
    zones: np.ndarray
    values: np.ndarray
    available: np.ndarray
    coverage: np.ndarray
    ambiguous: np.ndarray
    policy: str
    provenance: dict
    geography: pd.DataFrame


def validate_frame(frame, times, zones, policy):
    """Validate complete keys and value/mask semantics before reshaping."""
    expected = pd.MultiIndex.from_product([times, zones], names=["timestamp_utc", "zone_id"])
    indexed = frame.set_index(["timestamp_utc", "zone_id"]).sort_index()
    if not indexed.index.equals(expected):
        raise ValueError("Incomplete, duplicate or unexpected UTC zone-hour keys")
    local = np.repeat(times.tz_convert(TIMEZONE).tz_localize(None).to_numpy(), len(zones))
    # Repetition across zones is expected; ambiguity is a property of distinct UTC hours.
    hourly_local = times.tz_convert(TIMEZONE).tz_localize(None)
    ambiguous = np.repeat(hourly_local.duplicated(keep=False), len(zones))
    if not np.array_equal(indexed.timestamp_local.to_numpy(), local):
        raise ValueError("Local calendar does not match UTC")
    if indexed.drop(columns=["pickup_count"]).isna().any().any():
        raise ValueError("Null contract metadata")
    values = indexed.pickup_count.to_numpy(dtype=float, na_value=np.nan)
    available = indexed.target_available.to_numpy(dtype=bool)
    coverage = indexed.source_coverage_available.to_numpy(dtype=bool)
    if (
        not (indexed.reconciliation_policy == policy).all()
        or not np.array_equal(indexed.dst_ambiguous.to_numpy(), ambiguous)
        or not np.array_equal(available, coverage & ~ambiguous)
        or not np.array_equal(np.isfinite(values), available)
        or np.any(values[available] < 0)
    ):
        raise ValueError("Invalid policy, target, coverage or DST semantics")
    shape = (len(times), len(zones))
    return tuple(x.reshape(shape) for x in (values, available, coverage, ambiguous))


def load_panel(settings: ForecastSettings, policy="baseline", through_month=12) -> Panel:
    if policy not in ("baseline", "r3") or through_month not in range(1, 13):
        raise ValueError("Invalid policy or month scope")
    root = settings.dataset
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (
        manifest["schema_version"] != 1
        or manifest["coverage_policy"] != "adr-010-citywide-positive"
        or manifest["settings"]["timezone"] != TIMEZONE
        or policy not in manifest["output_policies"]
        or [m["period"] for m in manifest["months"]] != [f"2025-{m:02}" for m in range(1, 13)]
    ):
        raise ValueError("Unsupported canonical publication manifest")
    ref = manifest["reference"]
    reference = Path(ref["path"])
    contract = ZoneReference()
    if (
        ref["snapshot"] != contract.snapshot
        or set(ref["expected_ids"]) != contract.expected_ids
        or set(ref["special_ids"]) != contract.special_ids
        or file_digest(reference) != ref["sha256"]
    ):
        raise ValueError("Reference contract or digest mismatch")
    zones = np.array(validate_reference(reference), dtype=np.int32)
    pieces, hashes = [], {}
    for month in range(1, through_month + 1):
        relative = f"{policy}/2025-{month:02}/utc.parquet"
        path = root / relative
        digest = file_digest(path)
        if manifest["artifact_hashes"].get(relative) != digest:
            raise ValueError(f"Consumed artifact digest mismatch: {relative}")
        table = pq.read_table(path)
        if table.column_names != list(SCHEMA) or any(
            table.schema.field(k).type != v for k, v in SCHEMA.items()
        ):
            raise ValueError(f"UTC schema mismatch: {relative}")
        start = pd.Timestamp(2025, month, 1).tz_localize(TIMEZONE)
        end = start + pd.offsets.MonthBegin()
        times = pd.date_range(start, end, freq="h", inclusive="left").tz_convert("UTC")
        pieces.append(validate_frame(table.to_pandas(), times, zones, policy))
        hashes[relative] = digest
    end = pd.Timestamp(2025, through_month, 1).tz_localize(TIMEZONE) + pd.offsets.MonthBegin()
    times = pd.date_range(pd.Timestamp("2025-01-01", tz=TIMEZONE), end, freq="h", inclusive="left")
    utc = times.tz_convert("UTC")
    values, available, coverage, ambiguous = (
        np.concatenate([piece[i] for piece in pieces]) for i in range(4)
    )
    geography = pd.read_csv(reference, keep_default_na=False).set_index("LocationID").loc[zones]
    provenance = {
        "manifest_sha256": file_digest(manifest_path),
        "preprocessing": manifest,
        "consumed_hashes": hashes,
    }
    return Panel(
        utc,
        times.tz_localize(None),
        zones,
        values,
        available,
        coverage,
        ambiguous,
        policy,
        provenance,
        geography,
    )


def require_alignment(left: Panel, right: Panel):
    if not (
        left.times.equals(right.times)
        and np.array_equal(left.zones, right.zones)
        and np.array_equal(left.available, right.available)
        and np.array_equal(left.coverage, right.coverage)
        and np.array_equal(left.ambiguous, right.ambiguous)
    ):
        raise ValueError("Policy keys or masks do not align")
