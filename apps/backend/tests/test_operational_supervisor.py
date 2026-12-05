"""Resource history must gate downstream runs independently of terminal state."""

import importlib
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
