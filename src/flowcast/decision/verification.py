"""Independent bounded enumeration and float64 MILP/LP reference checks."""

import itertools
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
    problem, values, canonical, result, costs, bounds, constraint, *, stage, elapsed
):
    """Numerical residuals and exact reconstructed vectors, independent of status."""
    import numpy as np

    status = int(result.status)
    vector = getattr(result, "x", None)
    feasible, allocation, objective = False, None, None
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
        if stage == "secondary":
            costs = np.r_[np.zeros(2 * len(values)), np.ones(len(values)) / 2]
            # A minimum-adjustment optimum cannot exceed the verified primary
            # incumbent's adjustment. This tightens no individual-zone choice.
            upper_adjustment = assess(problem, values, results[0].allocation).adjustment
            constraints = (
                constraint,
                LinearConstraint(c.reshape(1, -1), primary.fun, primary.fun),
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
                    "time_limit": 2.0 if stage == "primary" else 5.0,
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
