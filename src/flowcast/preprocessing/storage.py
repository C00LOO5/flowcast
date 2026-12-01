"""Provenance and ordered Parquet storage for completed preprocessing runs."""

import hashlib
from pathlib import Path

import duckdb


def file_digest(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def export_grids(
    con: duckdb.DuckDBPyConnection,
    directory: Path,
    period: str,
    policies: tuple[str, ...] = ("baseline", "r3"),
) -> dict:
    result = {}
    for policy in policies:
        partition = directory / policy / period
        partition.mkdir(parents=True)
        for representation in ("local", "utc"):
            table = f"{representation}_grid"
            available = "source_coverage_available"
            utc_column = ""
            if representation == "utc":
                available = "target_available"
                utc_column = "timestamp_utc,"
            path = partition / f"{representation}.parquet"
            con.execute(
                f"""
                COPY (SELECT {utc_column} timestamp_local, zone_id,
                    {policy} AS pickup_count, {available} AS target_available,
                    dst_ambiguous, source_coverage_available,
                    '{policy}' AS reconciliation_policy
                    FROM {table} ORDER BY timestamp_local, zone_id {
                    ", timestamp_utc" if representation == "utc" else ""
                }
                ) TO ? (FORMAT PARQUET, COMPRESSION ZSTD)
            """,
                [str(path)],
            )
            result[f"{policy}/{period}/{representation}"] = file_digest(path)
    return result
