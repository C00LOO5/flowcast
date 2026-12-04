from dataclasses import replace

import pytest
from flowcast_app.operations.events import (
    DAY,
    HOUR,
    Clock,
    Configuration,
    Observation,
    calendar,
    deliveries,
    digest,
    instant,
    stamp,
)


def observation(t="2026-02-10T12:00:00Z", zone=161, count=7):
    start = instant(t)
    local, ambiguous = calendar(start)
    return Observation(
        digest("source", [t, zone]),
        "partition",
        "publication",
        start,
        zone,
        None if ambiguous else count,
        True,
        ambiguous,
        not ambiguous,
        local,
    )


def config(scenario="none", **kwargs):
    return Configuration(
        instant("2026-02-09T05:00:00Z"),
        instant("2026-02-16T05:00:00Z"),
        scenario=scenario,
        **kwargs,
    )


@pytest.mark.parametrize(
    "time",
    [
        "2025-03-09T06:00:00Z",
        "2025-03-09T07:00:00Z",
        "2025-11-02T05:00:00Z",
        "2025-11-02T06:00:00Z",
        "2026-01-01T00:00:00Z",
        "2026-03-08T07:00:00Z",
        "2026-02-01T00:00:00Z",
    ],
)
def test_calendar_roundtrip_and_nullable_observation(time):
    o = observation(time)
    assert stamp(instant(time)) == time
    assert o.valid()
    if "2025-11-02T0" in time:
        assert o.ambiguous and o.count is None
    assert not replace(o, zone=264).valid()
    assert not replace(o, count=-1).valid()
    assert not replace(o, local="wrong").valid()
    assert not replace(o, available=not o.available).valid()


def test_seed_schedule_faults_and_identities():
    rows = [observation(zone=z) for z in range(1, 264)]
    for name in ("none", "delays", "duplicates", "invalid"):
        c = config(name)
        a = sorted((d.arrival, d.identity) for o in rows for d in deliveries(o, c))
        b = sorted((d.arrival, d.identity) for o in reversed(rows) for d in deliveries(o, c))
        assert a == b
        assert len({key for _, key in a}) == len(a)
    assert len(deliveries(observation(zone=263), config("invalid"))) == 2
    assert not deliveries(observation("2026-02-11T05:00:00Z"), config("outage"))
    assert not deliveries(observation("2026-02-12T05:00:00Z", zone=1), config("drops"))
    assert deliveries(observation("2026-02-13T05:00:00Z", zone=1), config("drops"))
    assert config().identity != config(seed=2).identity
    assert config().scenario_id != config("delays").scenario_id


def test_sources_read_real_duckdb_grid_and_verified_partitions(historical):
    from flowcast_app.data import Observations
    from flowcast_app.operations.events import Sources

    catalog, resources = historical
    catalog.entries["observations-2025"] = catalog.entries["reference"]
    source = Sources(Observations(catalog, resources))
    start = instant("2025-12-10T00:00:00Z")
    rows = list(source.rows(start, start + 11 * HOUR))
    assert len(rows) == 11 * 263
    assert all(o.valid() for o in rows)
    assert len({o.source_id for o in rows}) == len(rows)
    assert rows[0].count == 0


def test_microsecond_time_and_original_selected_model_gate():
    base = instant("2026-02-10T12:00:00Z")
    for us in (1, 2, 3, 7, 999999):
        value = f"2026-02-10T12:00:00.{us:06}Z"
        assert instant(value) == base + us
        assert stamp(instant(value)) == value
    gate = instant("2025-11-01T04:00:00Z")
    assert Configuration(gate, gate + HOUR, version="original-2025-jan-aug").start == gate
    with pytest.raises(ValueError):
        Configuration(gate - HOUR, gate + HOUR, version="original-2025-jan-aug")


@pytest.mark.parametrize(
    "changes",
    [
        {"end": instant("2026-02-09T05:00:00Z")},
        {"start": 1},
        {"end": instant("2026-02-09T05:00:00Z") + 32 * DAY},
        {"version": "bad"},
        {"horizons": (1, 1)},
        {"horizons": (True,)},
        {"horizons": ()},
        {"horizons": (3,)},
        {"seed": True},
        {"uncertainty": 1},
        {"scenario": "bad"},
        {"start": instant("2025-01-01T00:00:00Z")},
    ],
)
def test_configuration_rejects_contract_changes(changes):
    with pytest.raises(ValueError):
        replace(config(), **changes)
    with pytest.raises(ValueError):
        instant("2026-01-01T00:00:00")


@pytest.mark.parametrize("speed", [0, 1, 60, 3600])
def test_clock_never_skips_and_restarts_at_same_logical_boundary(speed):
    wall = [0.0]

    def wait(n):
        wall[0] += n

    clock = Clock(speed, lambda: wall[0], wait)
    times = [0, 1_000_000, 2_000_000]
    assert [t for t in times if clock.advance(t)] == times
    restarted = Clock(speed, lambda: wall[0], wait)
    assert restarted.advance(times[-1])
    wall[0] += 100
    assert restarted.advance(times[-1] + HOUR)
    with pytest.raises(ValueError):
        restarted.advance(0)
    with pytest.raises(ValueError):
        Clock(7)
    waiting = Clock(1, lambda: 0, wait)
    waiting.advance(0)
    assert not waiting.advance(HOUR, lambda: True)
