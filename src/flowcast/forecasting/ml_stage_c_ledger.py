"""Lightweight frozen task allocation; heavy verification stays in each worker."""

import hashlib
import json
from pathlib import Path

from flowcast.forecasting.experiment_ledger import FitLedger, now, write_json

ROOT = Path("data/processed/phase04-stage-c-v1")
STAGE_B = Path("data/processed/phase04-stage-b-v1")
FREEZE_HASH = "2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217"


def accepted_configuration():
    path = STAGE_B / "experiment-freeze-v1/configuration.json"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FREEZE_HASH:
        raise ValueError("Accepted freeze anchor mismatch")
    return json.loads(raw), STAGE_B


def tasks(config):
    keys = []
    for h in (1, 3, 6, 24):
        keys += [f"{model}-h{h:02}" for model in ("ML01", "ML02", "ML03")]
        if h == 1:
            keys += [f"U01-q{q:02}" for q in (10, 50, 90)]
    return [
        {
            "id": f"refit-B-{key}",
            "purpose": "refit",
            "key": key,
            "model_id": "U01" if key.startswith("U01") else key[:4],
            "horizon": config["models"][key]["configuration"]["horizon"],
            "configuration": config["models"][key]["configuration"],
            "feature_set": "F04",
            "iterations": config["models"][key]["fixed_iterations"],
            "fold": "B",
        }
        for key in keys
    ]


class RefitLedger(FitLedger):
    def reserve(self, task):
        value = self.read()
        entries = value["entries"]
        previous = [v for v in entries.values() if v["task"]["purpose"] != "refit"]
        config, _ = accepted_configuration()
        allowed = {t["id"]: t for t in tasks(config)}
        if (
            value["stage_a_completed"] != 3
            or len(previous) != 37
            or any(v["status"] != "completed" for v in previous)
            or task["id"] not in allowed
            or task != allowed[task["id"]]
            or task["id"] in entries
            or len(entries) >= 52
            or sum(v.get("wall_seconds", 0) for v in entries.values()) >= 24 * 3600
        ):
            raise ValueError("Frozen refit identity/55-fit budget/prior-stage gate violated")
        entries[task["id"]] = {
            "task": task,
            "status": "attempted",
            "reserved_at_utc": now(),
            "budget_charge": 1,
        }
        write_json(self.path, value)
