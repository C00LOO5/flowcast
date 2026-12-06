"""Bounded lossless representation comparison; accepted DB stays read-only.

New disposable samples are retained under the supplied fresh directory. Source tables
use 2630 rows; prediction/outcome tables use 4734 rows; all seven metric revisions
are included to measure their actual overflow/storage behavior. Not a complete DB copy.
"""

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path
from time import perf_counter

from flowcast_app.operations.codec import pack
from flowcast_app.operations.state import connect


def compare(source, root):
    root.mkdir(exist_ok=False)
    old = sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)
    result = {}
    try:
        for table in (
            "expected",
            "schedule",
            "deliveries",
            "accepted",
            "snapshots",
            "jobs",
            "predictions",
            "outcomes",
            "windows",
        ):
            definition = old.execute(
                "SELECT sql FROM sqlite_schema WHERE name=?", [table]
            ).fetchone()[0]
            size = 2630 if table in ("expected", "schedule", "deliveries", "accepted") else 4734
            sample = old.execute(
                f'SELECT * FROM "{table}" ORDER BY rowid LIMIT ?', [size]
            ).fetchall()
            names = [x[1] for x in old.execute(f'PRAGMA table_info("{table}")')]
            content = names.index("payload") if "payload" in names else None
            record = {"rows": len(sample)}
            for mode in ("text", "compressed"):
                path = root / f"{table}-{mode}.sqlite"
                db = connect(path)
                # Isolated table-size fixture, not an operational database. Dependencies
                # are deliberately absent; real Store tests keep FK enforcement enabled.
                db.execute("PRAGMA foreign_keys=OFF")
                start = perf_counter()
                db.execute(
                    definition.replace("payload TEXT", "payload FCJSON")
                    if mode == "compressed"
                    else definition
                )
                # Preserve all indexes for this sampled table, including explicit ones.
                for (sql,) in old.execute(
                    "SELECT sql FROM sqlite_schema WHERE type='index' AND tbl_name=? AND sql "
                    "IS NOT NULL",
                    [table],
                ):
                    db.execute(sql)
                values = [
                    tuple(
                        pack(v) if mode == "compressed" and i == content else v
                        for i, v in enumerate(row)
                    )
                    for row in sample
                ]
                db.executemany(
                    f'INSERT INTO "{table}" VALUES({",".join("?" for _ in names)})', values
                )
                wal = Path(str(path) + "-wal")
                wal_size = wal.stat().st_size if wal.exists() else 0
                readback = db.execute(f'SELECT * FROM "{table}" ORDER BY rowid').fetchall()
                assert [tuple(x) for x in readback] == sample
                record[mode] = {"seconds": perf_counter() - start, "wal_observed": wal_size}
                db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                db.close()
                record[mode]["database_bytes"] = path.stat().st_size
                record[mode]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            result[table] = record
        return result
    finally:
        old.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    measurements = compare(args.source, args.destination)
    (args.destination / "comparison.json").write_text(
        json.dumps(measurements, indent=2), encoding="utf-8"
    )
    print(json.dumps(measurements, indent=2))
