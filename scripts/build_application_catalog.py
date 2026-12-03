"""Build the tracked local-runtime index from explicitly accepted scientific anchors.

Maintenance command, never run during application startup or artifact import.
It reads retained evidence; it does not fit, evaluate or regenerate publications.
"""

import hashlib
import json
from pathlib import Path

from flowcast.config import PROJECT_ROOT
from flowcast.preprocessing.storage import file_digest

ANCHORS = {
    "phase02-remediation-2025-v1/manifest.json": (
        "d5c874baf6e344afce3bd28114d3aff2cadc23161918d40d88f6b85ec26c0525"
    ),
    "phase04-baseline-2026-q1-v1/manifest.json": (
        "898eb3841e55dc84a52b62462fb35ee196e5b8036ac785321c22434b85e9b684"
    ),
    "phase04-stage-b-v1/experiment-freeze-v1/configuration.json": (
        "2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217"
    ),
    "phase04-stage-c-v1/generalization-v1/manifest.json": (
        "6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674"
    ),
}


def build():
    processed = PROJECT_ROOT / "data/processed"
    for path, digest in ANCHORS.items():
        if file_digest(processed / path) != digest:
            raise ValueError("Accepted anchor mismatch")
    entries, capabilities, lookup = {}, {}, {}

    def add(key, path, role, root="processed", metadata=None):
        relative = str(path).replace("\\", "/")
        existing = lookup.get((root, relative))
        if existing:
            return existing
        file = PROJECT_ROOT / "data" / root / path
        entries[key] = {
            "root": root,
            "path": relative,
            "sha256": file_digest(file),
            "role": role,
            "dependencies": [],
            "metadata": metadata or {},
        }
        lookup[root, relative] = key
        return key

    def publication(key, relative, role):
        path = processed / relative
        manifest = json.loads((path / "manifest.json").read_text())
        anchor = add(
            key,
            Path(relative) / "manifest.json",
            role,
            metadata={"schema_version": manifest.get("version", manifest.get("schema_version"))},
        )
        for name, digest in manifest.get("artifact_hashes", {}).items():
            child_path = Path(relative) / name
            child = add(
                key + "-" + hashlib.sha256(name.encode()).hexdigest()[:12], child_path, role
            )
            entries[child]["metadata"]["publication_id"] = anchor
            if entries[child]["sha256"] != digest:
                raise ValueError("Publication child mismatch")
            entries[anchor]["dependencies"].append(child)
        return anchor

    add("reference", Path("taxi_zone_lookup.csv"), "zone_reference", "raw")
    for version, directory in [
        ("2025", "phase02-remediation-2025-v1"),
        ("q1-2026", "phase04-baseline-2026-q1-v1"),
    ]:
        anchor = add(
            "observations-" + version,
            Path(directory) / "manifest.json",
            "observations",
            metadata={"policy": "baseline"},
        )
        manifest = json.loads((processed / directory / "manifest.json").read_text())
        entries[anchor]["metadata"].update(
            {
                "schema_version": manifest["schema_version"],
                "coverage_policy": manifest["coverage_policy"],
                "timezone": "America/New_York",
                "reference_sha256": manifest["reference"]["sha256"],
                "sources": [
                    {"period": month["period"], "sha256": month["sha256"]}
                    for month in manifest["months"]
                ],
            }
        )
        parts = []
        for month in manifest["months"]:
            period = month["period"]
            part = add(
                "observations-" + period,
                Path(directory) / "baseline" / period / "utc.parquet",
                "observation_partition",
                metadata={"period": period, "policy": "baseline"},
            )
            assert (
                entries[part]["sha256"]
                == manifest["artifact_hashes"][f"baseline/{period}/utc.parquet"]
            )
            entries[part]["dependencies"] = [anchor, "reference"]
            parts.append(part)
        capabilities[anchor] = ["reference", anchor, *parts]
    b = "phase04-stage-b-v1"
    c = "phase04-stage-c-v1"
    freeze_pub = publication("freeze-completion", b + "/experiment-freeze-v1", "freeze")
    freeze_id = lookup["processed", b + "/experiment-freeze-v1/configuration.json"]
    entries["freeze"] = dict(entries[freeze_id])
    cfg = json.loads((processed / entries["freeze"]["path"]).read_text())
    dependencies = ["freeze", freeze_pub]
    for name in cfg["evidence_hashes"]:
        dependencies.append(publication("selection-" + name, b + "/" + name, "selection"))
    for version, relative in [
        ("original-2025-jan-aug", b + "/references/A-statistics-v1"),
        ("full-2025", c + "/statistics-B-v1"),
    ]:
        anchor = publication("statistics-manifest-" + version, relative, "statistics")
        stats = add("statistics-" + version, Path(relative) / "statistics.npz", "statistics")
        entries["statistics-" + version] = dict(entries[stats])
        entries[anchor]["dependencies"] = sorted(set(entries[anchor]["dependencies"] + [stats]))
        capabilities["statistics:" + version] = ["reference", anchor]
        if version.startswith("original"):
            dependencies.append(anchor)
    idx_pub = publication("refitted-completion", c + "/refitted-models-v1", "model_index")
    index_name = c + "/refitted-models-v1/models.json"
    entries["refitted-index"] = dict(entries[lookup["processed", index_name]])
    idx = json.loads((processed / index_name).read_text())
    for version, directory, models in [
        ("original-2025-jan-aug", b, cfg["models"]),
        ("full-2025", c, idx["models"]),
    ]:
        for key, item in models.items():
            identity = version + "-" + key
            manifest = publication(identity, directory + "/" + item["path"], "model")
            assert entries[manifest]["sha256"] == item["manifest_sha256"]
            saved = json.loads((processed / entries[manifest]["path"]).read_text())
            fit = saved["fitting"]["dataset"]
            entries[manifest]["metadata"].update(
                {
                    "model_id": saved["model_id"],
                    "model_version": version,
                    "configuration": saved["configuration"],
                    "fit_start": fit["fit_start"],
                    "fit_end": fit["fit_end"],
                    "feature_contract": {
                        k: fit["feature_contract"][k] for k in ("version", "feature_set")
                    },
                    "source_identity": saved["source_identity"],
                    "versions": saved["versions"],
                    "transform_sha256": saved["artifact_hashes"]["transform.json"],
                    "selection_available_at_utc": "2025-11-01T04:00:00Z"
                    if version.startswith("original")
                    else "2026-01-01T05:00:00Z",
                }
            )
            capabilities[identity] = ["reference", "freeze", manifest]
            if version == "full-2025":
                capabilities[identity] += [idx_pub, "refitted-index"]
            else:
                # Strict freeze loading traverses every original manifest.
                bare = identity + "-identity"
                entries[bare] = {**entries[manifest], "dependencies": []}
                dependencies.append(bare)
    entries["freeze"]["dependencies"] = list(
        dict.fromkeys(d for d in dependencies if d != "freeze")
    )
    capabilities["freeze"] = ["freeze"]
    for evidence, directory in [
        ("A-2025", c + "/historical-comparison-v1"),
        ("B-2026", c + "/generalization-v1"),
    ]:
        anchor = publication(evidence, directory, "retained_evaluation")
        capabilities["replay:" + evidence] = [anchor]
        capabilities["evaluations:" + evidence] = [anchor]
    validation = []
    for key, item in cfg["models"].items():
        if key.startswith("ML"):
            relative = str(Path(b) / item["path"] / ".." / "predictions.parquet")
            relative = (processed / relative).resolve().relative_to(processed.resolve())
            validation.append(add("validation-" + key, relative, "retained_prediction"))
    for h in (1, 3, 6, 24):
        validation.append(
            publication(
                f"validation-reference-h{h:02}",
                f"{b}/references/A-h{h:02}",
                "statistical_reference",
            )
        )
    validation += [
        publication("validation-point", b + "/final-validation-v1", "metrics"),
        publication("validation-uncertainty", b + "/uncertainty-validation-v1", "uncertainty"),
    ]
    capabilities["replay:validation-2025"] = validation
    capabilities["evaluations:validation-2025"] = validation
    supplement = publication(
        "validation-supplement", "phase04-validation-uncertainty-supplement-v1", "supplement"
    )
    capabilities["validation-supplement"] = [supplement]
    # Full statistical row metadata for original retained A replay.
    phase03 = "phase03-test-v1"
    anchor = add("phase03-test", Path(phase03) / "manifest.json", "statistical_replay")
    m = json.loads((processed / phase03 / "manifest.json").read_text())
    for h in (1, 3, 6, 24):
        for model in range(7):
            path = f"evaluation/test/baseline/h{h:02}-B{model:02}.parquet"
            child = add(f"A-B{model:02}-h{h:02}", Path(phase03) / path, "statistical_replay")
            assert entries[child]["sha256"] == m["artifact_hashes"][path]
            entries[anchor]["dependencies"].append(child)
    capabilities["replay:A-2025"].append(anchor)
    geometry = PROJECT_ROOT / "data/reference/taxi-zones-v1/manifest.json"
    if geometry.exists():
        manifest = json.loads(geometry.read_text())
        anchor = add("geometry", Path("taxi-zones-v1/manifest.json"), "geometry", "reference")
        entries[anchor]["metadata"].update(
            {"acquisition": manifest["acquisition"], "conversion": manifest["conversion"]}
        )
        for name, digest in manifest["artifact_hashes"].items():
            child = add(
                "geometry-" + name.replace(".", "-"),
                Path("taxi-zones-v1") / name,
                "geometry",
                "reference",
            )
            assert entries[child]["sha256"] == digest
            entries[anchor]["dependencies"].append(child)
        capabilities["geometry"] = [anchor]
    destination = PROJECT_ROOT / "apps/backend/runtime-catalog.json"
    destination.write_text(
        json.dumps(
            {
                "version": "phase05-runtime-catalog-v1",
                "entries": entries,
                "capabilities": capabilities,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Catalog: {len(entries)} pinned files; {len(capabilities)} capabilities")


if __name__ == "__main__":
    build()
