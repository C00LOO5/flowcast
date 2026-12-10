"""Corrected one-sided primary-preservation protocol: exact and synthetic controls.

Every control uses exact rational arithmetic, mocked native responses or
exhaustive enumeration. No native solver is invoked by this module.
"""

from fractions import Fraction
from types import SimpleNamespace

import numpy as np
import pytest

from flowcast.decision.contracts import Problem
from flowcast.decision.optimization import assess, optimize
from flowcast.decision.verification import (
    _ceil_binary64,
    _matrix,
    certify_floor,
    enumerate_optima,
    reference,
    submitted_cost,
)


def _vector(problem, values, allocation):
    demand = [min(Fraction(x), Fraction(v)) for x, v in zip(allocation, values, strict=True)]
    deviation = [abs(x - b) for x, b in zip(allocation, problem.reference, strict=True)]
    return np.array([*(float(v) for v in allocation), *(float(d) for d in demand), *deviation])


def _raw(problem, values, allocation, costs):
    vector = _vector(problem, values, allocation)
    return SimpleNamespace(status=0, message="mock optimum", x=vector, fun=costs @ vector)


def test_ceil_binary64_rounds_up_exactly():
    representable = Fraction(3, 4)
    assert _ceil_binary64(representable) == 0.75
    between = Fraction(2**52 + 1, 2**52)
    lock = _ceil_binary64(between)
    assert Fraction.from_float(lock) >= between
    assert Fraction.from_float(float(np.nextafter(lock, -np.inf))) < between
    tiny = -Fraction(2271411640626017, 2**39) - Fraction(443, 2**52)
    assert Fraction.from_float(_ceil_binary64(tiny)) >= tiny


def test_certificate_certifies_plain_interior_optimum():
    problem = Problem((1, 2), (3, 1), 4, Fraction(1, 10))
    values = (2.5, 0.5)
    canonical = optimize(problem, values)
    certificate = certify_floor(problem, values, canonical.allocation)
    assert certificate["certified"]
    assert certificate["floor"] == submitted_cost(problem, values, canonical.allocation)
    assert certificate["floor"] == Fraction(-3)
    enumerated = enumerate_optima(problem, values)
    assert enumerated["objective"] == canonical.objective


def test_certificate_inconclusive_when_budget_binds_is_not_suboptimality():
    problem = Problem((1, 2), (2, 0), 1, Fraction(1, 10))
    values = (0.25, 1.5)
    canonical = optimize(problem, values)
    certificate = certify_floor(problem, values, canonical.allocation)
    assert not certificate["certified"]
    enumerated = enumerate_optima(problem, values)
    assert enumerated["objective"] == canonical.objective
    assert enumerated["adjustment"] == canonical.adjustment


def test_canonical_witness_satisfies_corrected_row_exactly():
    problem = Problem((1, 2), (2, 0), 1, Fraction(1, 10))
    values = (0.25, 1.5)
    canonical = optimize(problem, values)
    certificate = certify_floor(problem, values, canonical.allocation)
    lock = _ceil_binary64(certificate["floor"])
    assert Fraction.from_float(lock) >= certificate["floor"]
    witness = _vector(problem, values, canonical.allocation)
    costs, _, _, _ = _matrix(problem, tuple(map(Fraction, values)))
    exact_row = sum(
        (
            Fraction.from_float(float(k)) * Fraction.from_float(float(v))
            for k, v in zip(costs, witness, strict=True)
        ),
        Fraction(),
    )
    assert exact_row == certificate["floor"]


def test_lock_ignores_defective_primary_fun():
    problem = Problem((1, 2), (2, 0), 1, Fraction(1, 10))
    values = (0.25, 1.5)
    canonical = optimize(problem, values)
    floor = submitted_cost(problem, values, canonical.allocation)
    captured = {}

    def solver(costs, **kwargs):
        if np.any(costs < 0):
            return SimpleNamespace(
                status=0,
                message="defective low objective",
                x=_vector(problem, values, canonical.allocation),
                # Strictly below the certified floor, as in the historical defect.
                fun=float(floor) - 2**-40,
            )
        captured["constraints"] = kwargs["constraints"]
        return _raw(problem, values, canonical.allocation, costs)

    checks = reference(problem, values, canonical, solver=solver)
    assert len(checks) == 2
    lock_row = captured["constraints"][1]
    assert np.isneginf(lock_row.lb) and lock_row.ub[0] == _ceil_binary64(floor)
    assert checks[1].lock_bound == _ceil_binary64(floor)
    assert checks[1].exact_floor == floor
    assert checks[0].numerical_agreement and checks[1].classification == "verified"


def test_alternative_optimum_with_equal_adjustment_verifies():
    problem = Problem((1, 2, 3), (2, 2, 0), 4, Fraction(1, 10))
    values = (0.5, 0.5, 0.5)
    canonical = optimize(problem, values)
    enumerated = enumerate_optima(problem, values)
    assert canonical.allocation in enumerated["allocations"] and len(enumerated["allocations"]) > 1
    alternative = next(a for a in enumerated["allocations"] if a != canonical.allocation)
    assert assess(problem, values, alternative).adjustment == canonical.adjustment

    def solver(costs, **kwargs):
        allocation = canonical.allocation if np.any(costs < 0) else alternative
        return _raw(problem, values, allocation, costs)

    checks = reference(problem, values, canonical, solver=solver)
    assert checks[1].classification == "verified"
    assert checks[1].minimum_adjustment_equal and not checks[1].allocation_equal


def test_exact_tie_minimum_adjustment_counterexample_is_not_suppressed():
    # With exact rational demands 1/2 and 3/5 the allocations (1, 0) and (0, 1)
    # tie exactly in the canonical scientific objective and differ in
    # adjustment. Binary64-preserved demands cannot produce such a tie, so this
    # control also demonstrates that the counterexample branch is defensive for
    # the accepted input domain. A claimed canonical at the worse-adjustment
    # optimum must be classified as a counterexample, never as verified.
    problem = Problem((1, 2), (1, 0), 1, Fraction(1, 10))
    values = (Fraction(1, 2), Fraction(3, 5))
    assert assess(problem, values, (1, 0)).objective == assess(problem, values, (0, 1)).objective
    claimed = assess(problem, values, (0, 1))
    certificate = certify_floor(problem, values, claimed.allocation)
    assert not certificate["certified"]

    def solver(costs, **kwargs):
        return _raw(problem, values, (1, 0), costs)

    checks = reference(problem, values, claimed, solver=solver)
    assert checks[1].classification == "counterexample"
    assert not checks[1].minimum_adjustment_equal
    assert checks[1].exact_objective_equal


def test_lower_adjustment_numerical_artifact_is_inconclusive():
    problem = Problem((1, 2, 3), (0, 0, 4), 4, Fraction(1, 10))
    values = (0.5, 0.5, 0.5)
    canonical = optimize(problem, values)
    # The reference allocation is exactly primary-suboptimal with a smaller
    # adjustment. However a native run admitted it, the classifier must treat
    # the returned candidate on its exact merits: suboptimal objective, so an
    # artifact rather than a minimum-adjustment improvement.
    artifact = (0, 0, 4)
    assert assess(problem, values, artifact).objective < canonical.objective
    assert assess(problem, values, artifact).adjustment < canonical.adjustment

    def solver(costs, **kwargs):
        allocation = canonical.allocation if np.any(costs < 0) else artifact
        return _raw(problem, values, allocation, costs)

    checks = reference(problem, values, canonical, solver=solver)
    assert checks[1].classification == "numerical_artifact"
    assert not checks[1].exact_objective_equal and not checks[1].minimum_adjustment_equal


def test_zero_adjustment_case_verifies():
    problem = Problem((1, 2), (1, 1), 2, Fraction(1, 10))
    values = (0.01, 0.01)
    canonical = optimize(problem, values)
    assert canonical.adjustment == 0 and canonical.allocation == (1, 1)
    certificate = certify_floor(problem, values, canonical.allocation)
    assert certificate["certified"]

    def solver(costs, **kwargs):
        return _raw(problem, values, canonical.allocation, costs)

    checks = reference(problem, values, canonical, solver=solver)
    assert checks[1].classification == "verified"
    assert checks[1].certificate == "certified"


def test_native_timeout_infeasible_and_failure_classifications():
    problem = Problem((1, 2), (2, 0), 1, Fraction(1, 10))
    values = (0.25, 1.5)
    canonical = optimize(problem, values)
    vector = _vector(problem, values, canonical.allocation)
    costs, _, _, _ = _matrix(problem, tuple(map(Fraction, values)))

    limited = reference(
        problem,
        values,
        canonical,
        solver=lambda *a, **k: SimpleNamespace(
            status=1, message="limit", x=vector, fun=costs @ vector
        ),
    )
    assert len(limited) == 1 and limited[0].classification == "unresolved"

    infeasible = reference(
        problem,
        values,
        canonical,
        solver=lambda *a, **k: SimpleNamespace(status=2, x=None, message="infeasible"),
    )
    assert not infeasible[0].feasible and infeasible[0].classification == "unresolved"

    def primary_ok_secondary_infeasible(costs, **kwargs):
        if np.any(costs < 0):
            return _raw(problem, values, canonical.allocation, costs)
        return SimpleNamespace(status=2, x=None, message="infeasible")

    blocked = reference(problem, values, canonical, solver=primary_ok_secondary_infeasible)
    assert len(blocked) == 2 and blocked[1].classification == "unresolved"
    assert blocked[1].certificate == "inconclusive"

    def fail(*args, **kwargs):
        raise RuntimeError("solver exception")

    assert reference(problem, values, canonical, solver=fail)[0].status == -1


def test_certificate_is_independent_of_the_specialized_optimizer(monkeypatch):
    problem = Problem((1, 2), (3, 1), 4, Fraction(1, 10))
    values = (2.5, 0.5)
    allocation = optimize(problem, values).allocation
    monkeypatch.setattr(
        "flowcast.decision.optimization.optimize", lambda *a, **k: pytest.fail("no optimizer call")
    )
    certificate = certify_floor(problem, values, allocation)
    assert certificate["certified"]
    assert submitted_cost(problem, values, allocation) == certificate["floor"]


def test_submitted_cost_is_distinct_from_canonical_objective():
    problem = Problem((1, 2), (2, 0), 1, Fraction(1, 10))
    values = (0.25, 1.5)
    canonical = optimize(problem, values)
    floor = submitted_cost(problem, values, canonical.allocation)
    # The submitted model prices deviation with binary64(1/10)/2 per unit, so its
    # cost differs from the exact canonical objective by a bounded tiny amount.
    assert floor != -canonical.objective
    assert abs(float(floor + canonical.objective)) < 6e-15
