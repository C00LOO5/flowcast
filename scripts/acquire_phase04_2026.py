"""Serial official Q1-2026 acquisition and schema/readability evidence; no modelling."""

import json
import shutil
from pathlib import Path

import pyarrow.parquet as pq
import requests

from flowcast.forecasting.experiment_ledger import now, write_json
from flowcast.ingestion import build_trip_url, download_trip_data
from flowcast.preprocessing.inputs import discover_inputs, validate_reference
from flowcast.preprocessing.storage import file_digest


def main():
    raw = Path("data/raw")
    evidence = Path("data/processed/phase04-acquisition-2026-q1-v1")
    evidence.mkdir(parents=True, exist_ok=False)
    reference = raw / "taxi_zone_lookup.csv"
    validate_reference(reference)
    reference_digest = file_digest(reference)
    expected = json.loads(
        Path("data/processed/phase02-remediation-2025-v1/manifest.json").read_text()
    )
    if reference_digest != expected["reference"]["sha256"]:
        raise ValueError("Original geographical reference digest mismatch")
    heads = []
    for month in (1, 2, 3):
        url = build_trip_url(2026, month)
        response = requests.head(url, timeout=30, allow_redirects=True)
        response.raise_for_status()
        heads.append(
            {
                "month": month,
                "url": url,
                "resolved_url": response.url,
                "content_length": response.headers.get("Content-Length"),
                "etag": response.headers.get("ETag"),
            }
        )
    free = shutil.disk_usage(Path.cwd()).free
    capacity = {"at_utc": now(), "files": heads, "disk_free_bytes": free}
    write_json(evidence / "capacity.json", capacity)
    if free < 10 * 1024**3 + sum(int(r["content_length"] or 0) for r in heads):
        raise ValueError("Insufficient space for sources and approved derived/temp envelopes")
    records = []
    for month in (1, 2, 3):
        started = now()
        existing = (raw / f"yellow_tripdata_2026-{month:02}.parquet").exists()
        path = download_trip_data(2026, month, output_dir=raw, overwrite=False)
        item = discover_inputs(raw, 2026, [month], stage="quality")[0]
        with pq.ParquetFile(path) as source:
            read_rows = sum(len(batch) for batch in source.iter_batches(batch_size=65536))
            schema = {field.name: str(field.type) for field in source.schema_arrow}
        if read_rows != item.rows:
            raise ValueError("Full source readability/row count mismatch")
        record = {
            "period": item.period,
            "url": build_trip_url(2026, month),
            "started_at_utc": started,
            "validated_at_utc": now(),
            "reused_existing": existing,
            "path": str(path.resolve()),
            "bytes": path.stat().st_size,
            "sha256": file_digest(path),
            "rows": item.rows,
            "full_read_rows": read_rows,
            "schema": schema,
            "reference_sha256": reference_digest,
            "reporting_bounds_local": [str(item.start), str(item.end)],
        }
        write_json(evidence / f"2026-{month:02}.json", record)
        records.append(record)
        print(json.dumps(record), flush=True)
    write_json(
        evidence / "manifest.json",
        {
            "version": "phase04-acquisition-v1",
            "completed_at_utc": now(),
            "source_page": "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page",
            "reference_sha256": reference_digest,
            "records": records,
            "artifact_hashes": {p.name: file_digest(p) for p in evidence.iterdir() if p.is_file()},
        },
    )


if __name__ == "__main__":
    main()
