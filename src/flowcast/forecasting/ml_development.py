"""Equivalent native cached validation evaluation for scheduled development tree fits."""

import hashlib

import lightgbm as lgb
import numpy as np
from threadpoolctl import threadpool_limits

from flowcast.forecasting.ml_common import Transform
from flowcast.forecasting.ml_data import source_identity
from flowcast.forecasting.trees import TreeModel


def fit_development_tree(data, config, validation, validation_support):
    data.validate()
    validation.validate()
    if (
        data.metadata["role"] != "training"
        or validation.metadata["role"] != "evaluation"
        or data.metadata["fold"] not in ("D1", "D2")
        or config.horizon != 1
        or data.metadata["feature_set"] != "F03"
        or any(
            data.metadata[k] != validation.metadata[k]
            for k in ("fold", "feature_set", "fit_end", "horizon")
        )
    ):
        raise ValueError("Development requires matching D1/D2 F03 h1 fitting scopes")
    y = data.labels.actual.to_numpy(dtype=float)
    yv = validation.labels.actual.to_numpy(dtype=float, na_value=np.nan)
    support = np.asarray(validation_support["mask"])
    if (
        support.dtype != bool
        or support.shape != yv.shape
        or not support.any()
        or np.any(support & ~np.isfinite(yv))
    ):
        raise ValueError("Invalid declared validation support")
    transform = Transform.fit(data)
    x = transform.tree_matrix(data.features)
    xv = transform.tree_matrix(validation.features)
    parameters = config.parameters(1000)
    history = []

    def metric(predicted, _dataset):
        if not np.isfinite(predicted).all():
            raise ValueError("Nonfinite development prediction; selection suspended")
        return (
            "phase04_constrained_mae",
            float(np.abs(np.maximum(0, predicted) - yv[support]).mean()),
            False,
        )

    with threadpool_limits(limits=4):
        training = lgb.Dataset(
            x, label=y, categorical_feature=list(transform.categories), params=parameters
        )
        booster = lgb.Booster(params=parameters, train_set=training)
        defaults = (
            booster.model_to_string().split("parameters:\n", 1)[1].split("end of parameters", 1)[0]
        )
        # Training bins/maps define the validation representation. No unavailable labels are filled.
        evaluation = lgb.Dataset(
            xv.loc[support], label=yv[support], reference=training, params=parameters
        )
        booster.add_valid(evaluation, "development")
        best_score, best_iteration, last_improvement = np.inf, 0, 0
        reason = "iteration_limit"
        control_difference = 0.0
        for update in range(1, 1001):
            finished = booster.update()
            current = booster.current_iteration()
            score = next(
                value
                for _, name, value, _ in booster.eval_valid(feval=metric)
                if name == "phase04_constrained_mae"
            )
            if update == 1:
                raw = booster.predict(xv, num_iteration=current, num_threads=4)
                if not np.isfinite(raw).all():
                    raise ValueError("Nonfinite validation prediction")
                control = float(np.abs(np.maximum(0, raw[support]) - yv[support]).mean())
                control_difference = abs(control - score)
                if control_difference > 1e-10:
                    raise ValueError("Cached/native validation metric differs")
            history.append(
                {
                    "update": update,
                    "iteration": current,
                    "mae": score,
                    "sample_count": int(support.sum()),
                }
            )
            if score < best_score:
                best_score, best_iteration, last_improvement = score, current, update
            if update - last_improvement >= 50:
                reason = "50_nonimproving_rounds"
                break
            if finished:
                reason = "no_further_splits"
                break
        selected = lgb.Booster(model_str=booster.model_to_string(num_iteration=best_iteration))
    fitting = {
        "dataset": data.metadata,
        "samples": len(y),
        "matrix_shape": list(x.shape),
        "mode": "development",
        "iteration_limit": 1000,
        "selected_iteration": best_iteration,
        "updates_attempted": update,
        "stop_reason": reason,
        "parameters": parameters,
        "native_defaults_before_first_update": defaults,
        "validation_history": history,
        "selection_evidence": None,
        "validation_support": {
            "id": validation_support["id"],
            "sample_count": int(support.sum()),
            "membership_sha256": hashlib.sha256(np.packbits(support).tobytes()).hexdigest(),
        },
        "last_training_target": str(data.features.target_timestamp_utc.max()),
        "evaluation_engine": "native_cached_validation_v1",
        "first_update_metric_control_difference": control_difference,
        "training_engine_source_identity": source_identity(
            ["src/flowcast/forecasting/ml_development.py"]
        ),
    }
    return TreeModel(transform, selected, config, fitting)
