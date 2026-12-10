from pathlib import Path
from types import SimpleNamespace

import pytest
from flowcast_app.decision import decision_sources

from flowcast.decision.contracts import FULL, ORIGINAL


@pytest.mark.parametrize("version,prefix", [(ORIGINAL, "A-2025"), (FULL, "B-2026")])
def test_catalog_adapter_preserves_version_and_digest(version, prefix):
    entries = {"statistics-" + version: SimpleNamespace(path="stats.npz", sha256="a" * 64)}
    for i, suffix in enumerate(
        ("predictions-h01-ML03.parquet", "reference-h01.parquet", "quantile-intervals.parquet")
    ):
        entries[f"{prefix}-{i}"] = SimpleNamespace(path="accepted/" + suffix, sha256="b" * 64)
    catalog = SimpleNamespace(entries=entries, verify=lambda key: Path(entries[key].path))
    result = decision_sources(catalog, version)
    assert set(result) == {"statistics", "ml", "statistical", "uncertainty"}
    assert all(v.version == version for v in result.values())
    assert result["statistics"].sha256 == "a" * 64
    entries.pop(prefix + "-0")
    with pytest.raises(ValueError):
        decision_sources(catalog, version)
    with pytest.raises(ValueError):
        decision_sources(catalog, "unknown")
