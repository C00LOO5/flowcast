"""ML02/ML03 native LightGBM with bounded, explicit development/fixed/pilot modes."""

import hashlib
from dataclasses import asdict, dataclass
from pathlib import Path

import lightgbm as lgb
import numpy as np
from threadpoolctl import threadpool_limits

from flowcast.forecasting.features import CATEGORIES
from flowcast.forecasting.ml_common import (
    Transform,
    complete_bundle,
    load_bundle,
    predictions,
    verify_roundtrip,
)


@dataclass(frozen=True)
class TreeConfig:
    model_id: str = "ML02"
    candidate: str = "T1"
    horizon: int = 1

    def __post_init__(self):
        if (
            self.model_id not in ("ML02", "ML03")
            or self.candidate not in ("T1", "T2", "T3")
            or self.horizon not in (1, 3, 6, 24)
        ):
            raise ValueError("Unapproved tree configuration")

    def parameters(self, iterations):
        leaves, minimum, penalty = {"T1": (15, 500, 1), "T2": (31, 200, 5), "T3": (63, 100, 10)}[
            self.candidate
        ]
        return {
            "objective": "regression_l1" if self.model_id == "ML02" else "poisson",
            "boosting_type": "gbdt",
            "learning_rate": 0.05,
            "num_leaves": leaves,
            "min_data_in_leaf": minimum,
            "lambda_l2": penalty,
            "max_depth": -1,
            "max_bin": 127,
            "feature_fraction": 1,
            "bagging_fraction": 1,
            "bagging_freq": 0,
            "lambda_l1": 0,
            "min_gain_to_split": 0,
            "min_sum_hessian_in_leaf": 0.001,
            "cat_l2": 10,
            "cat_smooth": 10,
            "max_cat_threshold": 32,
            "max_cat_to_onehot": 4,
            "feature_pre_filter": False,
            "num_threads": 4,
            "device_type": "cpu",
            "deterministic": True,
            "force_col_wise": True,
            "seed": 42,
            "data_random_seed": 42,
            "feature_fraction_seed": 42,
            "bagging_seed": 42,
            "poisson_max_delta_step": 0.7,
            "num_iterations": iterations,
            "verbosity": -1,
            "zero_as_missing": False,
            "use_missing": True,
        }


@dataclass
class TreeModel:
    transform: Transform
    booster: lgb.Booster
    config: TreeConfig
    fitting: dict

    def predict(self, features):
        if not (features.horizon_hours == self.config.horizon).all():
            raise ValueError("Model trained for a different horizon")
        x = self.transform.tree_matrix(features)
        with threadpool_limits(limits=4):
            try:
                raw = self.booster.predict(
                    x,
                    num_iteration=self.fitting["selected_iteration"],
                    num_threads=4,
                    validate_features=True,
                )
            except lgb.basic.LightGBMError:
                return predictions(
                    features, np.full(len(features), np.nan), failure_code="estimator_exception"
                )
        result = predictions(features, raw)
        result.attrs["unknown_categories"] = self.transform.unknown_counts(features)
        return result

    def save(self, destination, verification_features):
        destination = Path(destination)
        destination.mkdir(parents=True, exist_ok=False)
        self.booster.save_model(
            destination / "lightgbm.txt", num_iteration=self.fitting["selected_iteration"]
        )
        restored = TreeModel(
            self.transform,
            lgb.Booster(model_file=destination / "lightgbm.txt"),
            self.config,
            self.fitting,
        )
        check = verify_roundtrip(
            self.predict(verification_features), restored.predict(verification_features)
        )
        return complete_bundle(
            destination,
            self.config.model_id,
            asdict(self.config),
            self.transform,
            self.fitting,
            ["lightgbm.txt"],
            check,
            "src/flowcast/forecasting/trees.py",
        )


def _iterations(config, mode, iterations, selection):
    if mode == "pilot":
        if iterations is None or not 1 <= iterations <= 100:
            raise ValueError("Pilot iterations must be explicitly bounded at 100")
        return iterations
    if mode == "development":
        if config.horizon != 1 or iterations not in (None, 1000):
            raise ValueError("Development tuning is h1 with at most 1000 rounds")
        return 1000
    if mode != "fixed" or selection is None:
        raise ValueError("Fixed iterations require frozen development selection evidence")
    best = selection.get("best_iterations", {})
    if (
        selection.get("model_id") != config.model_id
        or selection.get("candidate") != config.candidate
        or set(best) != {"D1", "D2"}
        or not all(1 <= v <= 1000 for v in best.values())
    ):
        raise ValueError("Invalid development iteration evidence")
    expected = int(np.ceil(np.median(list(best.values()))))
    if iterations != expected:
        raise ValueError("Fixed iterations must equal ceil(median(D1,D2))")
    return expected


def fit_tree(
    data,
    config=TreeConfig(),
    *,
    mode="fixed",
    iterations=None,
    validation=None,
    selection=None,
    validation_support=None,
):
    rounds = _iterations(config, mode, iterations, selection)
    data.validate()
    if data.metadata["role"] != "training" or data.metadata["horizon"] != config.horizon:
        raise ValueError("Tree fit requires matching training scope")
    transform = Transform.fit(data)
    x = transform.tree_matrix(data.features)
    y = data.labels.actual.to_numpy(dtype=float)
    xv = yv = support = None
    if mode == "development":
        if (
            validation is None
            or data.metadata["feature_set"] != "F03"
            or data.metadata["fold"] not in ("D1", "D2")
        ):
            raise ValueError("Development requires D1/D2 F03 validation")
        validation.validate()
        if (
            validation.metadata["role"] != "evaluation"
            or validation.metadata["fit_end"] != data.metadata["fit_end"]
            or validation.metadata["fold"] != data.metadata["fold"]
            or validation.metadata["feature_set"] != data.metadata["feature_set"]
        ):
            raise ValueError("Validation does not match development fitting scope")
        xv = transform.tree_matrix(validation.features)
        yv = validation.labels.actual.to_numpy(dtype=float, na_value=np.nan)
        if validation_support is None:
            raise ValueError("Declared common validation support required")
        support = np.asarray(validation_support["mask"])
        if (
            support.dtype != bool
            or support.shape != yv.shape
            or not support.any()
            or np.any(support & ~np.isfinite(yv))
        ):
            raise ValueError("Invalid/empty development scoring support")
    parameters = config.parameters(rounds)
    history = []
    with threadpool_limits(limits=4):
        training = lgb.Dataset(x, label=y, categorical_feature=list(CATEGORIES), params=parameters)
        booster = lgb.Booster(params=parameters, train_set=training)
        # Export the complete native defaults before the first boosting update; no second estimator.
        initial = booster.model_to_string()
        defaults = initial.split("parameters:\n", 1)[1].split("end of parameters", 1)[0]
        best_score, best_iteration, last_improvement = np.inf, 0, 0
        reason = "iteration_limit"
        for update in range(1, rounds + 1):
            finished = booster.update()
            current = booster.current_iteration()
            if xv is not None:
                raw = booster.predict(xv, num_iteration=current, num_threads=4)
                if not np.isfinite(raw).all():
                    raise ValueError("Nonfinite development prediction; selection suspended")
                score = float(np.abs(np.maximum(0, raw[support]) - yv[support]).mean())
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
        chosen = best_iteration if xv is not None else booster.current_iteration()
        fitting = {
            "dataset": data.metadata,
            "samples": len(y),
            "matrix_shape": list(x.shape),
            "mode": mode,
            "iteration_limit": rounds,
            "selected_iteration": chosen,
            "updates_attempted": update,
            "stop_reason": reason,
            "parameters": parameters,
            "native_defaults_before_first_update": defaults,
            "validation_history": history,
            "selection_evidence": selection,
            "validation_support": None
            if support is None
            else {
                "id": validation_support["id"],
                "sample_count": int(support.sum()),
                "membership_sha256": hashlib.sha256(np.packbits(support).tobytes()).hexdigest(),
            },
            "last_training_target": str(data.features.target_timestamp_utc.max()),
        }
        # Retain exactly the selected snapshot, independent of later non-improving updates.
        selected = lgb.Booster(model_str=booster.model_to_string(num_iteration=chosen))
    return TreeModel(transform, selected, config, fitting)


def load_tree(destination):
    # Family is checked against the configuration and immutable manifest by load_bundle.
    import json

    family = json.loads((Path(destination) / "manifest.json").read_text(encoding="utf-8"))[
        "model_id"
    ]
    m, transform = load_bundle(destination, family)
    config = TreeConfig(**m["configuration"])
    if config.model_id != family:
        raise ValueError("Tree model family mismatch")
    return TreeModel(
        transform, lgb.Booster(model_file=Path(destination) / "lightgbm.txt"), config, m["fitting"]
    )
