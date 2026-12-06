from dataclasses import replace
from fractions import Fraction

import pytest

from flowcast.decision.evaluation import (
    compare_epoch,
    evaluate,
    geography,
    paired,
    regret,
    runtimes,
    summarize,
)
from flowcast.decision.policies import allocate
from flowcast.decision.settings import derive
from flowcast.decision.simulation import hindsight


def test_realized_counts_common_support_and_aliases(context):
    reference, epoch, forecasts, outcome = context
    decisions, failures = allocate(reference, epoch, forecasts)
    comparison = compare_epoch(reference, epoch, decisions, failures, outcome, outcome.released_at)
    assert comparison["included"] and comparison["own"]["P04"] == comparison["own"]["P06"]
    score = comparison["own"]["P06"]
    assert sum(score.served) + sum(score.unserved) == 5
    assert sum(score.served) + sum(score.unused) == reference.problem.capacity
    summary = summarize([score], scheduled=2, executed=1, feasible=1, optimal=1)
    assert summary["coverage"]["value"] == Fraction(sum(score.served), 5)
    assert summary["feasibility"]["value"] == Fraction(1, 2)
    distribution = geography([score], ("EWR", "Manhattan") + ("N/A",) * 261)
    assert distribution["zone:263"]["undefined_reason"] == "zero_requests"
    assert "borough:EWR" in distribution
    oracle = hindsight(reference, outcome, outcome.released_at)
    oracle_score = evaluate(reference, oracle, outcome, outcome.released_at)
    assert regret(score, oracle_score) is None
    assert regret(score, oracle_score, independently_verified=True) >= 0
    with pytest.raises(AssertionError):
        regret(
            replace(score, utility=oracle_score.utility + 1),
            oracle_score,
            independently_verified=True,
        )
    assert paired([score], [oracle_score]) <= 0 and paired([], []) is None
    with pytest.raises(ValueError):
        paired([score], [])
    with pytest.raises(ValueError):
        paired([score], [replace(score, support_key=("different",))])
    with pytest.raises(ValueError):
        regret(
            score, replace(oracle_score, support_key=("different",)), independently_verified=True
        )


def test_missing_outcomes_failure_precedence_and_zero_denominators(context):
    reference, epoch, forecasts, outcome = context
    decisions, _ = allocate(reference, epoch, forecasts)
    missing = replace(
        outcome, values=(None,) + outcome.values[1:], coverage=(False,) + outcome.coverage[1:]
    )
    result = compare_epoch(reference, epoch, decisions, {}, missing, missing.released_at)
    assert not result["included"] and result["reason"] == "canonical_outcome_unavailable"
    assert (
        compare_epoch(reference, epoch, decisions, {}, outcome, epoch.target)["reason"]
        == "outcome_not_released"
    )
    assert (
        compare_epoch(
            reference,
            epoch,
            {},
            {"P06": "required_forecast_unavailable"},
            outcome,
            outcome.released_at,
        )["reason"]
        == "required_forecast_unavailable"
    )
    bad = replace(
        decisions["P06"],
        solution=replace(decisions["P06"].solution, allocation=(0, 3) + (0,) * 261),
    )
    assert (
        compare_epoch(
            reference, epoch, {**decisions, "P06": bad}, {}, outcome, outcome.released_at
        )["reason"]
        == "allocation_infeasible"
    )
    with pytest.raises(ValueError):
        evaluate(
            reference, replace(decisions["P06"], reference_id="bad"), outcome, outcome.released_at
        )
    with pytest.raises(ValueError):
        hindsight(reference, missing, missing.released_at)
    with pytest.raises(ValueError):
        hindsight(reference, outcome, epoch.target)
    empty = summarize([], scheduled=0, executed=0, feasible=0, optimal=0)
    assert empty["coverage"]["undefined_reason"] == "empty_support"
    zero = replace(
        evaluate(reference, decisions["P01"], outcome, outcome.released_at),
        served=(0,) * 263,
        unserved=(0,) * 263,
        actual_total=0,
        capacity=0,
    )
    nulls = summarize([zero], scheduled=1, executed=1, feasible=1, optimal=0)
    assert nulls["coverage"]["undefined_reason"] == "zero_requests"
    assert nulls["utilization"]["undefined_reason"] == "zero_capacity"
    with pytest.raises(ValueError):
        summarize([], scheduled=0, executed=1, feasible=1, optimal=0)
    with pytest.raises(ValueError):
        geography([], ("x",))
    assert geography([], ("N/A",) * 263)["zone:1"]["value"] is None
    assert runtimes([])["p95"] is None
    assert runtimes(
        [{"seconds": 1, "status": "completed"}, {"seconds": 3, "status": "failed"}]
    ) == {"attempts": 2, "failed": 1, "median": 2.0, "p95": 3, "maximum": 3, "total": 4}
    with pytest.raises(ValueError):
        runtimes([{"seconds": float("nan"), "status": "failed"}])


def test_lower_quantile_policy_and_nontrivial_hindsight(context):
    reference, epoch, forecasts, outcome = context
    reference = derive([8.0] + [0.0] * 262, epoch.version, reference.provenance)
    forecasts = {
        **forecasts,
        "U01-q10": replace(
            forecasts["U01-q10"], values=(Fraction(), Fraction(3)) + (Fraction(),) * 261
        ),
        "U01-q50": replace(
            forecasts["U01-q50"], values=(Fraction(7), Fraction(4)) + (Fraction(),) * 261
        ),
        "U01-q90": replace(
            forecasts["U01-q90"], values=(Fraction(8), Fraction(6)) + (Fraction(),) * 261
        ),
    }
    decisions, failures = allocate(reference, epoch, forecasts, ("S01", "P07", "P08"))
    assert not failures and decisions["S01"].solution.allocation[:2] == (5, 1)
    assert (
        decisions["P07"].solution.allocation[:2]
        == decisions["P08"].solution.allocation[:2]
        == (6, 0)
    )
    outcome = replace(outcome, values=(0, 6) + (0,) * 261)
    oracle = hindsight(reference, outcome, outcome.released_at)
    actual = evaluate(reference, decisions["P07"], outcome, outcome.released_at)
    perfect = evaluate(reference, oracle, outcome, outcome.released_at)
    assert regret(actual, perfect, independently_verified=True) == Fraction(9, 10)
