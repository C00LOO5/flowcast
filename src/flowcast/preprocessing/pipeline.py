"""Sequential monthly orchestration and completion-marked publication."""

import json
import logging
import subprocess
import time
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from flowcast.config import PROJECT_ROOT
from flowcast.preprocessing.aggregation import aggregate
from flowcast.preprocessing.database import preprocessing_connection
from flowcast.preprocessing.eligibility import REASONS, classify_month
from flowcast.preprocessing.inputs import (
    ZoneReference,
    discover_inputs,
    validate_reference,
)
from flowcast.preprocessing.quality import quality_indicators
from flowcast.preprocessing.reconciliation import reconcile
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast.preprocessing.storage import export_grids, file_digest
from flowcast.preprocessing.temporal import build_grids

logger = logging.getLogger(__name__)
DEFAULT_REFERENCE = ZoneReference()


def code_provenance() -> dict:
    """Resolve the code checkout, with explicit unknown values outside Git."""
    try:
        revision = subprocess.check_output(
            ["git", "-C", str(PROJECT_ROOT), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "-C", str(PROJECT_ROOT), "status", "--porcelain"],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        )
    except (OSError, subprocess.CalledProcessError):
        return {"code_revision": None, "code_dirty": None}
    return {"code_revision": revision, "code_dirty": dirty}


def preprocess(
    settings: PreprocessingSettings,
    year: int,
    months: list[int],
    destination: Path,
    reference: ZoneReference = DEFAULT_REFERENCE,
    *,
    policies: tuple[str, ...] = ("baseline", "r3"),
) -> Path:
    """Produce selected variants with one common coverage mask."""
    started = time.perf_counter()
    if (
        not policies
        or not set(policies) <= {"baseline", "r3"}
        or len(set(policies)) != len(policies)
    ):
        raise ValueError("Request distinct baseline and/or r3 output policies.")
    destination = destination.resolve()
    raw = settings.raw_data_dir.resolve()
    if destination == raw or raw in destination.parents or destination in raw.parents:
        raise ValueError("Output must be separate from raw storage.")
    if destination.exists():
        raise ValueError(f"Output already exists: {destination}")
    sources = discover_inputs(raw, year, months, stage="r3" if "r3" in policies else "quality")
    reference_path = raw / "taxi_zone_lookup.csv"
    mapped = validate_reference(reference_path, reference)
    reference_hash = file_digest(reference_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema_version": 1,
        "output_policies": policies,
        "coverage_policy": "adr-010-citywide-positive",
        "settings": {
            key: str(value)
            for key, value in asdict(settings).items()
            if key != "reconciliation_policy"
        },
        **code_provenance(),
        "versions": {name: version(name) for name in ("flowcast", "duckdb", "pyarrow", "pandas")},
        "reference": {
            "path": str(reference_path),
            "sha256": reference_hash,
            "snapshot": reference.snapshot,
            "expected_ids": sorted(reference.expected_ids),
            "special_ids": sorted(reference.special_ids),
        },
        "months": [],
    }
    with TemporaryDirectory(prefix=".flowcast-", dir=destination.parent) as staging:
        directory = Path(staging)
        with preprocessing_connection(settings) as con:
            for source in sources:
                tick = time.perf_counter()
                before = file_digest(source.path)
                audit = classify_month(con, source, mapped, sorted(reference.special_ids))
                quality = quality_indicators(con)
                audits = directory / "audit" / source.period
                audits.mkdir(parents=True)
                con.execute(
                    """
                    COPY (SELECT file_row_number, missing_dropoff, special_dropoff,
                        unknown_dropoff, missing_metadata, negative_duration,
                        zero_duration, negative_distance, zero_distance, negative_financial,
                        exact_duplicate, reversal_signal FROM quality_flags
                        ORDER BY file_row_number)
                    TO ? (FORMAT PARQUET, COMPRESSION ZSTD)
                """,
                    [str(audits / "record_quality.parquet")],
                )
                if "r3" in policies:
                    reconciliation = reconcile(con)
                else:
                    con.execute(
                        "CREATE OR REPLACE TEMP VIEW reconciled AS "
                        "SELECT *, false AS r3_excluded FROM eligible"
                    )
                    con.execute(
                        "CREATE OR REPLACE TEMP TABLE r3_groups AS "
                        "SELECT * FROM eligible WHERE false"
                    )
                    reconciliation = {"executed": False, "accepted_pairs": 0}
                counts = aggregate(con)
                calendar = build_grids(con, source, settings.timezone)
                files = export_grids(con, directory, source.period, policies)
                if "r3" not in policies:
                    counts["r3"] = None
                    counts["r3_excluded"] = None
                # Reason combinations retain overlapping counts without duplicating row totals.
                reasons = ", ".join(REASONS)
                con.execute(
                    f"""
                    COPY (SELECT file_row_number, {reasons} FROM classified
                          WHERE {" OR ".join(REASONS)} ORDER BY file_row_number)
                    TO ? (FORMAT PARQUET)
                """,
                    [str(audits / "excluded_records.parquet")],
                )
                con.execute(
                    f"""
                    COPY (SELECT {reasons}, count(*) AS records FROM classified
                          GROUP BY {reasons} ORDER BY {reasons})
                    TO ? (FORMAT PARQUET)
                """,
                    [str(audits / "exclusion_combinations.parquet")],
                )
                con.execute(
                    """
                    COPY (SELECT * FROM r3_groups ORDER BY VendorID, tpep_pickup_datetime,
                        tpep_dropoff_datetime, PULocationID, DOLocationID, trip_distance)
                    TO ? (FORMAT PARQUET, COMPRESSION ZSTD)
                """,
                    [str(audits / "reconciliation.parquet")],
                )
                con.execute(
                    """
                    COPY (SELECT c.timestamp_local, coalesce(h.citywide_pickups, 0)
                        AS citywide_pickups FROM
                        (SELECT DISTINCT timestamp_local FROM calendar) c
                        LEFT JOIN hourly_coverage h USING (timestamp_local) ORDER BY 1)
                    TO ? (HEADER, DELIMITER ',')
                """,
                    [str(audits / "citywide_coverage.csv")],
                )
                volume = con.execute("""
                    SELECT min(citywide_pickups), median(citywide_pickups),
                        max(citywide_pickups) FROM hourly_coverage
                """).fetchone()
                suspicious = con.execute("""
                    SELECT timestamp_local::VARCHAR, citywide_pickups FROM hourly_coverage
                    WHERE citywide_pickups < (SELECT median(citywide_pickups) / 10
                        FROM hourly_coverage)
                    OR citywide_pickups > (SELECT median(citywide_pickups) * 5
                        FROM hourly_coverage) ORDER BY 1
                """).fetchall()
                if suspicious:
                    logger.warning("%s has %s volume diagnostics", source.period, len(suspicious))
                if calendar["uncovered_targets"]:
                    logger.warning("%s has uncertain hourly coverage", source.period)
                if file_digest(source.path) != before:
                    raise ValueError(f"Raw source changed during processing: {source.path}")
                manifest["months"].append(
                    {
                        "period": source.period,
                        "source": str(source.path),
                        "sha256": before,
                        "eligibility": audit,
                        "quality": quality,
                        "reconciliation": reconciliation,
                        "counts": counts,
                        "calendar": calendar,
                        "files": files,
                        "citywide_min_median_max": volume,
                        "volume_diagnostics": suspicious,
                        "seconds": time.perf_counter() - tick,
                    }
                )
                logger.info("Completed %s in %.3fs", source.period, time.perf_counter() - tick)
        if file_digest(reference_path) != reference_hash:
            raise ValueError("Reference changed during processing.")
        manifest["artifact_hashes"] = {
            str(path.relative_to(directory)).replace("\\", "/"): file_digest(path)
            for path in directory.rglob("*")
            if path.is_file()
        }
        manifest["seconds"] = time.perf_counter() - started
        (directory / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        # Exclusive mkdir reserves publication across platforms. Consumers require manifest.json.
        destination.mkdir()
        try:
            for entry in directory.iterdir():
                if entry.name != "manifest.json":
                    entry.rename(destination / entry.name)
            (directory / "manifest.json").rename(destination / "manifest.json")
        except BaseException:
            # Keep incomplete output for inspection. Never overwrite another writer's destination.
            raise
    return destination
