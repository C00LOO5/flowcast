"""Prospective bounded synthetic verification population; contains no canonical data."""

import random
from fractions import Fraction

from flowcast.decision.contracts import Problem


def fixtures():
    patterns = [
        ((2, 0), (0.25, 1.5), 1),
        ((2, 0), (0.25, 1.5), 2),
        ((1, 0), (1, 1), 1),
        ((0, 0), (0, 0), 0),
        ((4, 0), (0, 0), 4),
        ((2, 2), (0.5, 6), 0),
        ((2, 2), (0.5, 6), 4),
        ((1, 1, 0), (0, 0, 8), 2),
        ((2, 0, 0), (0, 2, 2), 2),
        ((1, 1, 0, 0), (0, 0, 1, 1), 2),
        ((0, 8), (1e308, 0), 8),
        ((1, 0), (0.5, 0.5 + 2**-50), 1),
        ((8,), (0.5,), 8),
        ((0, 1, 0), (0, 0.5, 0.5), 1),
        ((1, 2, 1), (1.5, 0.25, 8), 2),
        ((0, 0, 0, 8), (1.5, 1.5, 1.5, 0.25), 8),
    ]
    result = []
    for i, (b, d, r) in enumerate(patterns):
        for penalty in (Fraction(), Fraction(1, 10)):
            result.append(
                (
                    f"analytical-{i:02}-{penalty}",
                    Problem(tuple(range(1, len(b) + 1)), b, r, penalty),
                    d,
                )
            )
    generator = random.Random(42)
    for i in range(16):
        n, capacity = generator.randint(2, 4), generator.randint(0, 8)
        b = [0] * n
        for _ in range(capacity):
            b[generator.randrange(n)] += 1
        d = tuple(generator.randint(0, 16) / 2 for _ in range(n))
        penalty = generator.choice((Fraction(), Fraction(1, 10), Fraction(1, 2), Fraction(1)))
        result.append(
            (
                f"seed42-{i:02}",
                Problem(tuple(range(1, n + 1)), tuple(b), generator.randint(0, capacity), penalty),
                d,
            )
        )
    return tuple(result)
