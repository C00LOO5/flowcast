import copy
import json
from types import SimpleNamespace

import pytest
from flowcast_app.errors import AppError
from flowcast_app.registry import FULL, ORIGINAL, Registry


@pytest.fixture
def registry(tmp_path, monkeypatch):
    keys = [f"ML0{m}-h{h:02}" for m in (1, 2, 3) for h in (1, 3, 6, 24)]
    config = {
        "feature_contract": {"feature_set": "F04"},
        "models": {k: {"configuration": {"key": k}} for k in keys},
    }
    index = {
        "freeze_sha256": "freeze",
        "models": {
            k: {
                "path": f"fits/{k}",
                "manifest_sha256": k,
                "configuration": {"key": k},
                "transform_sha256": "transform",
            }
            for k in keys
        },
    }
    location = tmp_path / "index/models.json"
    location.parent.mkdir()
    location.write_text(json.dumps(index))
    data = {
        "feature_contract": config["feature_contract"],
        "role": "training",
        "fit_start": "2025-01-01T05:00:00Z",
        "fit_end": "2026-01-01T05:00:00Z",
        "input_provenance": {
            "publications": [
                {
                    "manifest_sha256": "observations",
                    "periods": [f"2025-{m:02}" for m in range(1, 13)],
                }
            ]
        },
    }
    catalog = SimpleNamespace(
        settings=SimpleNamespace(cache_bundles=3),
        require=lambda key: None,
        path=lambda key: location,
        verify=lambda key: location,
        entries={
            "freeze": SimpleNamespace(sha256="freeze"),
            "observations-2025": SimpleNamespace(sha256="observations"),
        },
    )
    monkeypatch.setattr("flowcast_app.registry.load_freeze", lambda path: (config, tmp_path))

    def load(path, reference):
        key = path.name
        return SimpleNamespace(
            digest=key,
            manifest={
                "configuration": {"key": key},
                "artifact_hashes": {"transform.json": "transform"},
                "fitting": {"dataset": copy.deepcopy(data), "training_engine_source_identity": {}},
            },
        )

    monkeypatch.setattr("flowcast_app.registry.load_model", load)
    monkeypatch.setattr("flowcast_app.registry.verify_identity", lambda identity: {})
    monkeypatch.setattr(
        "flowcast_app.registry.frozen_model", lambda cfg, root, key, ref: load(tmp_path / key, ref)
    )
    return Registry(catalog), data, location


def test_frozen_identity_cache_bounds_and_scope(registry):
    r, data, location = registry
    first = r.get(FULL, "ML03-h01")
    assert r.get(FULL, "ML03-h01") is first and r.hits == 1
    for key in ("ML02-h01", "ML01-h01", "ML03-h03"):
        r.get(FULL, key)
    assert len(r.cache) == 3 and f"{FULL}-ML03-h01" not in r.cache
    assert r.get(ORIGINAL, "ML03-h01").digest == "ML03-h01"
    r.close()
    data["fit_end"] = "2026-02-01T05:00:00Z"
    with pytest.raises(AppError):
        r.get(FULL, "ML03-h01")
    data["fit_end"] = "2026-01-01T05:00:00Z"
    index = json.loads(location.read_text())
    index["models"]["ML03-h01"]["path"] = "../escape"
    location.write_text(json.dumps(index))
    with pytest.raises(ValueError):
        r.get(FULL, "ML03-h01")


def test_index_configuration_and_registry_rejection(registry):
    r, _, location = registry
    index = json.loads(location.read_text())
    index["models"]["ML03-h01"]["configuration"] = {}
    location.write_text(json.dumps(index))
    with pytest.raises(AppError):
        r.get(FULL, "ML03-h01")
    index["models"].pop("ML02-h01")
    location.write_text(json.dumps(index))
    with pytest.raises(AppError):
        r.get(FULL, "ML03-h01")


def test_saved_statistics_immutable_scope_and_shape(registry, tmp_path):
    import numpy as np
    from flowcast_app.registry import CUTOFF

    r, _, _ = registry
    path = tmp_path / "statistics.npz"

    def save(zones):
        np.savez(path, zones=zones, zone_mean=np.ones(263), calendar_mean=np.full((168, 263), 2.0))

    save(np.arange(1, 264))
    r.catalog.verify = lambda key: path
    for version in (FULL, ORIGINAL):
        fitted = r.fitted(version)
        assert fitted.training_end == CUTOFF[version] - __import__("pandas").Timedelta(hours=1)
        assert r.fitted(version) is fitted
        with pytest.raises(ValueError):
            fitted.zone_mean[0] = 99
    r.close()
    save(np.arange(263))
    with pytest.raises(AppError):
        r.fitted(FULL)
