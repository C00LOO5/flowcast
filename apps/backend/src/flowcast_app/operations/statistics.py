"""Frozen monitoring mathematics, without significance or independence claims."""

import math
from decimal import Decimal

import numpy as np
import pandas as pd

VERSION = "phase06-monitoring-v1"
SENTINELS = ("lag_origin_0", "rolling_mean_24", "rolling_fraction_24", "geo_city_lag_0")


def bins(values):
    finite = np.sort(np.asarray(values, dtype=float)[np.isfinite(values)])
    if not len(finite):
        return {"kind": "unsupported", "edges": []}
    if finite[0] == finite[-1]:
        return {"kind": "constant", "edges": [float(finite[0])]}
    edges = [float(finite[math.ceil(len(finite) * p / 10) - 1]) for p in range(1, 10)]
    return {"kind": "numeric", "edges": sorted(set(edges))}


def categorize(values, definition):
    values = np.asarray(values, dtype=float)
    kind, edges = definition["kind"], definition["edges"]
    if kind == "constant":
        result = np.where(values < edges[0], 0, np.where(values == edges[0], 1, 2))
        missing = 3
    elif kind == "unsupported":
        result = np.zeros(values.shape, dtype=int)
        missing = 1
    else:
        result = np.searchsorted(edges, values, side="left")
        missing = len(edges) + 1
    return np.where(np.isfinite(values), result, missing).astype(np.int8), missing


def js_distance(p, q):
    p, q = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
    if (
        p.shape != q.shape
        or not np.isfinite(p).all()
        or not np.isfinite(q).all()
        or np.any(p < 0)
        or np.any(q < 0)
        or p.sum() <= 0
        or q.sum() <= 0
    ):
        raise ValueError("Nonnegative equal histograms with positive mass required")
    p, q = p / p.sum(), q / q.sum()
    m = (p + q) / 2
    return float(
        np.sqrt(
            max(0, sum(float(np.sum(x[x > 0] * np.log2(x[x > 0] / m[x > 0]))) for x in (p, q)) / 2)
        )
    )


def calendar_cells(times, horizon):
    target = pd.DatetimeIndex(times) + pd.Timedelta(hours=horizon)
    local = target.tz_convert("America/New_York")
    return (local.day_of_week * 24 + local.hour).to_numpy(), local


def histogram(values, cells, definition):
    categories, missing = categorize(values, definition)
    result = np.zeros((168, missing + 1), dtype=np.int64)
    np.add.at(result, (cells, categories), 1)
    return result


def support(times, valid, *, per_zone=False):
    times = pd.DatetimeIndex(times)
    valid = np.asarray(valid, dtype=bool)
    selected = times[valid]
    hours = len(selected.unique())
    dates = len(set(selected.tz_convert("America/New_York").date))
    return {
        "rows": int(valid.sum()),
        "hours": hours,
        "dates": dates,
        "supported": hours >= 144 and (dates >= 6 if per_zone else valid.sum() >= 1000),
    }


def adjusted_distribution(reference, current):
    """Equal fixed zone/calendar cell weights, renormalized over common cells."""
    r, c = np.asarray(reference, dtype=float), np.asarray(current, dtype=float)
    if r.shape != c.shape or r.ndim != 3:
        raise ValueError("zone/calendar/bin arrays required")
    rn, cn = r.sum(axis=-1), c.sum(axis=-1)
    common = (rn >= 2) & (cn >= 1)
    fraction = float(common.mean()) if common.size else 0
    if not common.any():
        return {
            "distance": None,
            "common_cell_weight": fraction,
            "common_cells": 0,
            "excluded_cells": int(common.size),
        }
    # Each category is (zone, calendar cell, bin). Flattening preserves identity:
    # unlike per-zone bins cannot cancel through averaging ordinal bin indices.
    # js_distance normalizes the equal cell masses to1/common_count on both sides.
    p = (r[common] / rn[common, None]).reshape(-1)
    q = (c[common] / cn[common, None]).reshape(-1)
    return {
        "distance": js_distance(p, q),
        "common_cell_weight": fraction,
        "common_cells": int(common.sum()),
        "excluded_cells": int((~common).sum()),
    }


def adjusted_mean(values, zones, cells, reference_count, reference_sum):
    values = np.asarray(values, dtype=float)
    zones, cells = np.asarray(zones, dtype=int), np.asarray(cells, dtype=int)
    finite = np.isfinite(values)
    matched = finite & (reference_count[zones, cells] >= 2)
    count = int(matched.sum())
    return {
        "current": float(values[matched].mean()) if count else None,
        "reference": float(
            (
                reference_sum[zones[matched], cells[matched]]
                / reference_count[zones[matched], cells[matched]]
            ).mean()
        )
        if count
        else None,
        "matched": count,
        "otherwise_scoreable": int(finite.sum()),
        "retention": count / int(finite.sum()) if finite.any() else 0,
        "mask": matched,
    }


def threshold(family, value, reference=None):
    if value is None or not np.isfinite(value):
        return None
    # Compare canonical decimal metric values to frozen decimal boundaries. This
    # avoids binary .7-.6 missing an exact .10 boundary, without an epsilon band.
    value = Decimal(str(value))
    reference = Decimal(str(reference)) if reference is not None else None
    if family in ("feature", "prediction"):
        return 2 if value >= Decimal(".25") else 1 if value >= Decimal(".15") else 0
    if family == "delivery":
        return 2 if value > Decimal(".05") else 1 if value > Decimal(".01") else 0
    if family == "coverage":
        if reference is None:
            return None
        drop = reference - value
        return 2 if drop >= Decimal(".10") else 1 if drop >= Decimal(".05") else 0
    if family == "error":
        if reference is None:
            return None
        difference = value - reference
        ratio = (
            difference / reference
            if reference > 0
            else (Decimal("Infinity") if value > 0 else Decimal(0))
        )
        return (
            2
            if ratio >= Decimal(".30") and difference >= 2
            else 1
            if ratio >= Decimal(".20") and difference >= 1
            else 0
        )
    raise ValueError("Unknown condition family")


def macro_mean(values, zones, mask, selected):
    values = np.asarray(values, dtype=float)
    zones = np.asarray(zones)
    means = [
        float(values[mask & (zones == z) & np.isfinite(values)].mean())
        for z in selected
        if (mask & (zones == z) & np.isfinite(values)).any()
    ]
    return {
        "value": float(np.mean(means)) if means else None,
        "defined_zone_count": len(means),
        "excluded_zone_count": len(selected) - len(means),
        "undefined_reason": None if means else "no_defined_zones",
    }
