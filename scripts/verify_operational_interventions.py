"""Frozen monitor-only synthetic interventions; never estimator output."""

import json
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import numpy as np
import pandas as pd
from flowcast_app.forecast import clean, now
from flowcast_app.operations import alerts
from flowcast_app.operations.events import DAY, Configuration, encoded, instant
from flowcast_app.operations.state import Store
from flowcast_app.operations.statistics import js_distance, support, threshold


def main():
    root = Path("data/processed/phase06c-verification-v1") / ("synthetic-monitors-" + uuid4().hex)
    root.mkdir(exist_ok=False)
    config = Configuration(instant("2026-02-09T05Z"), instant("2026-02-16T05Z"), seed=6004)
    store = Store(
        root / "alerts.sqlite", config, {"classification": "synthetic_fixture"}, "synthetic_fixture"
    )
    alerts.initialize(store)
    started = perf_counter()
    results = []
    try:
        for scenario, family, value, reference in [
            ("M01", "feature", js_distance([1, 0], [0, 1]), None),
            ("M02", "error", 4.0, 1.0),
            ("M03", "coverage", 0.6, 0.8),
        ]:
            level = threshold(family, value, reference)
            assert level == 2
            windows = []
            for end in ("2026-02-15T00Z", "2026-02-16T00Z"):
                times = pd.date_range(
                    pd.Timestamp(end) - pd.Timedelta(days=7), periods=168, freq="h"
                ).repeat(8)
                supported = support(times, np.ones(len(times), dtype=bool))
                assert (
                    supported["supported"]
                    and supported["rows"] >= 1000
                    and supported["hours"] >= 144
                )
                tick = instant(end)
                alerts.observe(
                    store,
                    scenario,
                    family,
                    tick,
                    level,
                    "synthetic_fixture:" + end,
                    "synthetic_reference",
                )
                episode = dict(
                    store.db.execute("SELECT * FROM episodes WHERE key=?", [scenario]).fetchone()
                )
                windows.append(
                    {
                        "end": end,
                        "support": supported,
                        "state": episode["state"],
                        "severity": episode["severity"],
                    }
                )
            assert windows[0]["state"] == "pending" and windows[1]["state"] == "open"
            results.append(
                {
                    "scenario": scenario,
                    "family": family,
                    "value": value,
                    "reference": reference,
                    "windows": windows,
                }
            )
            # Zero-change control at the same two dates must not create an episode.
            healthy = threshold(family, 0 if family == "feature" else reference, reference)
            for end in ("2026-02-15T00Z", "2026-02-16T00Z"):
                alerts.observe(
                    store,
                    scenario + "-control",
                    family,
                    instant(end),
                    healthy,
                    "synthetic_fixture:control",
                )
            assert (
                store.db.execute(
                    "SELECT count(*) FROM episodes WHERE key=?", [scenario + "-control"]
                ).fetchone()[0]
                == 0
            )
        end = instant("2026-02-15T00Z")
        times = pd.date_range("2026-02-08T00Z", periods=143, freq="h").repeat(6)
        unsupported = support(times, np.ones(len(times), dtype=bool))
        assert not unsupported["supported"] and unsupported["rows"] < 1000
        for i, level in enumerate((2, None, 2)):
            alerts.observe(
                store, "M04", "feature", end + i * DAY, level, "synthetic_fixture:insufficient"
            )
        episode = dict(store.db.execute("SELECT * FROM episodes WHERE key='M04'").fetchone())
        assert episode["state"] == "pending"
        results.append(
            {
                "scenario": "M04",
                "support": unsupported,
                "levels": [2, None, 2],
                "state": episode["state"],
                "interpretation": "Unknown breaks persistence; never healthy",
            }
        )
        store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        result = {
            "classification": "synthetic_fixture; monitor-only, no estimator output",
            "actual_at_utc": now(),
            "wall_seconds": perf_counter() - started,
            "results": results,
            "control_false_episodes": 0,
            "database_bytes": store.path.stat().st_size,
            "limitations": (
                "Deterministic intervention arithmetic/lifecycle verification, "
                "not historical detector effectiveness or independent correlated-sample inference"
            ),
        }
        (root / "results.json").write_text(encoded(clean(result)), encoding="utf-8")
        print(json.dumps(clean(result), indent=2))
    finally:
        store.close()


if __name__ == "__main__":
    main()
