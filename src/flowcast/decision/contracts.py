"""Immutable decision inputs deliberately exclude realized outcomes and their masks."""

import hashlib
import json
import math
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from fractions import Fraction

ZONES = tuple(range(1, 264))
ORIGINAL = "original-2025-jan-aug"
FULL = "full-2025"
GATES = {ORIGINAL: datetime(2025, 11, 1, 4, tzinfo=UTC), FULL: datetime(2026, 1, 1, 5, tzinfo=UTC)}


def integer(value, *, minimum=0):
    if type(value) is not int or not minimum <= value <= 2**63 - 1:
        raise ValueError("Non-Boolean signed-int64 integer required")
    return value


def rational(value):
    """Preserve a supplied binary64 value exactly; do not decimal-round forecasts."""
    if isinstance(value, Fraction):
        result = value
    elif type(value) is int:
        result = Fraction(value)
    elif type(value) is float and math.isfinite(value):
        result = Fraction.from_float(value)
    else:
        raise ValueError("Finite nonnegative numerical input required")
    if result < 0:
        raise ValueError("Finite nonnegative numerical input required")
    return result


def zones_valid(zones):
    if not isinstance(zones, tuple) or not zones:
        raise ValueError("Nonempty immutable zone tuple required")
    for zone in zones:
        integer(zone, minimum=1)
    if tuple(sorted(set(zones))) != zones:
        raise ValueError("Unique ascending zone identities required")


def encoded(value):
    if isinstance(value, Fraction):
        return [str(value.numerator), str(value.denominator)]
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, tuple | list):
        return [encoded(v) for v in value]
    if isinstance(value, dict):
        return {k: encoded(v) for k, v in value.items()}
    return value


def identity(domain, value):
    payload = json.dumps(
        [domain, encoded(value)], sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(payload.encode()).hexdigest()


@dataclass(frozen=True)
class Provenance:
    publication: str
    sha256: str
    model_ids: tuple[str, ...] = ()

    def __post_init__(self):
        if (
            not self.publication
            or len(self.sha256) != 64
            or any(c not in "0123456789abcdef" for c in self.sha256)
        ):
            raise ValueError("Publication identity and SHA-256 required")
        if not isinstance(self.model_ids, tuple) or any(
            not isinstance(v, str) or not v for v in self.model_ids
        ):
            raise ValueError("Immutable model identities required")


@dataclass(frozen=True)
class Epoch:
    origin: datetime
    version: str
    horizon: int = 1

    def __post_init__(self):
        if (
            not isinstance(self.origin, datetime)
            or self.origin.tzinfo is None
            or self.origin.utcoffset() != timedelta(0)
            or any((self.origin.minute, self.origin.second, self.origin.microsecond))
            or type(self.horizon) is not int
            or self.horizon != 1
        ):
            raise ValueError("Exact UTC origin and horizon one required")
        if self.version not in GATES or self.issuance < GATES[self.version]:
            raise ValueError("Model unavailable at logical issuance")

    @property
    def issuance(self):
        return self.origin + timedelta(hours=1)

    @property
    def target(self):
        return self.issuance


@dataclass(frozen=True)
class Problem:
    """Validated finite mathematical problem, also supporting bounded synthetic universes."""

    zones: tuple[int, ...]
    reference: tuple[int, ...]
    budget: int
    penalty: Fraction

    def __post_init__(self):
        zones_valid(self.zones)
        if not isinstance(self.reference, tuple) or len(self.reference) != len(self.zones):
            raise ValueError("Reference/zone alignment required")
        for value in self.reference:
            integer(value)
        integer(self.capacity)
        integer(self.budget)
        if (
            self.budget > self.capacity
            or not isinstance(self.penalty, Fraction)
            or self.penalty < 0
        ):
            raise ValueError("Invalid adjustment budget or exact penalty")

    @property
    def capacity(self):
        return sum(self.reference)


@dataclass(frozen=True)
class Reference:
    version: str
    scenario: str
    problem: Problem
    provenance: Provenance

    def __post_init__(self):
        if (
            self.version not in GATES
            or self.problem.zones != ZONES
            or self.scenario not in {f"D{i:02}" for i in range(8)}
            or not isinstance(self.provenance, Provenance)
        ):
            raise ValueError("Production reference requires accepted version and all263 zones")

    @property
    def id(self):
        return identity(
            "decision-reference-v1",
            [
                self.version,
                self.scenario,
                self.problem.reference,
                self.problem.budget,
                self.problem.penalty,
                self.provenance.sha256,
            ],
        )


@dataclass(frozen=True)
class Forecast:
    epoch: Epoch
    source: str
    values: tuple[Fraction | None, ...]
    provenance: Provenance
    quantile_metadata: tuple = ()
    metadata: tuple = ()

    def __post_init__(self):
        if self.source not in {"B05", "ML03", "U01-q10", "U01-q50", "U01-q90"}:
            raise ValueError("Unsupported forecast source")
        if not isinstance(self.values, tuple) or len(self.values) != 263:
            raise ValueError("Complete immutable forecast zone universe required")
        if any(v is not None and (not isinstance(v, Fraction) or v < 0) for v in self.values):
            raise ValueError("Exact nonnegative forecast values required")
        if not isinstance(self.quantile_metadata, tuple) or not isinstance(self.metadata, tuple):
            raise ValueError("Immutable quantile metadata required")
        if self.source.startswith("U01") and len(self.quantile_metadata) != 263:
            raise ValueError("Complete quantile triple metadata required")

    def complete(self):
        if any(v is None for v in self.values):
            raise ValueError("required_forecast_unavailable")
        return self.values

    @property
    def id(self):
        return identity(
            "decision-input-v1",
            [
                self.epoch.origin,
                self.epoch.version,
                self.source,
                self.values,
                self.provenance.sha256,
                self.provenance.model_ids,
                self.quantile_metadata,
                self.metadata,
            ],
        )


@dataclass(frozen=True)
class Solution:
    allocation: tuple[int, ...]
    adjustment: int
    served: Fraction
    objective: Fraction
    status: str

    def __post_init__(self):
        if not isinstance(self.allocation, tuple) or not self.allocation:
            raise ValueError("Immutable nonempty allocation required")
        for value in self.allocation:
            integer(value)
        integer(self.adjustment)
        if (
            self.adjustment > sum(self.allocation)
            or not isinstance(self.served, Fraction)
            or not 0 <= self.served <= sum(self.allocation)
            or not isinstance(self.objective, Fraction)
            or self.status not in {"exact_optimal", "baseline", "reference"}
        ):
            raise ValueError("Invalid exact allocation result/status")


@dataclass(frozen=True)
class Decision:
    epoch: Epoch
    reference_id: str
    input_id: str
    policy: str
    solution: Solution
    wall_seconds: float

    def __post_init__(self):
        if (
            not isinstance(self.epoch, Epoch)
            or not isinstance(self.solution, Solution)
            or self.policy not in {"P01", "P02", "P03", "P05", "P06", "P07", "P08", "S01", "H01"}
            or type(self.wall_seconds) not in (int, float)
            or not math.isfinite(self.wall_seconds)
            or self.wall_seconds < 0
        ):
            raise ValueError("Invalid physical decision identity or runtime")
        for digest in (self.reference_id, self.input_id):
            if (
                not isinstance(digest, str)
                or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest)
            ):
                raise ValueError("Decision requires exact input/reference identities")

    @property
    def id(self):
        return identity(
            "decision-v1",
            [
                self.epoch.origin,
                self.epoch.version,
                self.reference_id,
                self.input_id,
                self.policy,
                self.solution.allocation,
                "marginal-stream-v1",
            ],
        )


@dataclass(frozen=True)
class Outcome:
    epoch: Epoch
    values: tuple[int | None, ...]
    coverage: tuple[bool, ...]
    ambiguous: tuple[bool, ...]
    provenance: Provenance

    def __post_init__(self):
        if any(
            not isinstance(v, tuple) or len(v) != 263
            for v in (self.values, self.coverage, self.ambiguous)
        ):
            raise ValueError("Complete immutable outcome universe required")
        for value, coverage, ambiguous in zip(
            self.values, self.coverage, self.ambiguous, strict=True
        ):
            if type(coverage) is not bool or type(ambiguous) is not bool:
                raise ValueError("Boolean outcome masks required")
            if value is not None:
                integer(value)
            if (value is not None) != (coverage and not ambiguous):
                raise ValueError("Canonical outcome/mask inconsistency")

    @property
    def released_at(self):
        return self.epoch.target + timedelta(hours=1)
