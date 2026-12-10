"""Exact approved synthetic scenarios and training-only Hamilton references."""

from fractions import Fraction

from flowcast.decision.contracts import ZONES, Problem, Reference, rational, zones_valid

SCENARIOS = {
    "D00": ("0.75", "0.25", "0.10"),
    "D01": ("0.50", "0.25", "0.10"),
    "D02": ("1.00", "0.25", "0.10"),
    "D03": ("1.25", "0.25", "0.10"),
    "D04": ("0.75", "0", "0.10"),
    "D05": ("0.75", "0.50", "0.10"),
    "D06": ("0.75", "0.25", "0"),
    "D07": ("0.75", "0.25", "0.50"),
}


def hamilton(values, capacity):
    total = sum(values, Fraction())
    if not total:
        if capacity:
            raise ValueError("Positive capacity has no zero-volume reference")
        return (0,) * len(values)
    shares = tuple(capacity * v / total for v in values)
    result = [v.numerator // v.denominator for v in shares]
    order = sorted(range(len(values)), key=lambda i: (-(shares[i] - result[i]), i))
    for i in order[: capacity - sum(result)]:
        result[i] += 1
    return tuple(result)


def derive(means, version, provenance, scenario="D00", *, zones=ZONES):
    zones_valid(zones)
    if scenario not in SCENARIOS or zones != ZONES or len(means) != 263:
        raise ValueError("Approved scenario and all263 saved zone means required")
    values = tuple(rational(v) for v in means)
    rho, beta, penalty = map(Fraction, SCENARIOS[scenario])
    scaled = rho * sum(values, Fraction()) + Fraction(1, 2)
    capacity = scaled.numerator // scaled.denominator
    reference = hamilton(values, capacity)
    return Reference(
        version, scenario, Problem(zones, reference, int(beta * capacity), penalty), provenance
    )
