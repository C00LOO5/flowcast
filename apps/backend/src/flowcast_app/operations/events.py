"""Versioned identities, hourly envelopes and bounded deterministic arrival preparation."""

import hashlib
import json
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime, timedelta
from time import monotonic, sleep
from zoneinfo import ZoneInfo

HOUR = 3600_000_000
DAY = 24 * HOUR
NY = ZoneInfo("America/New_York")


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(domain, value):
    return hashlib.sha256(encoded([domain, value]).encode()).hexdigest()


def instant(value):
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    time = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if time.tzinfo is None or time.utcoffset() != timedelta(0):
        raise ValueError("Explicit UTC required")
    delta = time - datetime(1970, 1, 1, tzinfo=UTC)
    return delta.days * DAY + delta.seconds * 1_000_000 + delta.microseconds


def stamp(value):
    return (
        (datetime(1970, 1, 1, tzinfo=UTC) + timedelta(microseconds=value))
        .isoformat()
        .replace("+00:00", "Z")
    )


def calendar(value):
    utc = datetime.fromisoformat(stamp(value).replace("Z", "+00:00"))
    local = utc.astimezone(NY)
    naive = local.replace(tzinfo=None)
    ambiguous = (
        naive.replace(tzinfo=NY, fold=0).utcoffset() != naive.replace(tzinfo=NY, fold=1).utcoffset()
    )
    return naive.isoformat(), ambiguous


@dataclass(frozen=True)
class Configuration:
    start: int
    end: int
    version: str = "full-2025"
    horizons: tuple = (1, 3, 6, 24)
    uncertainty: bool = True
    seed: int = 6002
    scenario: str = "none"

    def __post_init__(self):
        gate = instant(
            "2026-01-01T05:00:00Z" if self.version == "full-2025" else "2025-11-01T04:00:00Z"
        )
        if self.version not in ("full-2025", "original-2025-jan-aug"):
            raise ValueError("Unsupported frozen version")
        if self.start % HOUR or self.end % HOUR or not 0 < self.end - self.start <= 31 * DAY:
            raise ValueError("Exact hourly bounds, duration <=31 days required")
        if self.start < gate or not self.horizons or len(set(self.horizons)) != len(self.horizons):
            raise ValueError("Model gate or horizon uniqueness violation")
        if any(type(h) is not int or h not in (1, 3, 6, 24) for h in self.horizons):
            raise ValueError("Unsupported horizon")
        if type(self.seed) is not int or type(self.uncertainty) is not bool:
            raise ValueError("Strict seed and uncertainty types required")
        if self.uncertainty and 1 not in self.horizons:
            raise ValueError("U01 requires h1")
        if self.scenario not in (
            "none",
            "duplicates",
            "delays",
            "outage",
            "drops",
            "invalid",
            "crash_before_ingestion",
            "crash_after_ingestion",
            "crash_before_publish",
            "crash_after_publish",
            "inference",
            "late_truth",
        ):
            raise ValueError("Unsupported scenario")

    @property
    def identity(self):
        return digest("phase06-simulation-v1", asdict(self))

    @property
    def scenario_id(self):
        return digest("scenario-v1", [self.scenario, "seed-v1", self.seed])

    def random(self, source, purpose, ordinal=0):
        value = [self.seed, self.scenario, source, purpose, ordinal]
        return int(digest("seed-v1", value)[:16], 16)


@dataclass(frozen=True)
class Observation:
    source_id: str
    partition: str
    publication: str
    start: int
    zone: int
    count: int | None
    coverage: bool
    ambiguous: bool
    available: bool
    local: str
    policy: str = "baseline"

    @property
    def payload(self):
        return asdict(self)

    @property
    def checksum(self):
        return digest("payload-v1", self.payload)

    def valid(self):
        local, ambiguous = calendar(self.start)
        return (
            type(self.zone) is int
            and 1 <= self.zone <= 263
            and self.start % HOUR == 0
            and all(type(v) is bool for v in (self.coverage, self.ambiguous, self.available))
            and self.policy == "baseline"
            and self.local == local
            and self.ambiguous == ambiguous
            and self.available == (self.coverage and not ambiguous)
            and (
                (type(self.count) is int and self.count >= 0)
                if self.available
                else self.count is None
            )
        )


@dataclass(frozen=True)
class Delivery:
    observation: Observation
    arrival: int
    identity: str
    expected_checksum: str
    bootstrap: bool = False


def deliveries(observation, config):
    """Prepare one source envelope; caller persists batches, not an unbounded heap."""
    end = observation.start + HOUR
    name = config.scenario
    selected = config.random(observation.source_id, "select") / 2**64 < 0.1
    if name == "outage" and instant("2026-02-11T05:00:00Z") <= observation.start < instant(
        "2026-02-11T07:00:00Z"
    ):
        return []
    if (
        name == "drops"
        and observation.zone in (1, 161, 263)
        and instant("2026-02-12T05:00:00Z") <= observation.start < instant("2026-02-13T05:00:00Z")
    ):
        return []
    delay = (3600 + config.random(observation.source_id, "delay") % 7201) * 1_000_000
    variants = [(observation, end + (delay if name == "delays" and selected else 0))]
    if name == "late_truth" and observation.start == instant("2026-02-10T05:00:00Z"):
        delays = {1: 25 * HOUR, 161: 7 * DAY, 263: 7 * DAY + 1_000_000}
        variants = [(observation, end + delays.get(observation.zone, 0))]
    if name == "duplicates" and selected:
        variants.append((observation, end + 60_000_000))
    if name == "invalid" and observation.start == instant("2026-02-10T12:00:00Z"):
        if observation.zone == 161 and observation.count is not None:
            variants.append((replace(observation, count=observation.count + 1), end + 60_000_000))
        if observation.zone == 1:
            variants = [(replace(observation, count=-1), end)]
        if observation.zone == 263:
            variants = [(replace(observation, available=not observation.available), end)]
            variants.append((replace(observation, zone=264), end + 120_000_000))
    return [
        Delivery(
            o,
            t,
            digest("delivery-v1", [config.scenario_id, observation.source_id, n, o.checksum]),
            observation.checksum,
        )
        for n, (o, t) in enumerate(variants)
    ]


class Sources:
    """Verified immutable canonical reads; only preparation sees unrestricted source rows."""

    def __init__(self, observations):
        self.observations = observations
        self.catalog = observations.catalog

    def rows(self, start, end):
        import pandas as pd

        for first in range(start, end, 10 * HOUR):
            last = min(end, first + 10 * HOUR)
            frame, _ = self.observations.frame(
                pd.Timestamp(stamp(first)), pd.Timestamp(stamp(last)), list(range(1, 264))
            )
            for row in frame.itertuples():
                t = instant(row.timestamp_utc.isoformat())
                period = row.timestamp_utc.tz_convert("America/New_York").strftime("%Y-%m")
                part = self.catalog.entries["observations-" + period].sha256
                key = "observations-2025" if period.startswith("2025") else "observations-q1-2026"
                publication = self.catalog.entries[key].sha256
                source = digest(
                    "event-v1", [publication, part, "baseline", int(row.zone_id), stamp(t)]
                )
                yield Observation(
                    source,
                    part,
                    publication,
                    t,
                    int(row.zone_id),
                    int(row.pickup_count) if row.target_available else None,
                    bool(row.source_coverage_available),
                    bool(row.dst_ambiguous),
                    bool(row.target_available),
                    calendar(t)[0],
                )


class Clock:
    """Pacing waits use monotonic time; logical work is never skipped to catch up."""

    def __init__(self, speed=0, now=monotonic, wait=sleep):
        if speed not in (0, 1, 60, 3600):
            raise ValueError("Unsupported pacing speed")
        self.speed, self.now, self.wait = speed, now, wait
        self.previous = None
        self.wall = now()

    def advance(self, timestamp, interrupted=lambda: False):
        if self.previous is not None and timestamp < self.previous:
            raise ValueError("Clock cannot move backwards")
        if self.previous is not None and self.speed:
            deadline = self.wall + (timestamp - self.previous) / 1_000_000 / self.speed
            while self.now() < deadline:
                if interrupted():
                    return False
                self.wait(min(0.1, deadline - self.now()))
        self.previous, self.wall = timestamp, self.now()
        return True
