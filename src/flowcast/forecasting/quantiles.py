"""U01 h1 quantiles with inherited fixed ML02 configuration; no extra selection."""

from dataclasses import asdict, dataclass
from pathlib import Path

import lightgbm as lgb
from threadpoolctl import threadpool_limits

from flowcast.forecasting.ml_common import Transform, complete_bundle, load_bundle, verify_roundtrip
from flowcast.forecasting.ml_data import source_identity, verify_identity
from flowcast.forecasting.trees import TreeConfig, TreeModel


@dataclass(frozen=True)
class QuantileConfig:
    alpha: float
    candidate: str
    horizon: int = 1
    model_id: str = "U01"

    def __post_init__(self):
        if self.alpha not in (0.1, 0.5, 0.9) or self.horizon != 1 or self.model_id != "U01":
            raise ValueError("Only the approved h1 quantiles are supported")
        TreeConfig("ML02", self.candidate, 1)


@dataclass
class QuantileModel(TreeModel):
    def save(self, destination, verification_features):
        destination = Path(destination)
        destination.mkdir(parents=True, exist_ok=False)
        self.booster.save_model(
            destination / "lightgbm.txt", num_iteration=self.fitting["selected_iteration"]
        )
        restored = QuantileModel(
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
            "U01",
            asdict(self.config),
            self.transform,
            self.fitting,
            ["lightgbm.txt"],
            check,
            "src/flowcast/forecasting/quantiles.py",
        )


def fit_quantile(data, config, selection):
    data.validate()
    best = selection.get("best_iterations", {})
    import numpy as np

    if (
        data.metadata["role"] != "training"
        or data.metadata["horizon"] != 1
        or selection["model_id"] != "ML02"
        or selection["candidate"] != config.candidate
        or set(best) != {"D1", "D2"}
    ):
        raise ValueError("Quantiles must inherit approved ML02 development selection")
    iterations = int(np.ceil(np.median(list(best.values()))))
    if not 1 <= iterations <= 1000 or iterations != selection["fixed_iterations"]:
        raise ValueError("Invalid inherited quantile iteration count")
    transform = Transform.fit(data)
    x = transform.tree_matrix(data.features)
    parameters = TreeConfig("ML02", config.candidate).parameters(iterations)
    parameters.update({"objective": "quantile", "alpha": config.alpha})
    with threadpool_limits(limits=4):
        training = lgb.Dataset(
            x,
            label=data.labels.actual.to_numpy(dtype=float),
            categorical_feature=list(transform.categories),
            params=parameters,
        )
        booster = lgb.Booster(params=parameters, train_set=training)
        defaults = (
            booster.model_to_string().split("parameters:\n", 1)[1].split("end of parameters", 1)[0]
        )
        for _update in range(1, iterations + 1):
            if booster.update():
                break
        fitting = {
            "dataset": data.metadata,
            "samples": len(x),
            "matrix_shape": list(x.shape),
            "mode": "fixed_quantile",
            "selected_iteration": booster.current_iteration(),
            "iteration_limit": iterations,
            "updates_attempted": _update,
            "stop_reason": "iteration_limit" if _update == iterations else "no_further_splits",
            "parameters": parameters,
            "native_defaults_before_first_update": defaults,
            "selection_evidence": selection,
            "dependency_source_identity": source_identity(["src/flowcast/forecasting/trees.py"]),
        }
    return QuantileModel(transform, booster, config, fitting)


def load_quantile(destination):
    m, transform = load_bundle(destination, "U01")
    verify_identity(m["fitting"]["dependency_source_identity"])
    return QuantileModel(
        transform,
        lgb.Booster(model_file=Path(destination) / "lightgbm.txt"),
        QuantileConfig(**m["configuration"]),
        m["fitting"],
    )
