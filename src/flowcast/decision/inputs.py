"""Explicit retained-file adapters; forecast SQL never selects outcome columns."""

import math
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import numpy as np

from flowcast.decision.contracts import ZONES, Forecast, Outcome, Provenance, rational, zones_valid
from flowcast.decision.settings import derive
from flowcast.preprocessing.storage import file_digest


@lru_cache(maxsize=32)
def _verified(path, digest, signature):
    if file_digest(path) != digest:
        raise ValueError("Retained artifact identity mismatch")
    return path


@dataclass(frozen=True)
class Artifact:
    path: Path
    sha256: str
    version: str

    def verify(self):
        stat = self.path.stat()
        return _verified(self.path, self.sha256, (stat.st_size, stat.st_mtime_ns))

    @property
    def provenance(self):
        return Provenance(self.path.name, self.sha256)


def saved_reference(artifact, version, scenario="D00"):
    if artifact.version != version:
        raise ValueError("Statistics model-version mismatch")
    with np.load(artifact.verify(), allow_pickle=False) as data:
        zones = tuple(data["zones"].tolist())
        zones_valid(zones)
        if zones != ZONES or data["zone_mean"].shape != (263,):
            raise ValueError("Saved statistics geographical/schema mismatch")
        return derive(
            data["zone_mean"].tolist(), version, artifact.provenance, scenario, zones=zones
        )


def _aligned(rows, epoch, *, horizon=True):
    if tuple(row["zone_id"] for row in rows) != ZONES or any(
        type(row["zone_id"]) is not int for row in rows
    ):
        raise ValueError("Malformed/duplicate/missing zone support")
    for row in rows:
        if row["origin_utc"] != epoch.origin or row["target_timestamp_utc"] != epoch.target:
            raise ValueError("Forecast temporal identity mismatch")
        if horizon and (type(row["horizon_hours"]) is not int or row["horizon_hours"] != 1):
            raise ValueError("Only h1 forecast inputs supported")


def points(rows, epoch, source, provenance):
    """Strip scoring columns by construction; extra outcomes cannot affect the result."""
    _aligned(rows, epoch)
    values, metadata = [], []
    for row in rows:
        if source == "ML03":
            if (
                row["model_id"] != source
                or row["input_policy"] != "baseline"
                or row["target_policy"] != "baseline"
            ):
                raise ValueError("Wrong model or target policy")
            value = row["prediction"] if row["prediction_available"] else None
        else:
            value = row["B05"]
            if value is not None and math.isnan(value):
                value = None
        values.append(None if value is None else rational(value))
        metadata.append(
            tuple(
                (k, str(row[k]))
                for k in (
                    "native_prediction_available",
                    "prediction_available",
                    "prediction_status",
                    "clipped",
                    "fallback_used",
                    "fallback_id",
                    "B05_native",
                    "B05_fallback_code",
                    "model_bundle_sha256",
                    "freeze_sha256",
                )
                if k in row
            )
        )
    model_ids = tuple(
        sorted(
            {
                str(row[k])
                for row in rows
                for k in ("model_bundle_sha256", "freeze_sha256")
                if k in row
            }
        )
    )
    provenance = Provenance(provenance.publication, provenance.sha256, model_ids)
    return Forecast(epoch, source, tuple(values), provenance, metadata=tuple(metadata))


def quantiles(rows, epoch, provenance):
    _aligned(rows, epoch, horizon=False)
    values = {q: [] for q in (10, 50, 90)}
    metadata = []
    for row in rows:
        raw = tuple(row[f"raw_q{q}"] for q in (10, 50, 90))
        constrained = tuple(row[f"constrained_q{q}"] for q in (10, 50, 90))
        final = tuple(row[f"final_q{q}"] for q in (10, 50, 90))
        finite = all(v is not None and math.isfinite(v) for v in raw)
        valid = row["interval_available"]
        if type(valid) is not bool or valid != finite:
            raise ValueError("Quantile availability/triple mismatch")
        if valid:
            crossing = raw[0] > raw[1] or raw[1] > raw[2]
            magnitude = max(raw[0] - raw[1], 0) + max(raw[1] - raw[2], 0)
            if (
                constrained != tuple(max(0, v) for v in raw)
                or final != tuple(sorted(constrained))
                or bool(row["raw_crossing"]) != crossing
                or row["raw_crossing_magnitude"] != magnitude
            ):
                raise ValueError("Quantile clipping/rearrangement/crossing mismatch")
        metadata.append(
            tuple(float(v).hex() if v is not None else "null" for v in (*raw, *constrained, *final))
            + (bool(row["raw_crossing"]), valid, float(row["raw_crossing_magnitude"]).hex())
        )
        for q, value in zip((10, 50, 90), final, strict=True):
            values[q].append(rational(value) if valid else None)
    return {
        f"U01-q{q}": Forecast(epoch, f"U01-q{q}", tuple(v), provenance, tuple(metadata))
        for q, v in values.items()
    }


@contextmanager
def connection(temp_root):
    temp_root = Path(temp_root)
    temp_root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="decision-", dir=temp_root) as temporary:
        with duckdb.connect(
            config={
                "memory_limit": "1GB",
                "threads": "2",
                "temp_directory": temporary,
                "max_temp_directory_size": "1GiB",
            }
        ) as con:
            con.execute("SET TimeZone='UTC'")
            yield con


def read_forecasts(con, epoch, ml, statistical, uncertainty):
    result = {}
    for source, artifact, columns in (
        (
            "ML03",
            ml,
            "zone_id,origin_utc,target_timestamp_utc,horizon_hours,model_id,input_policy,target_policy,prediction,prediction_available,"
            "native_prediction_available,prediction_status,clipped,fallback_used,fallback_id,model_bundle_sha256,freeze_sha256",
        ),
        (
            "B05",
            statistical,
            "zone_id,origin_utc,target_timestamp_utc,horizon_hours,B05,B05_native,B05_fallback_code",
        ),
        (
            "U01",
            uncertainty,
            "zone_id,origin_utc,target_timestamp_utc,raw_q10,raw_q50,raw_q90,constrained_q10,constrained_q50,constrained_q90,final_q10,final_q50,final_q90,interval_available,raw_crossing,raw_crossing_magnitude",
        ),
    ):
        if artifact is None:
            continue
        if artifact.version != epoch.version:
            raise ValueError("Retained forecast model-version mismatch")
        rows = (
            con.execute(
                f"SELECT {columns} FROM read_parquet(?) WHERE origin_utc=? ORDER BY zone_id",
                [str(artifact.verify()), epoch.origin],
            )
            .fetchdf()
            .to_dict("records")
        )
        if source == "U01":
            result.update(quantiles(rows, epoch, artifact.provenance))
        else:
            result[source] = points(rows, epoch, source, artifact.provenance)
    return result


def read_outcome(con, epoch, artifact):
    if artifact.version != epoch.version:
        raise ValueError("Canonical outcome scope/model-version mismatch")
    rows = con.execute(
        "SELECT zone_id,pickup_count,target_available,source_coverage_available,dst_ambiguous "
        "FROM read_parquet(?) WHERE timestamp_utc=? ORDER BY zone_id",
        [str(artifact.verify()), epoch.target],
    ).fetchall()
    if tuple(row[0] for row in rows) != ZONES or any(type(row[0]) is not int for row in rows):
        raise ValueError("Incomplete canonical outcome keys")
    if any(row[2] != (row[3] and not row[4]) for row in rows):
        raise ValueError("Canonical target mask mismatch")
    return Outcome(
        epoch,
        tuple(r[1] for r in rows),
        tuple(r[3] for r in rows),
        tuple(r[4] for r in rows),
        artifact.provenance,
    )
