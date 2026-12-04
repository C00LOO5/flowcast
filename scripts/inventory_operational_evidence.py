"""Read-only logical retention inventory; no link traversal, deletion or cleanup."""

import argparse
import json
import os
import shutil
from datetime import UTC, datetime
from pathlib import Path


def measure(root):
    total, files, skipped = 0, 0, 0
    if not root.exists():
        return {"bytes": 0, "files": 0, "skipped_reparse": 0}
    if root.is_file():
        return {"bytes": root.stat().st_size, "files": 1, "skipped_reparse": 0}
    for folder, dirs, names in os.walk(root, followlinks=False):
        retained = []
        for name in dirs:
            path = Path(folder, name)
            if path.is_symlink() or path.is_junction():
                skipped += 1
            else:
                retained.append(name)
        dirs[:] = retained
        for name in names:
            path = Path(folder, name)
            if path.is_symlink():
                skipped += 1
                continue
            try:
                total += path.stat().st_size
                files += 1
            except FileNotFoundError:
                # Active logs/WAL may disappear while an explicitly live inventory runs.
                skipped += 1
    return {"bytes": total, "files": files, "skipped_reparse": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    roots = [
        "data/raw",
        "data/reference",
        "data/processed",
        "data/tmp",
        "data/operations",
        ".venv",
        "apps/backend/.venv",
        "apps/frontend/node_modules",
        "apps/frontend/dist",
        ".git",
    ]
    phase = [root / "data/operations/phase06"] + [
        p
        for pattern in [
            "data/tmp/phase06b*",
            "data/tmp/phase06c*",
            "data/processed/phase06b*",
            "data/processed/phase06c*",
        ]
        for p in root.glob(pattern)
    ]
    phase = [p for p in phase if not p.is_symlink() and not p.is_junction()]
    records = {p.relative_to(root).as_posix(): measure(p) for p in phase}
    result = {
        "actual_at_utc": datetime.now(UTC).isoformat(),
        "method": "logical file bytes; no reparse traversal; not allocation or recovered space",
        "workspace": measure(root),
        "retained_roots": {name: measure(root / name) for name in roots},
        "phase06_roots": records,
        "phase06_aggregate_bytes": sum(v["bytes"] for v in records.values()),
        "run_roots": {
            p.relative_to(root).as_posix(): measure(p)
            for p in (root / "data/operations/phase06").iterdir()
            if p.is_dir() and not p.is_junction() and not p.is_symlink()
        },
        "new_disposable_fixture_candidates": {
            k: v
            for k, v in records.items()
            if k.startswith("data/tmp/phase06c") and "checks" not in k and "spill" not in k
        },
        "free_disk_bytes": shutil.disk_usage(root).free,
        "deleted_bytes": 0,
        "limitation": "Metadata walk; output excluded; active databases/WAL can change",
    }
    with args.output.open("x", encoding="utf-8") as target:
        json.dump(result, target, indent=2)
    print(
        json.dumps(
            {
                k: result[k]
                for k in (
                    "workspace",
                    "phase06_aggregate_bytes",
                    "free_disk_bytes",
                    "deleted_bytes",
                )
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
