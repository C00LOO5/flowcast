"""Semantics-preserving bounded sparse assembly for full-year Ridge fitting."""

import numpy as np
from scipy import sparse
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits

from flowcast.forecasting.ml_common import Transform
from flowcast.forecasting.ml_data import source_identity
from flowcast.forecasting.ridge import RidgeModel


def matrix(transform, features, chunk_rows=65536):
    return sparse.vstack(
        [
            transform.ridge_matrix(features.iloc[i : i + chunk_rows])
            for i in range(0, len(features), chunk_rows)
        ],
        format="csr",
    )


def fit_bounded_ridge(data, config):
    data.validate()
    if data.metadata["role"] != "training" or data.metadata["horizon"] != config.horizon:
        raise ValueError("Matching training fold/horizon required")
    transform = Transform.fit(data)
    x, y = matrix(transform, data.features), data.labels.actual.to_numpy(dtype=float)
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
        raise ValueError("Ridge iteration limit/nonfinite coefficients")
    fitting = {
        "dataset": data.metadata,
        "samples": len(y),
        "matrix_shape": list(x.shape),
        "matrix_nnz": int(x.nnz),
        "iterations": iterations,
        "pilot": False,
        "last_training_target": str(data.features.target_timestamp_utc.max()),
        "solver": "lsqr",
        "tol": 1e-5,
        "threads": 4,
        "training_engine_source_identity": source_identity(
            ["src/flowcast/forecasting/ml_stage_c_ridge.py"]
        ),
        "matrix_chunk_rows": 65536,
    }
    model = RidgeModel(transform, estimator.coef_, float(estimator.intercept_), config, fitting)
    check = data.features.iloc[:512]
    if not np.allclose(
        estimator.predict(x[: len(check)]),
        model.predict(check).raw_prediction,
        atol=1e-6,
        rtol=1e-6,
    ):
        raise ValueError("Bounded Ridge explicit inference differs")
    return model
