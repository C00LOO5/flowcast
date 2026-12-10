"""Independent bounded enumeration and float64 MILP/LP reference checks."""

import itertools
import math
from dataclasses import dataclass
from fractions import Fraction
from importlib.metadata import version
from time import perf_counter

from flowcast.decision.optimization import assess, inputs


def enumerate_optima(problem, values):
    """Direct integer compositions: intentionally no marginal streams."""
    if len(problem.zones) > 4 or problem.capacity > 8:
        raise ValueError("Enumeration limited to four zones and eight units")
    values = inputs(problem, values)
    best, moves, optima, examined = None, None, [], 0
    for prefix in itertools.product(range(problem.capacity + 1), repeat=len(values) - 1):
        last = problem.capacity - sum(prefix)
        if last < 0:
            continue
        allocation = (*prefix, last)
        adjustment = (
            sum(abs(v - b) for v, b in zip(allocation, problem.reference, strict=True)) // 2
        )
        if adjustment > problem.budget:
            continue
        examined += 1
        score = sum(
            (min(Fraction(v), d) for v, d in zip(allocation, values, strict=True)), Fraction()
        )
        score -= problem.penalty * adjustment
        if best is None or score > best or (score == best and adjustment < moves):
            best, moves, optima = score, adjustment, [allocation]
        elif score == best and adjustment == moves:
            optima.append(allocation)
    return {
        "objective": best,
        "adjustment": moves,
        "allocations": tuple(optima),
        "examined": examined,
    }


@dataclass(frozen=True)
class ReferenceResult:
    stage: str
    status: int
    message: str
    feasible: bool
    solver_optimal: bool
    numerical_agreement: bool
    exact_objective_equal: bool
    minimum_adjustment_equal: bool
    allocation_equal: bool
    allocation: tuple | None
    objective: Fraction | None
    upper_bound: float | None
    wall_seconds: float
    certificate: str = "not_applicable"
    classification: str = "unresolved"
    lock_bound: float | None = None
    exact_floor: Fraction | None = None


def _ceil_binary64(value):
    """Smallest binary64 value not below the exact rational value."""
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Constraint boundary exceeds binary64 range")
    if Fraction.from_float(result) < value:
        result = math.nextafter(result, math.inf)
    return result


def _submitted_terms(problem, values):
    """Exact rational image of the submitted binary64 demand bounds and price.

    The reference matrix serves demand bounds as float(min(v, capacity)) and
    prices deviation with float(problem.penalty) / 2. Their exact rational
    images are distinct from the canonical scientific objective and are kept
    separately so exact statements never conflate the two models.
    """
    demand = tuple(
        Fraction.from_float(float(min(v, problem.capacity))) for v in inputs(problem, values)
    )
    price = Fraction.from_float(float(problem.penalty) / 2)
    return demand, price


def submitted_cost(problem, values, allocation):
    """Exact rational cost of an allocation under the submitted binary64 coefficients."""
    demand, price = _submitted_terms(problem, values)
    return -sum(
        (min(Fraction(x), d) for x, d in zip(allocation, demand, strict=True)), Fraction()
    ) + price * sum(abs(x - b) for x, b in zip(allocation, problem.reference, strict=True))


def certify_floor(problem, values, allocation):
    """Solver-free exact supporting-price certificate for the submitted model.

    Per-zone utilities u_i(k) = min(k, d_i) - q*|k - b_i| over the submitted
    binary64 coefficients are discretely concave. When the maximum next-unit
    gain at the allocation does not exceed the minimum last-unit loss, any price
    between them supports the allocation: sum(u_i(y_i) - u_i(x_i)) <=
    p*sum(y_i - x_i) = 0 for every nonnegative integer allocation y with the
    same capacity, so the allocation's submitted cost is the exact integer cost
    floor of the submitted model. Budget or incumbent restrictions cannot lower
    that floor. This is a sufficient condition over all same-capacity
    allocations: when the unconstrained-cost optimum is excluded by the
    adjustment budget the condition typically fails and the certificate is
    inconclusive. Inconclusive means the exact floor was not established, never
    that the allocation is suboptimal. No solver, enumeration or call into the
    specialized optimizer is involved.
    """
    allocation = tuple(allocation)
    if sum(allocation) != problem.capacity:
        raise ValueError("Capacity-conserving allocation required")
    demand, price = _submitted_terms(problem, values)
    capacity = problem.capacity

    def utility(i, k):
        return min(Fraction(k), demand[i]) - price * abs(k - problem.reference[i])

    gains = [utility(i, x + 1) - utility(i, x) for i, x in enumerate(allocation) if x < capacity]
    losses = [utility(i, x) - utility(i, x - 1) for i, x in enumerate(allocation) if x > 0]
    certified = capacity == 0 or not gains or max(gains) <= min(losses)
    return dict(
        certified=certified,
        floor=submitted_cost(problem, values, allocation),
        price_interval=(
            max(gains) if gains else None,
            min(losses) if losses else None,
        ),
    )


def _matrix(problem, values):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint
    from scipy.sparse import coo_array

    n = len(values)
    row, col, data, lower, upper = [], [], [], [], []

    def add(entries, lo, hi):
        index = len(lower)
        for column, value in entries:
            row.append(index)
            col.append(column)
            data.append(value)
        lower.append(lo)
        upper.append(hi)

    for i, b in enumerate(problem.reference):
        add([(n + i, 1), (i, -1)], -np.inf, 0)
        add([(i, 1), (2 * n + i, -1)], -np.inf, b)
        add([(i, -1), (2 * n + i, -1)], -np.inf, -b)
    add([(i, 1) for i in range(n)], problem.capacity, problem.capacity)
    add([(2 * n + i, 1) for i in range(n)], -np.inf, 2 * problem.budget)
    matrix = coo_array((data, (row, col)), shape=(len(lower), 3 * n)).tocsc()
    costs = np.r_[np.zeros(n), -np.ones(n), np.full(n, float(problem.penalty) / 2)]
    bounds = Bounds(
        np.zeros(3 * n),
        np.r_[
            np.full(n, problem.capacity),
            [float(min(v, problem.capacity)) for v in values],
            np.full(n, 2 * problem.budget),
        ],
    )
    return costs, bounds, LinearConstraint(matrix, lower, upper), np.r_[np.ones(n), np.zeros(2 * n)]


def validate_result(
    problem,
    values,
    canonical,
    result,
    costs,
    bounds,
    constraint,
    *,
    stage,
    elapsed,
    certificate=None,
    lock_bound=None,
    exact_floor=None,
):
    """Numerical residuals and exact reconstructed vectors, independent of status."""
    import numpy as np

    status = int(result.status)
    vector = getattr(result, "x", None)
    feasible, allocation, objective = False, None, None
    checked = None
    if vector is not None:
        vector = np.asarray(vector, dtype=float)
        n = len(values)
        if vector.shape == (3 * n,) and np.isfinite(vector).all():
            residual = constraint.A @ vector
            numeric = (
                np.all(vector >= bounds.lb - 1e-7)
                and np.all(vector <= bounds.ub + 1e-7)
                and np.all(residual >= constraint.lb - 1e-7)
                and np.all(residual <= constraint.ub + 1e-7)
                and np.all(np.abs(vector[:n] - np.rint(vector[:n])) <= 1e-7)
            )
            fun = getattr(result, "fun", None)
            numeric = (
                numeric
                and fun is not None
                and np.isfinite(fun)
                and abs(float(costs @ vector) - fun) <= 1e-7
            )
            if numeric:
                candidate = tuple(int(v) for v in np.rint(vector[:n]))
                try:
                    checked = assess(problem, values, candidate, status="reference")
                    allocation, objective, feasible = candidate, checked.objective, True
                    reconstructed = (
                        -float(checked.objective) if stage == "primary" else checked.adjustment
                    )
                    if abs(float(fun) - reconstructed) > 1e-6 + 1e-9 * abs(reconstructed):
                        feasible = False
                except ValueError:
                    pass
    tolerance = 1e-6 + 1e-9 * abs(float(canonical.objective))
    agreement = feasible and abs(float(objective - canonical.objective)) <= tolerance
    classification = "unresolved"
    if feasible and status == 0:
        if objective > canonical.objective:
            classification = "counterexample"
        elif stage == "primary":
            classification = (
                "verified"
                if objective == canonical.objective
                else "numerical_agreement_only"
                if agreement
                else "unresolved"
            )
        elif objective == canonical.objective:
            if checked.adjustment == canonical.adjustment:
                classification = "verified"
            elif checked.adjustment < canonical.adjustment:
                classification = "counterexample"
            else:
                classification = "adjustment_mismatch"
        else:
            classification = "numerical_artifact"
    return ReferenceResult(
        stage,
        status,
        str(result.message),
        bool(feasible),
        status == 0 and bool(feasible),
        bool(agreement),
        feasible and objective == canonical.objective,
        feasible and checked.adjustment == canonical.adjustment,
        allocation == canonical.allocation,
        allocation,
        objective,
        None,
        elapsed,
        "not_applicable"
        if certificate is None
        else ("certified" if certificate["certified"] else "inconclusive"),
        classification,
        lock_bound if stage == "secondary" else None,
        exact_floor if stage == "secondary" else None,
    )


def reference(problem, values, canonical, *, secondary=True, solver=None):
    if version("scipy") != "1.18.1":
        raise ValueError("Reference capability requires locked SciPy1.18.1")
    import numpy as np
    from scipy.optimize import LinearConstraint, milp

    values = inputs(problem, values)
    c, bounds, constraint, integrality = _matrix(problem, values)
    solve = solver or milp
    results = []
    primary = None
    for stage in ("primary", "secondary") if secondary else ("primary",):
        if stage == "secondary" and (not results[0].solver_optimal or primary is None):
            break
        costs, constraints = c, constraint
        certificate = None
        lock = None
        if stage == "secondary":
            costs = np.r_[np.zeros(2 * len(values)), np.ones(len(values)) / 2]
            # A minimum-adjustment optimum cannot exceed the verified primary
            # incumbent's adjustment. This tightens no individual-zone choice.
            upper_adjustment = assess(problem, values, results[0].allocation).adjustment
            # One-sided primary preservation at the canonical allocation's exact
            # submitted cost, rounded up to the smallest binary64 value not below
            # it. The canonical allocation attains that cost exactly, so the row is
            # always satisfiable and no unattainable equality boundary exists; the
            # searched set contains the primary-optimal face, so solver optimality
            # over the tolerance-relaxed superset keeps the adversarial
            # no-better-adjustment conclusion sound.
            certificate = certify_floor(problem, values, canonical.allocation)
            lock = _ceil_binary64(certificate["floor"])
            constraints = (
                constraint,
                LinearConstraint(c.reshape(1, -1), -np.inf, lock),
                LinearConstraint(costs.reshape(1, -1), -np.inf, upper_adjustment),
            )
        started = perf_counter()
        try:
            raw = solve(
                costs,
                integrality=integrality,
                bounds=bounds,
                constraints=constraints,
                options={
                    "presolve": True,
                    "time_limit": 2.0 if stage == "primary" else 15.0,
                    "mip_rel_gap": 0.0,
                },
            )
            checked = validate_result(
                problem,
                values,
                canonical,
                raw,
                costs,
                bounds,
                constraint,
                stage=stage,
                elapsed=perf_counter() - started,
                certificate=certificate,
                lock_bound=lock,
                exact_floor=None if certificate is None else certificate["floor"],
            )
            if stage == "primary":
                primary = raw
            results.append(checked)
        except Exception as exc:
            results.append(
                ReferenceResult(
                    stage,
                    -1,
                    type(exc).__name__,
                    False,
                    False,
                    False,
                    False,
                    False,
                    False,
                    None,
                    None,
                    None,
                    perf_counter() - started,
                )
            )
            break
    return tuple(results)


def lp_bound(problem, values, canonical):
    import numpy as np
    from scipy.optimize import linprog

    c, bounds, constraint, _ = _matrix(problem, values)
    equality = constraint.lb == constraint.ub
    started = perf_counter()
    result = linprog(
        c,
        A_ub=constraint.A[~equality],
        b_ub=constraint.ub[~equality],
        A_eq=constraint.A[equality],
        b_eq=constraint.ub[equality],
        bounds=list(zip(bounds.lb, bounds.ub, strict=True)),
        method="highs",
        options={"time_limit": 2.0},
    )
    vector = getattr(result, "x", None)
    feasible = False
    if result.status == 0 and vector is not None and np.isfinite(vector).all():
        residual = constraint.A @ vector
        feasible = (
            np.all(vector >= bounds.lb - 1e-7)
            and np.all(vector <= bounds.ub + 1e-7)
            and np.all(residual >= constraint.lb - 1e-7)
            and np.all(residual <= constraint.ub + 1e-7)
            and np.isfinite(result.fun)
            and abs(float(c @ vector) - result.fun) <= 1e-7
        )
    upper = -float(result.fun) if feasible else None
    return {
        "status": int(result.status),
        "upper_bound": upper,
        "bound_agreement": upper is not None
        and upper + 1e-6 + 1e-9 * abs(upper) >= float(canonical.objective),
        "wall_seconds": perf_counter() - started,
    }
