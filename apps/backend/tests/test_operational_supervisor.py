"""Resource history must gate downstream runs independently of terminal state."""

import importlib
import json
from dataclasses import asdict
from pathlib import Path

import pytest


@pytest.fixture
def check(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[3] / "scripts"))
    return importlib.import_module("run_resource_constrained_matrix").check_resource_history


@pytest.mark.parametrize(
    "attempt",
    [
        {
            "state": "completed",
            "resources": {"breach": "memory_or_spill_limit", "minimum_available": 8 * 1024**3},
        },
        {
            "state": "paused",
            "reason": "host_shutdown",
            "resources": {"breach": None, "minimum_available": 3 * 1024**3 - 1},
        },
        {"state": "completed"},
    ],
)
def test_terminal_state_does_not_override_resource_stop(check, attempt):
    with pytest.raises(RuntimeError, match="downstream admission stopped"):
        check(attempt)


def test_exact_available_memory_guard_boundary_is_admissible(check):
    check({"state": "completed", "resources": {"breach": None, "minimum_available": 3 * 1024**3}})


def test_planned_crash_uses_its_durable_pre_exit_resource_evidence(check):
    check(
        {
            "state": "crash_injected",
            "crash": {"resources_before_exit": {"breach": None, "minimum_available": 4 * 1024**3}},
        }
    )


@pytest.mark.parametrize("reason", ["control", "host_shutdown"])
def test_exact_planned_paused_control_is_resumable(check, reason):
    from flowcast_app.operations.experiment_policy import Case

    module = importlib.import_module("run_resource_constrained_matrix")
    info = {"state": "paused", "reason": reason, "config": json.dumps(asdict(Case("C12").config))}
    module.validate_control_recovery(info, Case("C12"))


@pytest.mark.parametrize("change", ["completed", "resource", "configuration", "policy"])
def test_control_recovery_cannot_repeat_or_reinterpret_an_experiment(check, change):
    from flowcast_app.operations.experiment_policy import Case

    module = importlib.import_module("run_resource_constrained_matrix")
    config = asdict(Case("C12").config)
    info = {"state": "paused", "reason": "control"}
    policy = Case("C12")
    if change == "completed":
        info["state"] = "completed"
    elif change == "resource":
        info["reason"] = "Cooperative memory/spill admission failed"
    elif change == "configuration":
        config["seed"] += 1
    else:
        policy = Case("F01")
    info["config"] = json.dumps(config)
    with pytest.raises(ValueError, match="exact planned-paused C12"):
        module.validate_control_recovery(info, policy)
