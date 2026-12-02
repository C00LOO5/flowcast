"""ML01 global direct-horizon Ridge with explicit sparse preprocessing and NPZ IO."""

from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits

from flowcast.forecasting.ml_common import (
    Transform,
    complete_bundle,
    load_bundle,
    predictions,
    verify_roundtrip,
)


@dataclass(frozen=True)
class RidgeConfig:
    alpha: float = 1
    horizon: int = 1
    max_iter: int = 2000

    def __post_init__(self):
        if (
            self.alpha not in (1, 100, 10000)
            or self.horizon not in (1, 3, 6, 24)
            or self.max_iter not in (200, 2000)
        ):
            raise ValueError("Unapproved Ridge configuration")


@dataclass
class RidgeModel:
    transform: Transform
    coef: np.ndarray
    intercept: float
    config: RidgeConfig
    fitting: dict

    def predict(self, features):
        if not (features.horizon_hours == self.config.horizon).all():
            raise ValueError("Model trained for a different horizon")
        x = self.transform.ridge_matrix(features)
        with threadpool_limits(limits=4):
            raw = x @ self.coef + self.intercept
        result = predictions(features, raw)
        result.attrs["unknown_categories"] = self.transform.unknown_counts(features)
        return result

    def save(self, destination, verification_features):
        destination = Path(destination)
        destination.mkdir(parents=True, exist_ok=False)
        np.savez(destination / "ridge.npz", coef=self.coef, intercept=np.array(self.intercept))
        with np.load(destination / "ridge.npz", allow_pickle=False) as arrays:
            restored = RidgeModel(
                self.transform,
                arrays["coef"],
                float(arrays["intercept"]),
                self.config,
                self.fitting,
            )
        check = verify_roundtrip(
            self.predict(verification_features), restored.predict(verification_features)
        )
        return complete_bundle(
            destination,
            "ML01",
            asdict(self.config),
            self.transform,
            self.fitting,
            ["ridge.npz"],
            check,
            "src/flowcast/forecasting/ridge.py",
        )


def fit_ridge(data, config=RidgeConfig(), *, pilot=False):
    data.validate()
    if (
        data.metadata["role"] != "training"
        or data.metadata["horizon"] != config.horizon
        or (config.max_iter == 200 and not pilot)
    ):
        raise ValueError(
            "Ridge fitting requires matching training scope and approved iteration mode"
        )
    transform = Transform.fit(data)
    x = transform.ridge_matrix(data.features)
    y = data.labels.actual.to_numpy(dtype=float)
    with threadpool_limits(limits=4):
        estimator = Ridge(
            alpha=config.alpha,
            fit_intercept=True,
            solver="lsqr",
            tol=1e-5,
            max_iter=config.max_iter,
            positive=False,
        ).fit(x, y)
    iterations = estimator.n_iter_.tolist()
    if max(iterations) >= config.max_iter or not np.isfinite(estimator.coef_).all():
        raise ValueError("Ridge iteration limit/nonfinite fitted coefficients")
    fitting = {
        "dataset": data.metadata,
        "samples": len(y),
        "matrix_shape": list(x.shape),
        "matrix_nnz": int(x.nnz),
        "iterations": iterations,
        "pilot": pilot,
        "last_training_target": str(data.features.target_timestamp_utc.max()),
        "solver": "lsqr",
        "tol": 1e-5,
        "threads": 4,
    }
    model = RidgeModel(transform, estimator.coef_, float(estimator.intercept_), config, fitting)
    control = estimator.predict(x)
    if not np.allclose(control, model.predict(data.features).raw_prediction, atol=1e-6, rtol=1e-6):
        raise ValueError("Ridge explicit inference differs from estimator")
    return model


def load_ridge(destination):
    m, transform = load_bundle(destination, "ML01")
    with np.load(Path(destination) / "ridge.npz", allow_pickle=False) as arrays:
        return RidgeModel(
            transform,
            arrays["coef"],
            float(arrays["intercept"]),
            RidgeConfig(**m["configuration"]),
            m["fitting"],
        )
