"""Eligibility flags and mutually exclusive row accounting in DuckDB."""

import duckdb

from flowcast.preprocessing.inputs import SOURCE_COLUMNS, MonthlyInput

REASONS = (
    "missing_timestamp",
    "outside_period",
    "missing_pickup",
    "unknown_pickup",
    "special_pickup",
)


def classify_month(
    con: duckdb.DuckDBPyConnection,
    source: MonthlyInput,
    mapped_ids: list[int],
    special_ids: list[int],
) -> dict[str, int]:
    """Create classified and eligible views without modifying the source."""
    con.complete()
    con.read_parquet(str(source.path), file_row_number=True).create_view(
        "source_rows", replace=True
    )
    present = {r[0] for r in con.execute("DESCRIBE source_rows").fetchall()}
    fields = []
    for name in SOURCE_COLUMNS:
        dtype = "DOUBLE"
        if name.endswith("_datetime"):
            dtype = "TIMESTAMP"
        if name == "store_and_fwd_flag":
            dtype = "VARCHAR"
        fields.append(f'"{name}"' if name in present else f'NULL::{dtype} AS "{name}"')
    con.execute(
        "CREATE OR REPLACE TEMP VIEW raw_trips AS SELECT "
        + ", ".join(fields)
        + ", file_row_number FROM source_rows"
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE boundaries AS
        SELECT ?::TIMESTAMP AS start, ?::TIMESTAMP AS finish
    """,
        [source.start, source.end],
    )
    con.execute(
        "CREATE OR REPLACE TEMP TABLE zone_ids AS SELECT unnest(?) AS zone_id", [mapped_ids]
    )
    con.execute(
        "CREATE OR REPLACE TEMP TABLE special_ids AS SELECT unnest(?) AS zone_id", [special_ids]
    )
    con.execute("""
        CREATE OR REPLACE TEMP VIEW classified AS
        SELECT *,
            tpep_pickup_datetime IS NULL AS missing_timestamp,
            coalesce(tpep_pickup_datetime < start OR tpep_pickup_datetime >= finish,
                     false) AS outside_period,
            PULocationID IS NULL AS missing_pickup,
            PULocationID IS NOT NULL AND
                PULocationID NOT IN (SELECT zone_id FROM zone_ids) AND
                PULocationID NOT IN (SELECT zone_id FROM special_ids) AS unknown_pickup,
            coalesce(PULocationID IN (SELECT zone_id FROM special_ids), false)
                AS special_pickup
        FROM raw_trips CROSS JOIN boundaries
    """)
    excluded = " OR ".join(REASONS)
    con.execute(
        f"CREATE OR REPLACE TEMP VIEW eligible AS SELECT * FROM classified WHERE NOT ({excluded})"
    )
    expressions = ", ".join(f"count(*) FILTER (WHERE {name})" for name in REASONS)
    counts = con.execute(
        f"SELECT count(*), count(*) FILTER (WHERE {excluded}), {expressions} FROM classified"
    ).fetchone()
    return dict(zip(("input", "excluded", *REASONS), counts, strict=True))
