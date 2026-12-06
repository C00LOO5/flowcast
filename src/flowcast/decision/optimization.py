"""Proof-consistent lazy exact streams and independent final-vector recomputation."""

import heapq
from fractions import Fraction

from flowcast.decision.contracts import Solution, integer, rational


def inputs(problem, values):
    if len(values) != len(problem.zones):
        raise ValueError("Forecast/reference alignment required")
    return tuple(rational(v) for v in values)


def assess(problem, values, allocation, *, status="exact_optimal"):
    values = inputs(problem, values)
    if not isinstance(allocation, tuple) or len(allocation) != len(problem.zones):
        raise ValueError("Immutable aligned allocation required")
    for v in allocation:
        integer(v)
    deviation = sum(abs(x - b) for x, b in zip(allocation, problem.reference, strict=True))
    if sum(allocation) != problem.capacity or deviation % 2 or deviation // 2 > problem.budget:
        raise ValueError("Allocation violates capacity or adjustment constraints")
    adjustment = deviation // 2
    served = sum((min(x, d) for x, d in zip(allocation, values, strict=True)), Fraction())
    return Solution(allocation, adjustment, served, served - problem.penalty * adjustment, status)


def optimize(problem, values):
    values = inputs(problem, values)
    allocation = list(problem.reference)

    def marginal(i, k):
        return min(Fraction(k + 1), values[i]) - min(Fraction(k), values[i])

    recipients = [
        (-marginal(i, b), zone, 1, i)
        for i, (zone, b) in enumerate(zip(problem.zones, problem.reference, strict=True))
        if b < problem.capacity
    ]
    donors = [
        (marginal(i, b - 1), zone, 1, i)
        for i, (zone, b) in enumerate(zip(problem.zones, problem.reference, strict=True))
        if b
    ]
    heapq.heapify(recipients)
    heapq.heapify(donors)
    for _ in range(problem.budget):
        if not recipients or not donors or -recipients[0][0] - donors[0][0] - problem.penalty <= 0:
            break
        _, rz, rj, ri = heapq.heappop(recipients)
        _, dz, dj, di = heapq.heappop(donors)
        if (
            ri == di
            or allocation[ri] < problem.reference[ri]
            or allocation[di] > problem.reference[di]
        ):
            raise AssertionError("Positive-prefix disjointness violated")
        allocation[ri] += 1
        allocation[di] -= 1
        if rj < problem.capacity - problem.reference[ri]:
            heapq.heappush(recipients, (-marginal(ri, problem.reference[ri] + rj), rz, rj + 1, ri))
        if dj < problem.reference[di]:
            heapq.heappush(donors, (marginal(di, problem.reference[di] - dj - 1), dz, dj + 1, di))
    return assess(problem, values, tuple(allocation))
