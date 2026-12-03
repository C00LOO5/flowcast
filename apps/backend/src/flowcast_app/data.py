"""Bounded historical access with origin-only inference context and explicit masks."""

import json
import re

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from flowcast.forecasting.data import SCHEMA, Panel
from flowcast.forecasting.protocol import TIMEZONE
from flowcast_app.errors import AppError

START = pd.Timestamp("2025-01-01T05:00:00Z")
END = pd.Timestamp("2026-04-01T04:00:00Z")


def hour(value):
    try:
        if isinstance(value, str) and not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)", value
        ):
            raise ValueError("RFC3339 UTC required")
        value = pd.Timestamp(value)
        if (
            value.tzinfo is None
            or value.utcoffset().total_seconds() != 0
            or value != value.floor("h")
        ):
            raise ValueError("Exact UTC hour required")
        return value.tz_convert("UTC")
    except (ValueError, TypeError) as exc:
        raise AppError(422, "invalid_request", "An exact RFC3339 UTC hour is required.") from exc


def iso(value):
    return pd.Timestamp(value).isoformat().replace("+00:00", "Z")


def bounded(start, end, rows, settings, hours=744):
    if start >= end:
        raise AppError(422, "invalid_request", "Range start must precede end.")
    if end - start > pd.Timedelta(hours=hours):
        raise AppError(
            422, "query_span_exceeded", "Requested time span exceeds the limit.", limit_hours=hours
        )
    if rows > settings.row_limit:
        raise AppError(
            422,
            "query_population_exceeded",
            "Narrow the range or aggregate explicitly.",
            requested_rows=rows,
            limit=settings.row_limit,
        )


class Observations:
    def __init__(self, catalog, resources):
        self.catalog, self.resources = catalog, resources
        self.geography = pd.read_csv(catalog.verify("reference"), keep_default_na=False)
        self.geography = self.geography[self.geography.LocationID.between(1, 263)]
        self.geography = self.geography.set_index("LocationID").sort_index()

    def parts(self, start, end):
        if start < START or end > END or start >= end:
            raise AppError(
                409,
                "observation_range_unavailable",
                "Outside historical coverage.",
                start_utc=iso(START),
                end_utc=iso(END),
            )
        first, last = (
            start.tz_convert(TIMEZONE),
            (end - pd.Timedelta(microseconds=1)).tz_convert(TIMEZONE),
        )
        periods = pd.period_range(first.tz_localize(None), last.tz_localize(None), freq="M")
        ids = ["observations-" + str(period) for period in periods]
        paths = [str(self.catalog.verify(key)) for key in ids]
        for path in paths:
            schema = pq.read_schema(path)
            if schema.names != list(SCHEMA) or any(
                schema.field(k).type != v for k, v in SCHEMA.items()
            ):
                raise AppError(503, "capability_unavailable", "Observation schema is invalid.")
        return ids, paths

    def frame(self, start, end, zones):
        ids, paths = self.parts(start, end)
        with self.resources.connection() as con:
            frame = con.execute(
                "SELECT * FROM read_parquet(?) WHERE timestamp_utc>=? AND timestamp_utc<? "
                "AND zone_id IN (SELECT unnest(?)) ORDER BY timestamp_utc,zone_id",
                [paths, start.to_pydatetime(), end.to_pydatetime(), list(zones)],
            ).fetchdf()
        expected = pd.MultiIndex.from_product(
            [pd.date_range(start, end, freq="h", inclusive="left"), zones],
            names=["timestamp_utc", "zone_id"],
        )
        if not frame.set_index(["timestamp_utc", "zone_id"]).index.equals(expected):
            raise AppError(
                409, "insufficient_context", "Required exact history grid is incomplete."
            )
        local = frame.timestamp_utc.dt.tz_convert(TIMEZONE).dt.tz_localize(None)
        ambiguity = local.dt.tz_localize(TIMEZONE, ambiguous="NaT", nonexistent="raise").isna()
        values = frame.pickup_count.to_numpy(dtype=float, na_value=np.nan)
        if (
            not frame.reconciliation_policy.eq("baseline").all()
            or not np.array_equal(frame.timestamp_local, local)
            or not np.array_equal(frame.dst_ambiguous, ambiguity)
            or not np.array_equal(
                frame.target_available, frame.source_coverage_available & ~ambiguity
            )
            or not np.array_equal(np.isfinite(values), frame.target_available)
            or np.any(values[np.isfinite(values)] < 0)
        ):
            raise AppError(
                503, "capability_unavailable", "Observation masks or values are invalid."
            )
        return frame, ids

    def query(self, start, end, zone=None, aggregation="hour"):
        start, end = hour(start), hour(end)
        zones = [zone] if zone is not None else list(range(1, 264))
        local_start, local_end = start.tz_convert(TIMEZONE), end.tz_convert(TIMEZONE)
        if aggregation == "hour":
            count = int((end - start) / pd.Timedelta(hours=1)) * len(zones)
            bounded(start, end, count, self.catalog.settings, self.catalog.settings.hourly_hours)
            frame, ids = self.frame(start, end, zones)
            result = []
            for row in frame.itertuples():
                available = bool(row.target_available)
                result.append(
                    {
                        "zone_id": int(row.zone_id),
                        "interval_start_utc": iso(row.timestamp_utc),
                        "interval_end_utc": iso(row.timestamp_utc + pd.Timedelta(hours=1)),
                        "timestamp_local": row.timestamp_utc.tz_convert(TIMEZONE).isoformat(),
                        "timezone": TIMEZONE,
                        "pickup_count": int(row.pickup_count) if available else None,
                        "target_available": available,
                        "source_coverage_available": bool(row.source_coverage_available),
                        "dst_ambiguous": bool(row.dst_ambiguous),
                        "availability_reason": None
                        if available
                        else "dst_ambiguous"
                        if row.dst_ambiguous
                        else "source_coverage_unavailable",
                        "policy": "baseline",
                        "provenance_id": "observations-"
                        + row.timestamp_utc.tz_convert(TIMEZONE).strftime("%Y-%m"),
                    }
                )
            return result, ids
        if aggregation not in ("day", "month") or any(
            t != t.normalize() or (aggregation == "month" and t.day != 1)
            for t in (local_start, local_end)
        ):
            raise AppError(422, "invalid_request", "Use complete New York day/month bounds.")
        buckets = pd.date_range(
            local_start, local_end, freq="D" if aggregation == "day" else "MS", inclusive="left"
        )
        bounded(start, end, len(buckets) * len(zones), self.catalog.settings, 366 * 24)
        ids, paths = self.parts(start, end)
        with self.resources.connection() as con:
            rows = con.execute(
                f"SELECT date_trunc('{aggregation}',timezone('America/New_York',timestamp_utc)) "
                "AS bucket, zone_id,count(*) AS expected_hours,"
                "count(pickup_count) AS available_hours,"
                "sum(pickup_count) AS available_pickup_sum FROM read_parquet(?) "
                "WHERE timestamp_utc>=? AND timestamp_utc<? AND zone_id IN (SELECT unnest(?)) "
                "GROUP BY bucket,zone_id ORDER BY bucket,zone_id",
                [paths, start.to_pydatetime(), end.to_pydatetime(), zones],
            ).fetchdf()
        result = []
        if len(rows) != len(buckets) * len(zones):
            raise AppError(409, "insufficient_context", "Aggregate zone grid is incomplete.")
        for row in rows.itertuples():
            first = pd.Timestamp(row.bucket).tz_localize(TIMEZONE)
            last = first + (
                pd.DateOffset(days=1) if aggregation == "day" else pd.offsets.MonthBegin()
            )
            expected = int(
                (last.tz_convert("UTC") - first.tz_convert("UTC")) / pd.Timedelta(hours=1)
            )
            if row.expected_hours != expected:
                raise AppError(409, "insufficient_context", "Aggregate grid is incomplete.")
            complete = row.available_hours == expected
            subtotal = int(row.available_pickup_sum) if row.available_hours else None
            result.append(
                {
                    "zone_id": int(row.zone_id),
                    "interval_start_utc": iso(first.tz_convert("UTC")),
                    "interval_end_utc": iso(last.tz_convert("UTC")),
                    "local_bucket": first.isoformat(),
                    "expected_hours": expected,
                    "available_hours": int(row.available_hours),
                    "missing_hours": expected - int(row.available_hours),
                    "available_pickup_sum": subtotal,
                    "pickup_count": subtotal if complete else None,
                    "target_available": bool(complete),
                    "availability_reason": None if complete else "incomplete_bucket",
                    "policy": "baseline",
                    "provenance_ids": ids,
                }
            )
        return result, ids

    def history(self, origin, full=False):
        origin = hour(origin)
        if origin < START or origin >= END:
            raise AppError(409, "origin_outside_history", "Origin is outside retained history.")
        start = START if full else max(START, origin - pd.Timedelta(hours=671))
        frame, ids = self.frame(start, origin + pd.Timedelta(hours=1), list(range(1, 264)))
        times = pd.date_range(start, origin, freq="h")
        shape = (len(times), 263)
        return Panel(
            times,
            times.tz_convert(TIMEZONE).tz_localize(None),
            np.arange(1, 264, dtype=np.int32),
            frame.pickup_count.to_numpy(dtype=float, na_value=np.nan).reshape(shape),
            frame.target_available.to_numpy().reshape(shape),
            frame.source_coverage_available.to_numpy().reshape(shape),
            frame.dst_ambiguous.to_numpy().reshape(shape),
            "baseline",
            {"context_provenance_ids": ids},
            self.geography,
        ), ids


class Artifacts:
    def __init__(self, catalog, resources):
        self.catalog, self.resources = catalog, resources
        self.by_path = {(v.root, v.path): k for k, v in catalog.entries.items()}

    def key(self, root, path):
        return self.by_path[root, path.replace("\\", "/")]

    def frame(self, key, conditions="TRUE", parameters=None, columns="*"):
        path = self.catalog.verify(key)
        with self.resources.connection() as con:
            return con.execute(
                f"SELECT {columns} FROM read_parquet(?) WHERE {conditions}",
                [str(path), *(parameters or [])],
            ).fetchdf()

    def geometry(self):
        if "geometry" not in self.catalog.capabilities:
            raise AppError(
                503,
                "capability_unavailable",
                "Validated geometry is unavailable.",
                capability_id="geometry",
                reason="artifact_missing",
            )
        self.catalog.require("geometry")
        manifest = json.loads(self.catalog.verify("geometry").read_text())
        key = self.key("reference", "taxi-zones-v1/zones.geojson")
        data = json.loads(self.catalog.verify(key).read_text())
        data.update(
            {
                "geometry_version": manifest["geometry_version"],
                "source_sha256": manifest["acquisition"]["sha256"],
                "derived_sha256": self.catalog.entries[key].sha256,
                "attribution": manifest["acquisition"]["attribution"],
                "provenance_id": "geometry",
            }
        )
        return data
