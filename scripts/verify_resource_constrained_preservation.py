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
MANIFESTS = {
    "phase06b-verification-v1/completion-evidence.json": (
        "2459c1319ac9ca409f8d69446c478b653a36b286ad3a77c90cd954c92d8d0806"
    ),
    "phase06c-verification-v1/completion-evidence.json": (
        "e9f4d8ace0db332412659051a38ea103c5abc816f61bc46c489bc9e9a2ac6786"
    ),
    "phase06-m069-continuation-v1/continuation-evidence.json": (
        "01a5acfb2a0eb087e76c9e1d73095b597bdc9a50e63ad5c21c86b4c27418b867"
    ),
    "phase06c-continuation-v2/completion-evidence.json": (
        "dc2feb2f6f470c408c8af1989dbd56ccf1ffd84b8a7852062cb603e87b99b598"
    ),
}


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


def accepted():
    permitted_docs = {
        "apps/backend/README.md",
        "docs/development-log.md",
        "docs/technical-debt.md",
        "docs/plans/phase-06.md",
        "docs/plans/phase-06-storage-retention.md",
        "docs/research/028-phase06-operational-experiments.md",
        "docs/operational-simulation-specification.md",
        "docs/operational-monitoring-specification.md",
        "docs/decisions/029-lossless-operational-storage-and-conditional-envelope.md",
    }
    r02 = "data/operations/phase06/4462215a1cc94d7f810a00546142bb5c/"
    checks = []
    for relative, expected in MANIFESTS.items():
        path = ROOT / "data/processed" / relative
        assert sha(path) == expected, str(path)
        manifest = json.loads(path.read_text())
        count, changes = 0, []
        for item in manifest["files"]:
            name, expected = item["path"], item["sha256"]
            source = ROOT / name
            if source.is_file() and sha(source) == expected:
                count += 1
                continue
            if name in permitted_docs:
                reason = "authorized versioned documentation; historical manifest preserved"
            elif name == r02 + "run.sqlite":
                reason = "authorized same-run progression; original131-prefix verified separately"
            elif name == r02 + "operation-00.jsonl":
                with source.open("rb") as stream:
                    assert hashlib.sha256(stream.read(item["bytes"])).hexdigest() == expected
                reason = "append-only log; original byte prefix exact"
            elif name in (r02 + "run.sqlite-shm", r02 + "run.sqlite-wal"):
                assert name.endswith("-shm") or not source.exists() or source.stat().st_size == 0
                reason = (
                    "volatile SQLite sidecar; checkpointed durable database verified separately"
                )
            else:
                raise AssertionError(f"Unexpected accepted evidence change: {name}")
            changes.append({"path": name, "reason": reason})
        checks.append(
            {
                "manifest": str(path.relative_to(ROOT)),
                "manifest_sha256": sha(path),
                "members": len(manifest["files"]),
                "immutable_members_verified": count,
                "authorized_changes": changes,
                "unexpected_mismatches": [],
            }
        )
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {"protected": protected(), "prefix": prefix(), "accepted": accepted()}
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
