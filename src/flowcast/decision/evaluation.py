"""Complete-epoch support and separately released realized service proxies."""

import math
from dataclasses import dataclass
from fractions import Fraction

from flowcast.decision.contracts import identity
from flowcast.decision.optimization import assess
from flowcast.decision.policies import ALIASES, PRIMARY


@dataclass(frozen=True)
class Evaluation:
    decision_id: str
    support_key: tuple
    served: tuple[int, ...]
    unserved: tuple[int, ...]
    unused: tuple[int, ...]
    adjustment: int
    cost: Fraction
    utility: Fraction
    actual_total: int
    capacity: int


def evaluate(reference, decision, outcome, cutoff):
    if (
        decision.epoch != outcome.epoch
        or decision.reference_id != reference.id
        or outcome.epoch.version != reference.version
    ):
        raise ValueError("Decision/outcome/reference identity mismatch")
    if cutoff < outcome.released_at:
        raise ValueError("outcome_not_released")
    if any(v is None for v in outcome.values):
        raise ValueError("canonical_outcome_unavailable")
    checked = assess(reference.problem, (0,) * 263, decision.solution.allocation)
    served = tuple(min(x, y) for x, y in zip(checked.allocation, outcome.values, strict=True))
    unserved = tuple(y - s for y, s in zip(outcome.values, served, strict=True))
    unused = tuple(x - s for x, s in zip(checked.allocation, served, strict=True))
    cost = reference.problem.penalty * checked.adjustment
    return Evaluation(
        decision.id,
        (
            decision.epoch.origin.isoformat(),
            decision.epoch.version,
            reference.id,
            identity(
                "outcome-values-v1",
                [outcome.values, outcome.coverage, outcome.ambiguous, outcome.provenance.sha256],
            ),
        ),
        served,
        unserved,
        unused,
        checked.adjustment,
        cost,
        Fraction(sum(served)) - cost,
        sum(outcome.values),
        reference.problem.capacity,
    )


def compare_epoch(reference, epoch, decisions, failures, outcome, cutoff, policies=PRIMARY):
    own, reasons = {}, {}
    for logical in policies:
        physical = ALIASES.get(logical, logical)
        if physical in failures:
            message = failures[physical]
            reasons[logical] = (
                "required_forecast_unavailable"
                if "unavailable" in message
                else "policy_execution_failed"
            )
        elif physical not in decisions:
            reasons[logical] = "policy_execution_failed"
        else:
            try:
                if decisions[physical].epoch != epoch:
                    raise ValueError("identity_or_contract_invalid")
                own[logical] = evaluate(reference, decisions[physical], outcome, cutoff)
            except ValueError as exc:
                message = str(exc)
                reasons[logical] = (
                    message
                    if message in {"outcome_not_released", "canonical_outcome_unavailable"}
                    else "allocation_infeasible"
                )
    precedence = [
        "identity_or_contract_invalid",
        "required_forecast_unavailable",
        "policy_execution_failed",
        "allocation_infeasible",
        "outcome_not_released",
        "canonical_outcome_unavailable",
    ]
    reason = next((r for r in precedence if r in reasons.values()), "included")
    support_id = identity(
        "decision-support-v1", [reference.id, epoch.origin, policies, cutoff, reason]
    )
    return {
        "support_id": support_id,
        "reason": reason,
        "included": not reasons,
        "exclusions": reasons,
        "own": own,
    }


def ratio(numerator, denominator, reason):
    return {
        "value": Fraction(numerator, denominator) if denominator else None,
        "numerator": numerator,
        "denominator": denominator,
        "undefined_reason": None if denominator else reason,
    }


def summarize(evaluations, *, scheduled, executed, feasible, optimal):
    if (
        any(type(v) is not int or v < 0 for v in (scheduled, executed, feasible, optimal))
        or not optimal <= feasible <= executed <= scheduled
    ):
        raise ValueError("Invalid scheduled/execution counters")
    rows = tuple(evaluations)
    served = sum(sum(v.served) for v in rows)
    actual = sum(v.actual_total for v in rows)
    capacity = sum(v.capacity for v in rows)
    return {
        "epochs": len(rows),
        "scheduled": scheduled,
        "executed": executed,
        "served": served,
        "unserved": sum(sum(v.unserved) for v in rows),
        "unused": sum(sum(v.unused) for v in rows),
        "adjustment": sum(v.adjustment for v in rows),
        "cost": sum((v.cost for v in rows), Fraction()),
        "utility": sum((v.utility for v in rows), Fraction()),
        "coverage": ratio(served, actual, "zero_requests" if rows else "empty_support"),
        "utilization": ratio(served, capacity, "zero_capacity" if rows else "empty_support"),
        "feasibility": ratio(feasible, scheduled, "empty_schedule"),
        "optimality": ratio(optimal, scheduled, "empty_schedule"),
    }


def geography(evaluations, boroughs):
    rows = tuple(evaluations)
    if len(boroughs) != 263:
        raise ValueError("All-zone borough metadata required")
    result = {}
    groups = {f"zone:{i + 1}": (i,) for i in range(263)}
    groups.update(
        {f"borough:{b}": tuple(i for i, v in enumerate(boroughs) if v == b) for b in set(boroughs)}
    )
    for name, indices in sorted(groups.items()):
        served = sum(v.served[i] for v in rows for i in indices)
        actual = sum(v.served[i] + v.unserved[i] for v in rows for i in indices)
        result[name] = ratio(served, actual, "zero_requests" if rows else "empty_support")
    return result


def paired(left, right):
    if len(left) != len(right) or any(
        (a.support_key, a.actual_total, a.capacity) != (b.support_key, b.actual_total, b.capacity)
        for a, b in zip(left, right, strict=True)
    ):
        raise ValueError("Identical paired epoch support required")
    return (
        sum((a.utility - b.utility for a, b in zip(left, right, strict=True)), Fraction())
        if left
        else None
    )


def regret(causal, oracle, *, independently_verified=False):
    if not independently_verified:
        return None
    if causal.support_key != oracle.support_key:
        raise ValueError("Hindsight support mismatch")
    difference = oracle.utility - causal.utility
    if difference < 0:
        raise AssertionError("Causal utility exceeds verified hindsight optimum")
    return difference


def runtimes(attempts):
    values = sorted(a["seconds"] for a in attempts)
    if any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("Finite nonnegative attempt runtimes required")
    n = len(values)
    return {
        "attempts": n,
        "failed": sum(a["status"] != "completed" for a in attempts),
        "median": (values[(n - 1) // 2] + values[n // 2]) / 2 if n else None,
        "p95": values[math.ceil(0.95 * n) - 1] if n else None,
        "maximum": values[-1] if n else None,
        "total": sum(values),
    }
