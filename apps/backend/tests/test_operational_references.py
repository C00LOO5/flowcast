from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from flowcast_app.config import Settings
from flowcast_app.operations import references
from flowcast_app.operations.codec import unpack
from flowcast_app.operations.events import digest
from test_operational_forecasting import geography

from flowcast.forecasting.data import Panel


@pytest.mark.parametrize("version", ["full-2025", "original-2025-jan-aug"])
def test_reference_scope_cutoff_cohorts_bins_and_integrity(tmp_path, version):
    stats = tmp_path / "statistics.npz"
    np.savez(stats, activity=np.array(["active"] * 263), scales=np.ones(263))

    class Observations:
        geography = geography()

        def history(self, origin, full):
            assert full
            expected = pd.Timestamp(
                "2026-01-01T04Z" if version == "full-2025" else "2025-09-01T03Z"
            )
            assert origin == expected
            times = pd.date_range(origin - pd.Timedelta(hours=2), origin, freq="h")
            values = np.full((3, 263), 5.0)
            return Panel(
                times,
                times.tz_convert("America/New_York").tz_localize(None),
                np.arange(1, 264),
                values,
                np.ones_like(values, dtype=bool),
                np.ones_like(values, dtype=bool),
                np.zeros_like(values, dtype=bool),
                "baseline",
                {},
                self.geography,
            ), []

    keys = {}

    def verify(key):
        keys[key] = SimpleNamespace(sha256=digest("synthetic-reference-input", key))
        return stats

    def read(path, conditions, params):
        assert version == "full-2025"
        assert params == [references.JAN_START.to_pydatetime(), references.JAN_END.to_pydatetime()]
        h = next((x for x in (24, 6, 3, 1) if f"h{x:02}" in path), 1)
        origins = pd.DatetimeIndex(["2026-01-31T03Z", "2026-02-01T03Z"])
        frame = pd.MultiIndex.from_product(
            [origins, range(1, 264)], names=["origin_utc", "zone_id"]
        ).to_frame(index=False)
        frame["horizon_hours"] = h
        frame["target_timestamp_utc"] = frame.origin_utc + pd.Timedelta(hours=h)
        frame["actual"] = 5.0
        frame.loc[frame.zone_id.eq(1), "actual"] = np.nan
        frame["target_available"] = frame.actual.notna()
        frame["B05"] = 6.0
        frame["prediction"] = 6.0
        frame["final_q10"] = 4.0
        frame["final_q90"] = 6.0
        frame["interval_available"] = True
        key = "synthetic-" + Path(path).name
        verify(key)
        return frame, key

    root = tmp_path / "operations"
    root.mkdir()
    services = SimpleNamespace(
        settings=Settings(workspace=tmp_path, temp_relative="spill"),
        observations=Observations(),
        catalog=SimpleNamespace(verify=verify, entries=keys),
        evidence=SimpleNamespace(read=read),
        operations_workspace=SimpleNamespace(root=root),
    )
    result = references.build(services, version)
    assert result["model_version"] == version
    assert len(result["distributions"]) == (24 if version == "full-2025" else 16)
    assert "borough:Test" in result["cohorts"]
    if version == "full-2025":
        assert result["membership"]["January/h24"]["target_months"]["2026-02"] == 526
        assert result["membership"]["January/h24"]["released"] == 524
        assert result["coverage"]["rows"] == 524
    else:
        assert result["prediction_activation"] is None and not result["errors"]
    metadata = references.save(services, result)
    assert metadata["bytes"] > 0
    assert references.load(root, version) == result
    payload = root / "references" / result["identity"] / "reference.zlib"
    payload.write_bytes(b"corrupted")
    with pytest.raises(ValueError, match="integrity"):
        references.load(root, version)
    with pytest.raises(ValueError):
        references.load(root, "unknown")
    with pytest.raises(ValueError):
        unpack(b"FCZ1corrupted")
