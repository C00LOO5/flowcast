import hashlib
import json

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from flowcast_app.catalog import Catalog
from flowcast_app.config import Settings
from flowcast_app.resources import Resources

from flowcast.forecasting.data import SCHEMA


@pytest.fixture(scope="module")
def historical(tmp_path_factory):
    root = tmp_path_factory.mktemp("application-history")
    (root / "data/raw").mkdir(parents=True)
    reference = root / "data/raw/reference.csv"
    pd.DataFrame(
        {
            "LocationID": range(1, 264),
            "Zone": [f"Z{i}" for i in range(1, 264)],
            "Borough": "Test",
            "service_zone": "yellow",
        }
    ).to_csv(reference, index=False)
    entries = {
        "reference": {
            "root": "raw",
            "path": "reference.csv",
            "role": "reference",
            "sha256": hashlib.sha256(reference.read_bytes()).hexdigest(),
        }
    }
    times = pd.date_range(
        "2025-10-31T04:00:00Z", "2025-11-04T05:00:00Z", freq="h", inclusive="left"
    )
    times = times.append(
        pd.date_range("2025-12-03T05:00:00Z", "2026-01-03T05:00:00Z", freq="h", inclusive="left")
    )
    times = times.append(
        pd.date_range("2026-03-07T05:00:00Z", "2026-03-10T04:00:00Z", freq="h", inclusive="left")
    )
    frame = pd.MultiIndex.from_product(
        [times, range(1, 264)], names=["timestamp_utc", "zone_id"]
    ).to_frame(index=False)
    local = frame.timestamp_utc.dt.tz_convert("America/New_York").dt.tz_localize(None)
    ambiguous = local.dt.tz_localize("America/New_York", ambiguous="NaT").isna()
    coverage = frame.timestamp_utc.ne(pd.Timestamp("2025-12-20T05:00:00Z"))
    available = coverage & ~ambiguous
    counts = np.where(frame.zone_id == 1, 0, 7)
    frame["timestamp_local"] = local
    frame["pickup_count"] = pd.array(counts, dtype="Int64")
    frame.loc[~available, "pickup_count"] = pd.NA
    frame["target_available"], frame["dst_ambiguous"] = available, ambiguous
    frame["source_coverage_available"], frame["reconciliation_policy"] = coverage, "baseline"
    periods = local.dt.strftime("%Y-%m")
    directory = root / "data/processed"
    directory.mkdir()
    for period in periods.unique():
        path = directory / (period + ".parquet")
        pq.write_table(
            pa.Table.from_pandas(
                frame.loc[periods == period, list(SCHEMA)],
                schema=pa.schema(SCHEMA),
                preserve_index=False,
            ),
            path,
        )
        entries["observations-" + period] = {
            "root": "processed",
            "path": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "role": "observations",
        }
    catalog_path = root / "catalog.json"
    catalog_path.write_text(
        json.dumps(
            {
                "version": "phase05-runtime-catalog-v1",
                "entries": entries,
                "capabilities": {"observations": list(entries)},
            }
        )
    )
    settings = Settings(workspace=root, catalog_path=catalog_path)
    c = Catalog(settings)
    return c, Resources(settings)
