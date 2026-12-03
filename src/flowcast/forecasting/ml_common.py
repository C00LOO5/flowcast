"""Small explicit fitted transforms and immutable ML bundle contracts."""

import json
from dataclasses import asdict, dataclass
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

from flowcast.forecasting.features import CATEGORIES, registry
from flowcast.forecasting.ml_data import source_identity, verify_identity
from flowcast.preprocessing.storage import file_digest


@dataclass
class Transform:
    feature_set: str
    categories: dict
    medians: list
    means: list
    scales: list

    @classmethod
    def fit(cls, data):
        data.validate()
        if data.metadata["role"] != "training":
            raise ValueError("Transforms require training samples only")
        f = data.features
        categories = {}
        for name in CATEGORIES:
            if name in ("target_hour", "target_weekday"):
                values = range(24 if name == "target_hour" else 7)
            else:
                values = sorted(f[name].unique())
            categories[name] = [str(v) for v in values]
        names = [
            v.name
            for v in registry(data.metadata["feature_set"])
            if v.name not in CATEGORIES and v.dtype != "bool"
        ]
        medians = [float(f[n].dropna().median()) if f[n].notna().any() else 0.0 for n in names]
        x = f[names].to_numpy(dtype=float, na_value=np.nan)
        x = np.where(np.isnan(x), medians, x)
        means, scales = x.mean(axis=0), x.std(axis=0)
        scales[scales == 0] = 1
        return cls(
            data.metadata["feature_set"], categories, medians, means.tolist(), scales.tolist()
        )

    def check(self, frame):
        expected = ["origin_utc", "target_timestamp_utc", "horizon_hours"]
        expected += [v.name for v in registry(self.feature_set)]
        if (
            list(frame.columns) != expected
            or frame.empty
            or not frame.zone_id.isin(range(1, 264)).all()
            or frame[["zone_id", "origin_utc", "horizon_hours"]].duplicated().any()
        ):
            raise ValueError("Prediction feature schema/key/reference mismatch")
        if (
            not frame.horizon_hours.isin([1, 3, 6, 24]).all()
            or not (
                frame.target_timestamp_utc
                == frame.origin_utc + pd.to_timedelta(frame.horizon_hours, unit="h")
            ).all()
        ):
            raise ValueError("Prediction horizon mismatch")

    def category_codes(self, frame):
        self.check(frame)
        return {
            name: frame[name]
            .astype(str)
            .map({v: i for i, v in enumerate(values)})
            .fillna(-1)
            .to_numpy(dtype=np.int32)
            for name, values in self.categories.items()
        }

    def ridge_matrix(self, frame):
        codes = self.category_codes(frame)
        rows, columns, offset = [], [], 0
        for name, values in self.categories.items():
            valid = codes[name] >= 0
            rows.extend(np.flatnonzero(valid))
            columns.extend(codes[name][valid] + offset)
            offset += len(values)
        onehot = sparse.csr_matrix(
            (np.ones(len(rows)), (rows, columns)), shape=(len(frame), offset)
        )
        definitions = registry(self.feature_set)
        numbers = [v.name for v in definitions if v.name not in CATEGORIES and v.dtype != "bool"]
        booleans = [v.name for v in definitions if v.dtype == "bool"]
        x = frame[numbers].to_numpy(dtype=float, na_value=np.nan)
        if np.isinf(x).any():
            raise ValueError("Infinite numerical feature")
        x = (np.where(np.isnan(x), self.medians, x) - self.means) / self.scales
        return sparse.hstack(
            [
                onehot,
                sparse.csr_matrix(x),
                sparse.csr_matrix(frame[booleans].to_numpy(dtype=float)),
            ],
            format="csr",
        )

    def tree_matrix(self, frame):
        codes = self.category_codes(frame)
        result = frame[[v.name for v in registry(self.feature_set)]].copy()
        for name, values in codes.items():
            result[name] = values
        for definition in registry(self.feature_set):
            if definition.name not in CATEGORIES:
                result[definition.name] = result[definition.name].astype("float64")
        numeric = result[[c for c in result if c not in CATEGORIES]].to_numpy()
        if np.isinf(numeric).any():
            raise ValueError("Infinite numerical feature")
        return result

    def unknown_counts(self, frame):
        return {
            name: int((values < 0).sum()) for name, values in self.category_codes(frame).items()
        }


def predictions(frame, raw, *, failure_code=None):
    raw = np.asarray(raw, dtype=float)
    if raw.shape != (len(frame),):
        raise ValueError("Prediction shape mismatch")
    valid = np.isfinite(raw)
    result = frame[["zone_id", "origin_utc", "target_timestamp_utc", "horizon_hours"]].copy()
    result["raw_prediction"] = raw
    result["native_prediction"] = np.where(valid, np.maximum(0, raw), np.nan)
    result["prediction"] = result.native_prediction
    result["clipped"] = valid & (raw < 0)
    result["native_prediction_available"] = valid
    result["prediction_available"] = valid
    result["fallback_used"] = False
    result["fallback_id"] = None
    result["prediction_status"] = np.where(valid, "native", "failed")
    result["failure_code"] = np.where(valid, None, failure_code or "nonfinite_output")
    result["constraint_version"] = "phase04-nonnegative-v1"
    return result


def verify_roundtrip(original, restored):
    if (
        not np.isfinite(original.raw_prediction).all()
        or not np.isfinite(restored.raw_prediction).all()
        or not np.allclose(
            original.raw_prediction, restored.raw_prediction, atol=1e-6, rtol=1e-6, equal_nan=False
        )
        or not original.clipped.equals(restored.clipped)
        or not original.prediction_status.equals(restored.prediction_status)
    ):
        raise ValueError("Model round-trip prediction mismatch")
    return {
        "atol": 1e-6,
        "rtol": 1e-6,
        "max_absolute_difference": float(
            np.max(np.abs(original.raw_prediction - restored.raw_prediction))
        ),
    }


def complete_bundle(destination, model_id, config, transform, fitting, artifacts, check, source):
    destination = Path(destination)
    (destination / "transform.json").write_text(
        json.dumps(asdict(transform), indent=2), encoding="utf-8"
    )
    artifacts = [*artifacts, "transform.json"]
    m = {
        "version": "phase04-model-v1",
        "model_id": model_id,
        "configuration": config,
        "transform_version": "phase04-transform-v1",
        "fitting": fitting,
        "feature_names": [v.name for v in registry(transform.feature_set)],
        "roundtrip": check,
        "source_identity": source_identity(
            [
                "src/flowcast/forecasting/features.py",
                "src/flowcast/forecasting/ml_data.py",
                "src/flowcast/forecasting/ml_common.py",
                source,
            ]
        ),
        "versions": {n: version(n) for n in ("numpy", "scipy", "scikit-learn", "lightgbm")},
        "artifact_hashes": {name: file_digest(destination / name) for name in artifacts},
    }
    (destination / "manifest.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
    return m


def load_bundle(destination, model_id):
    destination = Path(destination)
    m = json.loads((destination / "manifest.json").read_text(encoding="utf-8"))
    if (
        m["version"] != "phase04-model-v1"
        or m["model_id"] != model_id
        or m["transform_version"] != "phase04-transform-v1"
        or any(version(n) != v for n, v in m["versions"].items())
    ):
        raise ValueError("Model version/family/dependency mismatch")
    verify_identity(m["source_identity"])
    if {p.name for p in destination.iterdir()} != {"manifest.json", *m["artifact_hashes"]}:
        raise ValueError("Model artifact inventory mismatch")
    for relative, digest in m["artifact_hashes"].items():
        path = (destination / relative).resolve()
        if not path.is_relative_to(destination.resolve()) or file_digest(path) != digest:
            raise ValueError("Model artifact digest mismatch")
    transform = Transform(
        **json.loads((destination / "transform.json").read_text(encoding="utf-8"))
    )
    if m["feature_names"] != [v.name for v in registry(transform.feature_set)]:
        raise ValueError("Model feature ordering mismatch")
    return m, transform
