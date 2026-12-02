from copy import deepcopy

import numpy as np
import pytest
from test_backtesting import synthetic_panel

from flowcast.forecasting.sensitivity import paired_results


def test_paired_inputs_use_baseline_targets_and_scales():
    baseline = synthetic_panel()
    r3 = deepcopy(baseline)
    r3.policy = "r3"
    r3.values[np.isfinite(r3.values)] = 0
    left, right, shared, metrics, counts = paired_results(baseline, r3, "validation", 1, 1.0)
    assert left.target_indices.tolist() == right.target_indices.tolist()
    assert shared["fallback_assisted"].sum() == len(left.target_indices) * 2
    pooled = metrics[
        (metrics.metric == "mae")
        & (metrics.aggregation == "pooled")
        & (metrics.scoring_mode == "fallback_assisted")
        & (metrics.support_id == "paired_all_models")
    ]
    zero = pooled[pooled.model_id == "B00"]
    assert zero.value.nunique() == 1
    r3_persistence = pooled[(pooled.model_id == "B02") & (pooled.input_policy == "r3")].value.iloc[
        0
    ]
    assert r3_persistence == zero.value.iloc[0]
    assert counts.failed.sum() == 0
    r3.available = ~r3.available
    with pytest.raises(ValueError, match="align"):
        paired_results(baseline, r3, "validation", 1, 1.0)
