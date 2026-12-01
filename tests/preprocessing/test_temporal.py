from datetime import datetime
from pathlib import Path

import duckdb
import pytest

from flowcast.preprocessing.inputs import MonthlyInput
from flowcast.preprocessing.temporal import build_grids


@pytest.mark.parametrize(
    "year,month,end,local_hours,utc_hours,ambiguous",
    [
        (2025, 3, 4, 743, 743, 0),
        (2025, 11, 12, 720, 721, 2),
        (2024, 11, 12, 720, 721, 2),
        (2024, 2, 3, 696, 696, 0),
    ],
)
def test_calendar_and_coverage(year, month, end, local_hours, utc_hours, ambiguous):
    source = MonthlyInput(Path("unused"), datetime(year, month, 1), datetime(year, end, 1), 1)
    with duckdb.connect() as con:
        con.execute("CREATE TABLE zone_ids AS SELECT 1 AS zone_id UNION ALL SELECT 2")
        con.execute(
            """CREATE TABLE hourly_counts AS SELECT ?::TIMESTAMP AS timestamp_local,
            1 AS zone_id, 2::BIGINT AS baseline, 1::BIGINT AS r3""",
            [source.start],
        )
        con.execute("""CREATE TABLE hourly_coverage AS SELECT timestamp_local,
                       baseline AS citywide_pickups FROM hourly_counts""")
        audit = build_grids(con, source, "America/New_York")
        assert audit["local_rows"] == local_hours * 2
        assert audit["utc_rows"] == utc_hours * 2
        assert audit["ambiguous_targets"] == ambiguous * 2
        assert con.execute(
            "SELECT baseline, r3 FROM utc_grid WHERE target_available ORDER BY zone_id"
        ).fetchall() == [(2, 1), (0, 0)]
        assert con.execute(
            "SELECT count(*) FROM utc_grid WHERE NOT target_available AND baseline IS NOT NULL"
        ).fetchone() == (0,)


def test_nonexistent_pickups_require_decision():
    source = MonthlyInput(Path("unused"), datetime(2025, 3, 1), datetime(2025, 4, 1), 1)
    with duckdb.connect() as con:
        con.execute("""CREATE TABLE hourly_counts AS SELECT
            TIMESTAMP '2025-03-09 02:00' AS timestamp_local, 1 AS baseline""")
        with pytest.raises(ValueError, match="Owner disposition"):
            build_grids(con, source, "America/New_York")
