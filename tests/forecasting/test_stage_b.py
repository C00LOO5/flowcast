import copy
import json

import numpy as np
import pandas as pd
import pytest
from test_features import panel_at

from flowcast.forecasting.experiment_ledger import FitLedger
from flowcast.forecasting.ml_data import Fold
from flowcast.forecasting.ml_evaluation import baseline_reference, point_metrics, select_development
from flowcast.forecasting.stage_b import execute_fit


def test_ledger_attempts_failures_budget_and_no_retry(tmp_path):
    ledger = FitLedger(tmp_path / "ledger.json")
    for i in range(18):
        task = {"id": str(i), "purpose": "development"}
        ledger.reserve(task)
        ledger.finish(str(i), {"status": "failed" if i == 0 else "completed", "wall_seconds": 1})
    with pytest.raises(ValueError, match="budget"):
        ledger.reserve({"id": "extra", "purpose": "development"})
    with pytest.raises(ValueError, match="retry"):
        ledger.reserve({"id": "0", "purpose": "development"})
    with pytest.raises(ValueError, match="finalized"):
        ledger.finish("0", {})
    assert ledger.read()["stage_c_reserved"] == 15


def development_records():
    records = []
    for fold, n in [("D1", 10), ("D2", 30)]:
        for model in ("ML01", "ML02", "ML03"):
            for i, candidate in enumerate(
                ("R01", "R02", "R03") if model == "ML01" else ("T1", "T2", "T3")
            ):
                records.append(
                    {
                        "task": {"fold": fold, "model_id": model, "candidate": candidate},
                        "status": "completed",
                        "result": {
                            "sample_count": n,
                            "support_sha256": fold,
                            "absolute_error_sum": n * (i + 1),
                            "selected_iteration": 3 if fold == "D1" else 4,
                        },
                    }
                )
    return records


def test_selection_pooled_support_and_deterministic_ties():
    records = development_records()
    chosen = select_development(records)
    assert chosen["ML01"]["candidate"] == "R01"
    assert chosen["ML02"]["fixed_iterations"] == 4
    tied = copy.deepcopy(records)
    for r in tied:
        r["result"]["absolute_error_sum"] = r["result"]["sample_count"]
    assert select_development(tied)["ML03"]["candidate"] == "T1"
    for mutation in ("missing", "failed", "support"):
        bad = copy.deepcopy(records)
        if mutation == "missing":
            bad.pop()
        elif mutation == "failed":
            bad[0]["status"] = "failed"
        else:
            bad[0]["result"]["support_sha256"] = "wrong"
        with pytest.raises(ValueError):
            select_development(bad)


def test_one_synthetic_end_to_end_fit_and_cache(monkeypatch, tmp_path):
    import flowcast.forecasting.stage_b as execution

    panel = panel_at(hours=80)
    fold = Fold("D1", panel.times[0], panel.times[40], panel.times[-1] + pd.Timedelta(hours=1))
    monkeypatch.setitem(execution.FOLDS, "D1", fold)
    monkeypatch.setattr(execution, "stage_b_panel", lambda *a: panel)
    destination = tmp_path / "fits/synthetic/execution"
    destination.mkdir(parents=True)
    task = {
        "id": "synthetic",
        "purpose": "development",
        "model_id": "ML01",
        "candidate": "R01",
        "fold": "D1",
        "feature_set": "F03",
        "horizon": 1,
    }
    result = execute_fit(task, destination, tmp_path, "unused")
    assert result["sample_count"] == 120 and result["converged"]
    assert (destination / "manifest.json").exists()
    reference, _ = baseline_reference(panel, fold, 1)
    with pytest.raises(ValueError, match="suspended"):
        point_metrics(reference, np.full(len(reference), np.nan))
    assert (
        json.loads((destination / "result.json").read_text())["roundtrip"][
            "max_absolute_difference"
        ]
        == 0
    )
    from flowcast.forecasting.ml_selection import publish_development_selection, verified_records

    ledger = FitLedger(tmp_path / "fit-ledger.json")
    ledger.reserve(task)
    ledger.finish(task["id"], {"status": "completed", "wall_seconds": 1, "result": result})
    assert verified_records(tmp_path, "development")[0]["result"]["sample_count"] == 120
    with pytest.raises(ValueError, match="supports|registry"):
        publish_development_selection(tmp_path)
    (destination / "predictions.parquet").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="corrupted"):
        verified_records(tmp_path, "development")


@pytest.mark.parametrize("family", ["ML02", "ML03"])
def test_cached_validation_preserves_original_round_scores_and_stopping(family):
    from flowcast.forecasting.ml_data import Dataset, dataset_batches
    from flowcast.forecasting.ml_development import fit_development_tree
    from flowcast.forecasting.trees import TreeConfig, fit_tree

    panel = panel_at(hours=1100)
    fold = Fold("D1", panel.times[0], panel.times[900], panel.times[-1] + pd.Timedelta(hours=1))

    def collect(role):
        parts = list(dataset_batches(panel, fold, role, feature_set="F03"))
        return Dataset(
            pd.concat([p.features for p in parts], ignore_index=True),
            pd.concat([p.labels for p in parts], ignore_index=True),
            parts[0].metadata,
        )

    training, validation = collect("training"), collect("evaluation")
    mask = validation.labels.target_available.to_numpy().copy()
    mask[::5] = False  # Simulate a declared baseline/candidate common-support loss.
    support = {"id": "synthetic-common", "mask": mask}
    original = fit_tree(
        training,
        TreeConfig(family),
        mode="development",
        validation=validation,
        validation_support=support,
    )
    cached = fit_development_tree(training, TreeConfig(family), validation, support)
    assert cached.fitting["selected_iteration"] == original.fitting["selected_iteration"]
    np.testing.assert_allclose(
        [r["mae"] for r in cached.fitting["validation_history"]],
        [r["mae"] for r in original.fitting["validation_history"]],
        atol=1e-10,
        rtol=0,
    )
    np.testing.assert_allclose(
        cached.predict(validation.features).prediction,
        original.predict(validation.features).prediction,
        atol=1e-10,
        rtol=0,
    )
