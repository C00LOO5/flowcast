import hashlib
import json
from pathlib import Path

import pytest
from flowcast_app.catalog import Catalog
from flowcast_app.config import Settings, safe_path
from flowcast_app.errors import AppError
from flowcast_app.resources import Resources
from pydantic import ValidationError


@pytest.fixture
def tiny(tmp_path):
    root = tmp_path / "data/raw"
    root.mkdir(parents=True)
    (root / "reference.csv").write_bytes(b"reference")
    manifest = {
        "version": "phase05-runtime-catalog-v1",
        "entries": {
            "ref": {
                "root": "raw",
                "path": "reference.csv",
                "role": "reference",
                "sha256": hashlib.sha256(b"reference").hexdigest(),
            },
            "optional": {
                "root": "raw",
                "path": "optional",
                "role": "optional",
                "sha256": hashlib.sha256(b"optional").hexdigest(),
            },
        },
        "capabilities": {"required": ["ref"], "optional": ["optional"]},
    }
    catalog = tmp_path / "catalog.json"
    catalog.write_text(json.dumps(manifest))
    return Settings(workspace=tmp_path, catalog_path=catalog), manifest


def test_catalog_integrity_optional_and_mutation(tiny):
    settings, _ = tiny
    c = Catalog(settings)
    assert [s["status"] for s in c.statuses()] == ["ready", "missing"]
    assert c.provenance("ref")["role"] == "reference"
    c.path("ref").write_bytes(b"corrupt")
    with pytest.raises(AppError) as error:
        c.require("required")
    assert error.value.details["reason"] == "artifact_invalid"
    with pytest.raises(AppError, match="Unknown"):
        c.provenance("unknown")
    with pytest.raises(AppError, match="Unknown"):
        c.require("unknown")


def test_graph_paths_and_configuration(tiny, tmp_path):
    settings, manifest = tiny
    for path in ["../escape", str(tmp_path.resolve())]:
        with pytest.raises(ValueError):
            safe_path(tmp_path, path)
    with pytest.raises(ValidationError):
        Settings(workspace=tmp_path, temp_relative="../escape")
    with pytest.raises(ValidationError):
        Settings(cache_bundles=9)
    manifest["entries"]["ref"]["dependencies"] = ["ref"]
    settings.catalog_path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="graph"):
        Catalog(settings)


def test_import_verified_no_overwrite(tiny, tmp_path):
    settings, _ = tiny
    destination = tmp_path / "relocated"
    c = Catalog(settings.model_copy(update={"workspace": destination}))
    result = c.import_local(settings.workspace)
    assert result["copied"] == ["ref"]
    assert c.import_local(settings.workspace)["copied"] == []
    c.path("ref").write_bytes(b"other")
    with pytest.raises(AppError):
        c.import_local(settings.workspace)


def test_admission_release_and_duckdb(tiny):
    settings, _ = tiny
    resource = Resources(settings)
    with resource.admit():
        with resource.admit():
            with pytest.raises(AppError) as error:
                with resource.admit():
                    pass
            assert error.value.status == 429
        with pytest.raises(AppError):
            with resource.admit(heavy=True):
                pass
    with resource.admit(heavy=True):
        with pytest.raises(AppError):
            with resource.admit():
                pass
    with pytest.raises(RuntimeError), resource.admit(heavy=True):
        raise RuntimeError("failed work")
    assert not resource.inference and resource.readers == 0
    with resource.connection() as con:
        assert con.execute("select 42").fetchone()[0] == 42
    assert list((settings.workspace / settings.temp_relative).iterdir()) == []
    (settings.workspace / settings.temp_relative / "retained.tmp").write_bytes(
        b"x" * settings.spill_bytes if settings.spill_bytes < 2048 else b"x" * 1024
    )
    small = Resources(settings.model_copy(update={"spill_bytes": 1024}))
    with pytest.raises(AppError, match="storage"):
        with small.connection():
            pass


def test_link_rejection(tmp_path):
    # Symlink creation can require Windows privileges. Use a mocked link predicate.
    from unittest.mock import patch

    with patch.object(Path, "is_symlink", return_value=True):
        with pytest.raises(ValueError, match="links"):
            safe_path(tmp_path, "child")
