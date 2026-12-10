"""Catalog-only decision artifact adapter; no service, API or operational DB changes."""

from flowcast.decision.contracts import FULL, ORIGINAL
from flowcast.decision.inputs import Artifact


def decision_sources(catalog, version, *, required=None):
    if version not in (ORIGINAL, FULL):
        raise ValueError("Unknown decision model version")
    publication = "A-2025" if version == ORIGINAL else "B-2026"

    def artifact(key):
        return Artifact(catalog.verify(key), catalog.entries[key].sha256, version)

    result = {"statistics": artifact("statistics-" + version)}
    for name, suffix in {
        "ml": "predictions-h01-ML03.parquet",
        "statistical": "reference-h01.parquet",
        "uncertainty": "quantile-intervals.parquet",
    }.items():
        if required is not None and name not in required:
            continue
        keys = [
            k
            for k, item in catalog.entries.items()
            if k.startswith(publication + "-") and item.path.endswith("/" + suffix)
        ]
        if len(keys) != 1:
            raise ValueError("Ambiguous retained decision artifact")
        result[name] = artifact(keys[0])
    return result
