from dataclasses import FrozenInstanceError, replace
from datetime import UTC, datetime, timedelta
from fractions import Fraction

import pytest

from flowcast.decision.contracts import Epoch, Problem, Provenance, integer, rational
from flowcast.decision.fixtures import fixtures
from flowcast.decision.optimization import assess, optimize
from flowcast.decision.policies import allocate, proportional
from flowcast.decision.settings import SCENARIOS, derive, hamilton
from flowcast.decision.verification import enumerate_optima


@pytest.mark.parametrize("name,problem,values", fixtures())
def test_independent_compositions(name, problem, values):
    result = optimize(problem, values)
    oracle = enumerate_optima(problem, values)
    assert result.objective == oracle["objective"], name
    assert result.adjustment == oracle["adjustment"]
    assert result.allocation in oracle["allocations"]
    assert result == optimize(problem, values)
    assert oracle["examined"] <= 165


def test_exact_ties_small_differences_and_constraints():
    problem = Problem((1, 2, 3, 4), (1, 1, 0, 0), 1, Fraction())
    assert optimize(problem, (0, 0, 1, 1)).allocation == (0, 1, 1, 0)
    assert optimize(Problem((1, 2), (1, 0), 1, Fraction()), (0.5, 0.5)).allocation == (1, 0)
    tiny = optimize(Problem((1, 2), (1, 0), 1, Fraction()), (0.5, 0.5 + 2**-50))
    assert tiny.allocation == (0, 1) and tiny.objective > Fraction(1, 2)
    with pytest.raises(ValueError):
        assess(problem, (0, 0, 1, 1), (0, 0, 1, 1))
    with pytest.raises(ValueError):
        assess(problem, (0, 0, 1, 1), (True, 1, 0, 0))
    with pytest.raises(ValueError):
        assess(problem, (1,), (1,))
    with pytest.raises(ValueError):
        assess(problem, (1, 1, 1, 1), [1, 1, 0, 0])
    with pytest.raises(ValueError):
        enumerate_optima(Problem((1,), (9,), 0, Fraction()), (1,))
    with pytest.raises(ValueError):
        enumerate_optima(Problem(tuple(range(1, 6)), (0,) * 5, 0, Fraction()), (0,) * 5)


@pytest.mark.parametrize("value", [True, -1, 2**63, 1.0, None])
def test_integer_rejection(value):
    with pytest.raises(ValueError):
        integer(value)


@pytest.mark.parametrize("value", [True, float("nan"), float("inf"), -1.0, "0.5", None])
def test_exact_input_rejection(value):
    with pytest.raises(ValueError):
        rational(value)


def test_hamilton_and_scenarios(context):
    reference, epoch, _, _ = context
    assert hamilton((Fraction(1),) * 3, 2) == (1, 1, 0)
    assert hamilton((Fraction(),) * 3, 0) == (0, 0, 0)
    with pytest.raises(ValueError):
        hamilton((Fraction(),), 1)
    for scenario in SCENARIOS:
        ref = derive([4.0] + [0.0] * 262, epoch.version, reference.provenance, scenario)
        assert ref.problem.capacity == int(Fraction(SCENARIOS[scenario][0]) * 4 + Fraction(1, 2))
        assert sum(ref.problem.reference) == ref.problem.capacity
    zero = derive([0.0] * 263, epoch.version, reference.provenance)
    assert zero.problem.capacity == zero.problem.budget == 0
    half = derive([2.0] + [0.0] * 262, epoch.version, reference.provenance)
    assert half.problem.capacity == 2  # 1.5 rounds up, not to an arbitrary rounding mode.
    for means, scenario, zones in [
        ([None] * 263, "D00", tuple(range(1, 264))),
        ([1.0] * 263, "unknown", tuple(range(1, 264))),
        ([1.0] * 262, "D00", tuple(range(1, 264))),
        ([1.0] * 263, "D00", (1,)),
    ]:
        with pytest.raises(ValueError):
            derive(means, epoch.version, reference.provenance, scenario, zones=zones)
    with pytest.raises(FrozenInstanceError):
        reference.version = "other"


def test_proportional_manual_and_alias_call_count(context, monkeypatch):
    problem = Problem((1, 2, 3), (3, 0, 0), 1, Fraction(1, 10))
    assert proportional(problem, (Fraction(), Fraction(1), Fraction(2))).allocation == (2, 0, 1)
    assert proportional(problem, (Fraction(),) * 3).allocation == problem.reference
    assert proportional(
        Problem((1, 2), (1, 1), 2, Fraction()), (Fraction(1), Fraction(1))
    ).allocation == (1, 1)
    reference, epoch, forecasts, outcome = context
    import flowcast.decision.policies as policies

    original = policies.optimize
    calls = []

    def counted(*args):
        calls.append(True)
        return original(*args)

    monkeypatch.setattr(policies, "optimize", counted)
    decisions, failures = allocate(reference, epoch, forecasts)
    assert not failures and len(decisions) == 7 and len(calls) == 4
    assert "P04" not in decisions and "P06" in decisions
    changed = replace(outcome, values=(100, 0) + (0,) * 261)
    assert changed != outcome
    again, _ = allocate(reference, epoch, forecasts)
    assert {k: v.id for k, v in decisions.items()} == {k: v.id for k, v in again.items()}
    bad = {**forecasts, "ML03": replace(forecasts["ML03"], values=(None,) * 263)}
    _, failures = allocate(reference, epoch, bad)
    assert failures["P06"] == "required_forecast_unavailable"
    _, failures = allocate(reference, epoch, {})
    assert len(failures) == 6
    with pytest.raises(ValueError):
        allocate(reference, epoch, forecasts, ("P01", "P01"))
    with pytest.raises(ValueError):
        allocate(reference, epoch, forecasts, ("H01",))
    with pytest.raises(ValueError):
        allocate(
            reference,
            replace(epoch, version="full-2025", origin=datetime(2026, 1, 1, 4, tzinfo=UTC)),
            forecasts,
        )
    _, failures = allocate(
        reference,
        epoch,
        {
            **forecasts,
            "B05": replace(
                forecasts["B05"], epoch=replace(epoch, origin=epoch.origin + timedelta(hours=1))
            ),
        },
    )
    assert "mismatch" in failures["P05"]


def test_contract_boundaries(context):
    reference, epoch, forecasts, _ = context
    for stamp, version, horizon in [
        (datetime(2025, 1, 1), epoch.version, 1),
        (epoch.origin + timedelta(minutes=1), epoch.version, 1),
        (epoch.origin, epoch.version, 3),
        (epoch.origin, "wrong", 1),
        (datetime(2025, 1, 1, tzinfo=UTC), epoch.version, 1),
    ]:
        with pytest.raises(ValueError):
            Epoch(stamp, version, horizon)
    assert Epoch(datetime(2026, 1, 1, 4, tzinfo=UTC), "full-2025").target.year == 2026
    for zones, b, r, penalty in [
        ((2, 1), (1, 1), 0, Fraction()),
        ((), (), 0, Fraction()),
        ((1,), (1, 1), 0, Fraction()),
        ((True,), (1,), 0, Fraction()),
        ((1,), (1,), 2, Fraction()),
        ((1,), (1,), 0, -Fraction(1)),
    ]:
        with pytest.raises(ValueError):
            Problem(zones, b, r, penalty)
    with pytest.raises(ValueError):
        Provenance("bad", "x" * 64)
    with pytest.raises(ValueError):
        Provenance("bad", "a" * 64, ["model"])
    for kwargs in [
        {"source": "bad"},
        {"values": (Fraction(),)},
        {"values": (-Fraction(1),) * 263},
        {"quantile_metadata": []},
        {"source": "U01-q10", "quantile_metadata": ()},
    ]:
        with pytest.raises(ValueError):
            replace(forecasts["ML03"], **kwargs)
    with pytest.raises(ValueError):
        replace(reference, problem=Problem((1,), (1,), 0, Fraction()))


def test_cached_decisions_are_not_new_calls(context):
    reference, epoch, forecasts, _ = context
    stored, _ = allocate(reference, epoch, forecasts, ("P06",))

    def forbidden(*args):
        raise AssertionError("Cached reads must not execute optimization")

    cached, errors = allocate(
        reference, epoch, forecasts, ("P04", "P06"), cache=stored, optimizer=forbidden
    )
    assert not errors and cached == stored
    bad = {"P06": replace(stored["P06"], input_id="f" * 64)}
    _, errors = allocate(reference, epoch, forecasts, ("P06",), cache=bad, optimizer=forbidden)
    assert errors["P06"] == "Cached decision identity mismatch"
