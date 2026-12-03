import json

import pandas as pd
import pytest
from test_ml_data import small_data

from flowcast.forecasting.experiment_ledger import write_json
from flowcast.forecasting.ml_ablation import publish_ablation_selection
from flowcast.forecasting.ml_analysis import (
    permutation_groups,
    publish_interpretability,
    publish_uncertainty,
)
from flowcast.forecasting.ml_data import Fold
from flowcast.forecasting.ml_evaluation import baseline_reference
from flowcast.forecasting.ridge import fit_ridge
from flowcast.forecasting.stage_b import cached_features
from flowcast.forecasting.trees import fit_tree


def test_ablation_selects_smaller_best_set_and_rejects_retuning(monkeypatch, tmp_path):
    records = []
    for i, mae in enumerate([5.0, 3.0, 4.0, 4.0, 4.0], 1):
        path = tmp_path / str(i)
        (path / "model").mkdir(parents=True)
        (path / "model/toy.txt").write_text("toy")
        pd.DataFrame({"aggregation": ["pooled"], "metric": ["mae"], "value": [mae]}).to_parquet(
            path / "metrics.parquet"
        )
        records.append(
            {
                "task": {
                    "feature_set": f"F{i:02}",
                    "model_id": "ML02",
                    "horizon": 1,
                    "candidate": "T1",
                    "iterations": 3,
                    "selection": {},
                },
                "artifact_path": str(path),
                "result": {
                    "mae": mae,
                    "support_sha256": "same",
                    "raw_feature_dimensions": i,
                    "sample_count": 100,
                    "fit_seconds": 1,
                    "evaluation_rows": 100,
                    "model_manifest_sha256": "toy",
                    "clipping": [{"final_available": 100}],
                },
            }
        )
    monkeypatch.setattr("flowcast.forecasting.ml_ablation.verified_records", lambda *a: records)
    assert publish_ablation_selection(tmp_path)["feature_set"] == "F02"
    records[-1]["task"]["candidate"] = "T2"
    with pytest.raises(ValueError):
        publish_ablation_selection(tmp_path)


def test_interpretability_and_uncertainty_publication(monkeypatch, tmp_path):
    import flowcast.forecasting.ml_analysis as analysis

    data, panel, fold = small_data(feature_set="F03")
    fold = Fold("A", fold.fit_start, fold.fit_end, fold.evaluation_end)
    monkeypatch.setitem(analysis.FOLDS, "A", fold)
    monkeypatch.setattr(analysis, "stage_b_panel", lambda *a: panel)
    root = tmp_path
    cached_features(panel, root, 1, "F05")
    reference, _ = baseline_reference(panel, fold, 1)
    (root / "references/A-h01").mkdir(parents=True)
    reference.to_parquet(root / "references/A-h01/reference.parquet")
    ridge_path = root / "fits/development-D2-ML01-R01/execution/model"
    fit_ridge(data).save(ridge_path, data.features)
    tree_path = root / "fits/toy/execution/model"
    fit_tree(data, mode="pilot", iterations=3).save(tree_path, data.features)
    (root / "development-selection-v1").mkdir()
    write_json(root / "development-selection-v1/selection.json", {"ML01": {"candidate": "R01"}})
    (root / "ablation-selection-v1").mkdir()
    write_json(
        root / "ablation-selection-v1/selection.json",
        {"feature_set": "F03", "artifact_path": str(tree_path.parent)},
    )
    rows = publish_interpretability(root, "synthetic")
    assert len(rows) == 3 and all(r["sample_rows"] == 120 for r in rows)
    groups = permutation_groups("F03")
    assert "lag_missing_1" in groups["F02"] and "lag_missing_1" not in groups["F03"]
    records = []
    for alpha, offset in [(0.1, -1), (0.5, 0), (0.9, 1)]:
        path = root / f"q{alpha}"
        path.mkdir()
        pd.DataFrame(
            {"raw_prediction": reference.actual.to_numpy(dtype=float) + offset}
        ).to_parquet(path / "predictions.parquet")
        records.append(
            {
                "task": {"alpha": alpha},
                "artifact_path": str(path),
                "result": {"model_manifest_sha256": f"synthetic-{alpha}"},
            }
        )
    monkeypatch.setattr(analysis, "verified_records", lambda *a: records)
    summary = publish_uncertainty(root, "synthetic")
    assert summary["empirical_coverage"] == 1 and summary["sample_count"] == 120
    assert (
        json.loads((root / "uncertainty-validation-v1/manifest.json").read_text())["version"]
        == "phase04-uncertainty-v1"
    )
