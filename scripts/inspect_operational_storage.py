"""Read-only page ownership inspection of a quiescent SQLite file (no extension).

Implements sqlite.org/fileformat2.html btree/overflow layout; refuses a nonempty WAL.
Not a database repair tool. Validates every allocated page is accounted for.
"""

import argparse
import json
import sqlite3
from pathlib import Path


def varint(data, offset):
    value = 0
    for i in range(9):
        byte = data[offset + i]
        value = (value << (8 if i == 8 else 7)) | (byte if i == 8 else byte & 127)
        if byte < 128 or i == 8:
            return value, offset + i + 1
    raise ValueError("Invalid varint")


def inspect(path):
    path = Path(path).resolve()
    wal = Path(str(path) + "-wal")
    if wal.exists() and wal.stat().st_size:
        raise ValueError("Inspection requires quiescent checkpointed DB; never ignores WAL")
    with path.open("rb") as file:
        header = file.read(100)
        if header[:16] != b"SQLite format 3\0":
            raise ValueError("Not SQLite")
        page_size = int.from_bytes(header[16:18], "big")
        page_size = 65536 if page_size == 1 else page_size
        usable = page_size - header[20]
        if int.from_bytes(header[52:56], "big"):
            raise ValueError("Pointer-map/autovacuum files outside diagnostic scope")
        assigned = set()

        def page(number):
            if number <= 0 or number in assigned:
                raise ValueError("Repeated/invalid page ownership")
            assigned.add(number)
            file.seek((number - 1) * page_size)
            data = file.read(page_size)
            if len(data) != page_size:
                raise ValueError("Truncated page")
            return data

        def tree(root):
            pending = [root]
            n = overflow = cells = payload = unused = 0
            while pending:
                number = pending.pop()
                data = page(number)
                n += 1
                h = 100 if number == 1 else 0
                kind = data[h]
                if kind not in (2, 5, 10, 13):
                    raise ValueError("Unsupported btree page")
                interior = kind in (2, 5)
                count = int.from_bytes(data[h + 3 : h + 5], "big")
                cells += count
                used = h + (12 if interior else 8) + 2 * count
                if interior:
                    pending.append(int.from_bytes(data[h + 8 : h + 12], "big"))
                for i in range(count):
                    off = h + (12 if interior else 8) + 2 * i
                    cell = int.from_bytes(data[off : off + 2], "big")
                    beginning = cell
                    if interior:
                        pending.append(int.from_bytes(data[cell : cell + 4], "big"))
                        cell += 4
                    if kind == 5:
                        _, ending = varint(data, cell)
                        used += ending - beginning
                        continue
                    size, pos = varint(data, cell)
                    payload += size
                    if kind == 13:
                        _, pos = varint(data, pos)
                    minimum = ((usable - 12) * 32 // 255) - 23
                    maximum = usable - 35 if kind == 13 else ((usable - 12) * 64 // 255) - 23
                    if size > maximum:
                        local = minimum + (size - minimum) % (usable - 4)
                        if local > maximum:
                            local = minimum
                        used += pos - beginning + local + 4
                        following = int.from_bytes(data[pos + local : pos + local + 4], "big")
                        remaining = size - local
                        while following:
                            block = page(following)
                            overflow += 1
                            unused += usable - 4 - min(remaining, usable - 4)
                            remaining -= min(remaining, usable - 4)
                            following = int.from_bytes(block[:4], "big")
                        if remaining:
                            raise ValueError("Incomplete overflow")
                    else:
                        used += pos - beginning + size
                if used > usable:
                    raise ValueError("Invalid used-page accounting")
                unused += usable - used
            return dict(
                btree_pages=n,
                overflow_pages=overflow,
                cells=cells,
                payload_bytes=payload,
                allocated_bytes=(n + overflow) * page_size,
                unused_bytes=unused,
            )

        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            objects = {"sqlite_schema": tree(1)}
            populations = {}
            for kind, name, root in db.execute(
                "SELECT type,name,rootpage FROM sqlite_schema WHERE rootpage>0 ORDER BY name"
            ):
                objects[name] = {"kind": kind, **tree(root)}
                if kind == "table":
                    populations[name] = db.execute(
                        'SELECT count(*) FROM "' + name.replace('"', '""') + '"'
                    ).fetchone()[0]
            free = db.execute("PRAGMA freelist_count").fetchone()[0]
            pages = db.execute("PRAGMA page_count").fetchone()[0]
            if len(assigned) + free != pages:
                raise ValueError("Page accounting did not reconcile")
            return dict(
                page_size=page_size,
                page_count=pages,
                freelist_pages=free,
                accounted_pages=len(assigned),
                file_bytes=path.stat().st_size,
                objects=objects,
                populations=populations,
            )
        finally:
            db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as target:
        json.dump(inspect(args.database), target, indent=2)
