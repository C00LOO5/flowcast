"""Finite Stage B fit allocation and timestamped, auditable attempt accounting."""

import json
from datetime import UTC, datetime
from pathlib import Path

LIMITS = {"development": 18, "ablation": 5, "point": 11, "quantile": 3}


def now():
    return datetime.now(UTC).isoformat()


def write_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


class FitLedger:
    def __init__(self, path):
        self.path = Path(path)

    def read(self):
        if not self.path.exists():
            return {
                "version": "phase04-fit-ledger-v1",
                "stage_a_completed": 3,
                "stage_b_limit": 37,
                "stage_c_reserved": 15,
                "entries": {},
            }
        value = json.loads(self.path.read_text(encoding="utf-8"))
        if value["version"] != "phase04-fit-ledger-v1":
            raise ValueError("Unsupported fit ledger")
        return value

    def reserve(self, task):
        value = self.read()
        entries = value["entries"]
        if task["id"] in entries:
            raise ValueError("Fit already attempted; no unapproved retry")
        purpose = task["purpose"]
        if (
            purpose not in LIMITS
            or len(entries) >= 37
            or sum(v["task"]["purpose"] == purpose for v in entries.values()) >= LIMITS[purpose]
            or sum(v.get("wall_seconds", 0) for v in entries.values()) >= 24 * 3600
        ):
            raise ValueError("Approved experiment/resource budget exhausted")
        entries[task["id"]] = {
            "task": task,
            "status": "attempted",
            "reserved_at_utc": now(),
            "budget_charge": 1,
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        write_json(self.path, value)

    def finish(self, task_id, result):
        value = self.read()
        if value["entries"][task_id]["status"] != "attempted":
            raise ValueError("Attempt already finalized")
        value["entries"][task_id].update(result)
        value["entries"][task_id]["finished_at_utc"] = now()
        write_json(self.path, value)
