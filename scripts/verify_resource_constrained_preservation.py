"""Read-only protected identities and complete original131-origin evidence checks."""

import argparse
import hashlib
import json
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "data/processed/phase06c-resource-constrained-v1"
START = "771362a5448a70cef128873ff131ebbb437d0b64"
CATALOG_SHA = "b3e68de594df97e0f11117e4546de4ac79910bb4279b654abd9ee2f760228608"
CLOSURE_SHA = "b8c8b578ca8bac18f174f200a0bec5e2265811b20a460eb23f25f4416979d2bd"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def protected():
    catalog = ROOT / "apps/backend/runtime-catalog.json"
    closure = ROOT / "data/processed/phase05-closure-v1/completion-manifest.json"
    records = {
        f"data/{v['root']}/{v['path']}": v["sha256"]
        for v in json.loads(catalog.read_text())["entries"].values()
    }
    records.update(
        {
            "data/processed/phase05-closure-v1/" + v["path"]: v["sha256"]
            for v in json.loads(closure.read_text())["retained_files"]
        }
    )
    records.update(
        {
            "apps/backend/runtime-catalog.json": CATALOG_SHA,
            "data/processed/phase05-closure-v1/completion-manifest.json": CLOSURE_SHA,
        }
    )
    for path in ("uv.lock", "apps/backend/uv.lock", "apps/frontend/package-lock.json"):
        records[path] = hashlib.sha256(
            subprocess.check_output(["git", "cat-file", "--filters", f"{START}:{path}"], cwd=ROOT)
        ).hexdigest()
    actual = {name: sha(ROOT / name) for name in sorted(records)}
    mismatches = [name for name in records if actual[name] != records[name]]
    assert len(records) == 332 and not mismatches, mismatches
    ledger_path = "data/processed/phase04-stage-c-v1/refitted-models-v1/fit-ledger.json"
    ledger = json.loads((ROOT / ledger_path).read_text())
    assert all(v["status"] == "completed" for v in ledger["entries"].values())
    completed = ledger["stage_a_completed"] + sum(
        v["budget_charge"] for v in ledger["entries"].values()
    )
    assert completed == 55
    return {
        "files": len(records),
        "mismatches": mismatches,
        "identities": actual,
        "ledger_sha256": actual[ledger_path],
        "training_ledger": "55/55",
        "ledger_content": ledger,
    }


def prefix():
    baseline = json.loads((EVIDENCE / "R02-prefix-before.json").read_text())
    path = ROOT / "data/operations/phase06" / baseline["run"] / "run.sqlite"
    wal = Path(str(path) + "-wal")
    assert not wal.exists() or wal.stat().st_size == 0
    db = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    queries = {
        "predictions": "SELECT p.* FROM predictions p WHERE p.origin IN "
        "(SELECT origin FROM snapshots ORDER BY origin LIMIT131) ORDER BY p.id",
        "jobs": "SELECT j.* FROM jobs j WHERE j.snapshot IN "
        "(SELECT id FROM snapshots ORDER BY origin LIMIT131) ORDER BY j.id",
        "snapshots": "SELECT * FROM snapshots ORDER BY origin LIMIT131",
        "policy": "SELECT * FROM storage_policy",
        "config": "SELECT config,anchors FROM state",
    }
    result = {}
    try:
        for name, query in queries.items():
            digest = hashlib.sha256()
            count = 0
            for row in db.execute(query.replace("LIMIT131", "LIMIT 131")):
                values = [{"blob_hex": x.hex()} if isinstance(x, bytes) else x for x in row]
                digest.update(json.dumps(values, sort_keys=True, separators=(",", ":")).encode())
                digest.update(b"\n")
                count += 1
            result[name] = {"rows": count, "sha256": digest.hexdigest()}
        assert result == baseline["original131_prefix"], result
        return {
            "run": baseline["run"],
            "original131_prefix": result,
            "unchanged": True,
            "quick_check": db.execute("PRAGMA quick_check").fetchone()[0],
        }
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {"protected": protected(), "prefix": prefix()}
    with args.output.open("x", encoding="utf-8") as target:
        json.dump(result, target, indent=2)
    print(
        json.dumps(
            {
                "protected": result["protected"]["files"],
                "prefix_unchanged": result["prefix"]["unchanged"],
                "quick_check": result["prefix"]["quick_check"],
            }
        )
    )


if __name__ == "__main__":
    main()
