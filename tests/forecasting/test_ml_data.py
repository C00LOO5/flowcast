import json
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from test_data_protocol import publication as publication_fixture
from test_features import panel_at

from flowcast.forecasting.ml_data import (
    FOLDS,
    Dataset,
    Fold,
    InputScope,
    dataset_batches,
    load_ml_panel,
    publish_dataset,
    read_dataset,
    source_identity,
    verify_identity,
)
from flowcast.forecasting.protocol import boundary


@pytest.fixture
def canonical_publication(tmp_path):
    return publication_fixture.__wrapped__(tmp_path)


def small_data(role="training", horizon=1, feature_set="F05"):
    p = panel_at(hours=80)
    fold = Fold("synthetic", p.times[0], p.times[40], p.times[-1] + pd.Timedelta(hours=1))
    return next(dataset_batches(p, fold, role, horizon, feature_set)), p, fold


def test_folds_boundaries_and_label_mask():
    assert FOLDS["D1"].fit_end == boundary("2025-06-01")
    assert FOLDS["D2"].fit_end == boundary("2025-07-01")
    assert FOLDS["A"].evaluation_end == boundary("2025-11-01")
    for h in (1, 3, 6, 24):
        training, p, fold = small_data(horizon=h)
        assert training.features.origin_utc.min() == p.times[0]
        assert training.features.target_timestamp_utc.max() < fold.fit_end
        evaluation = next(dataset_batches(p, fold, "evaluation", h))
        assert evaluation.features.origin_utc.min() == fold.fit_end - pd.Timedelta(hours=1)
        assert evaluation.metadata["boundary_excluded_keys"] == (h - 1) * 3
    p.values[2, 0] = np.nan
    p.available[2, 0] = p.coverage[2, 0] = False
    data = next(dataset_batches(p, fold, "training"))
    assert data.metadata["unavailable_training_labels_excluded"] == 1
    assert data.labels.actual.notna().all()
    p.values[:] = np.nan
    p.available[:] = p.coverage[:] = False
    assert not list(dataset_batches(p, fold, "training"))


@pytest.mark.parametrize(
    "mutation",
    [
        "key",
        "schema",
        "version",
        "policy",
        "role",
        "horizon",
        "target",
        "negative",
        "mask",
        "cutoff",
        "dtype",
        "inf",
    ],
)
def test_dataset_contract_rejections(mutation):
    data, _, _ = small_data()
    if mutation == "key":
        data.labels.loc[0, "zone_id"] = 3
    if mutation == "schema":
        data.features["actual"] = 1
    if mutation == "version":
        data.metadata["version"] = "wrong"
    if mutation == "policy":
        data.metadata["target_policy"] = "r3"
    if mutation == "role":
        data.metadata["role"] = "other"
    if mutation == "horizon":
        data.features.loc[0, "horizon_hours"] = 2
    if mutation == "target":
        data.metadata["target_end"] = str(data.features.target_timestamp_utc.min())
    if mutation == "negative":
        data.labels.loc[0, "actual"] = -1
    if mutation == "mask":
        data.labels.loc[0, "source_coverage_available"] = False
    if mutation == "cutoff":
        data.metadata["fit_end"] = str(data.features.target_timestamp_utc.min())
    if mutation == "dtype":
        data.features["lag_origin_0"] = data.features.lag_origin_0.astype("float64")
    if mutation == "inf":
        data.features.loc[0, "lag_origin_0"] = np.inf
    with pytest.raises(ValueError):
        data.validate()


def test_evaluation_and_request_failures():
    data, p, fold = small_data("evaluation")
    data.metadata["fit_end"] = str(p.times[-1])
    with pytest.raises(ValueError, match="issuance"):
        data.validate()
    for kwargs in [
        {"role": "bad"},
        {"role": "training", "horizon": 2},
        {"role": "training", "chunk_hours": 0},
        {"role": "training", "target_end": fold.evaluation_end},
    ]:
        with pytest.raises(ValueError):
            list(dataset_batches(p, fold, **kwargs))


def test_publication_roundtrip_corruption_and_incomplete(tmp_path):
    data, _, _ = small_data()
    path = tmp_path / "dataset"
    manifest = publish_dataset([data], path)
    restored = list(read_dataset(path))[0]
    pd.testing.assert_frame_equal(data.features, restored.features)
    pd.testing.assert_frame_equal(data.labels, restored.labels)
    with pytest.raises(FileExistsError):
        publish_dataset([data], path)
    with pytest.raises(ValueError, match="empty"):
        publish_dataset([], tmp_path / "empty")
    assert not (tmp_path / "empty/manifest.json").exists()
    with pytest.raises(ValueError, match="Overlapping"):
        publish_dataset([data, data], tmp_path / "overlap")
    (path / "unexpected.txt").write_text("extra")
    with pytest.raises(ValueError, match="inventory"):
        list(read_dataset(path))
    (path / "unexpected.txt").unlink()
    (path / "0000-labels.parquet").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="digest"):
        list(read_dataset(path))
    manifest["version"] = "wrong"
    (path / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="Unsupported"):
        list(read_dataset(path))


def test_source_identities(tmp_path):
    p = tmp_path / "a.py"
    p.write_bytes(b"hello\r\n")
    identity = source_identity(["a.py"], tmp_path)
    assert verify_identity(identity, tmp_path) == {"a.py": "exact"}
    p.write_bytes(b"hello\n")
    assert verify_identity(identity, tmp_path) == {"a.py": "portable_line_endings"}
    p.write_bytes(b"different\n")
    with pytest.raises(ValueError, match="mismatch"):
        verify_identity(identity, tmp_path)
    with pytest.raises(ValueError):
        source_identity([], tmp_path)
    with pytest.raises(ValueError):
        source_identity(["../outside"], tmp_path)
    with pytest.raises(ValueError):
        verify_identity({"version": "bad"}, tmp_path)


def test_explicit_scope_and_reference_relocation(canonical_publication, tmp_path):
    settings, manifest = canonical_publication
    scope = InputScope(settings.dataset, ("2025-01",))
    panel = load_ml_panel([scope])
    assert panel.values.shape == (744, 263)
    assert panel.geography.loc[1, "Borough"] == "N/A"
    original = settings.dataset / "manifest.json"
    ref = tmp_path / "relocated.csv"
    ref.write_bytes((settings.dataset / "zones.csv").read_bytes())
    manifest["reference"]["path"] = "missing-original.csv"
    original.write_text(json.dumps(manifest))
    before = original.read_bytes()
    assert load_ml_panel([scope], reference_override=ref).values.shape == (744, 263)
    assert original.read_bytes() == before
    ref.write_text("wrong")
    with pytest.raises(ValueError, match="Reference"):
        load_ml_panel([scope], reference_override=ref)
    for scopes in [[], [replace(scope, periods=())], [replace(scope, periods=("2025-02",))]]:
        with pytest.raises(ValueError):
            load_ml_panel(scopes, reference_override=ref)
    manifest["reference"]["path"] = str(settings.dataset / "zones.csv")
    manifest["artifact_hashes"] = {}
    original.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="partition"):
        load_ml_panel([scope])
    from flowcast.preprocessing.storage import file_digest

    artifact = settings.dataset / "baseline/2025-01/utc.parquet"
    manifest["artifact_hashes"] = {"baseline/2025-01/utc.parquet": file_digest(artifact)}
    original.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="overlapping"):
        load_ml_panel([scope, scope])


def test_evaluation_unavailable_is_retained():
    _, p, fold = small_data()
    p.values[45, 0] = np.nan
    p.available[45, 0] = p.coverage[45, 0] = False
    data = next(dataset_batches(p, fold, "evaluation"))
    assert data.labels.actual.isna().sum() == 1
    assert Dataset(data.features, data.labels, data.metadata).validate() is not None
