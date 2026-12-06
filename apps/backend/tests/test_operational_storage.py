import json
import random
import sqlite3

import pytest
from flowcast_app.operations.codec import pack, unpack
from flowcast_app.operations.events import encoded
from flowcast_app.operations.state import LEGACY_SCHEMA, Store, connect
from test_operational_events import config

from scripts.inspect_operational_storage import inspect


def test_lossless_storage_sqlite_and_page_accounting(tmp_path):
    path = tmp_path / "sample.sqlite"
    db = connect(path)
    db.execute("CREATE TABLE evidence(id INTEGER PRIMARY KEY,payload FCJSON)")
    values = ["{}", encoded({"raw": [1.2345678901234567, None, -1.0, 0, 2**53 + 1] * 5000})]
    values.append(encoded([random.Random(i).random() for i in range(5000)]))
    for i, value in enumerate(values):
        assert (
            unpack(bytes(pack(value), "utf-8") if isinstance(pack(value), str) else pack(value))
            == value
        )
        db.execute("INSERT INTO evidence VALUES(?,?)", [i, pack(value)])
    assert [r[0] for r in db.execute("SELECT payload FROM evidence ORDER BY id")] == values
    db.close()
    stats = inspect(path)
    assert stats["accounted_pages"] == stats["page_count"]
    assert stats["file_bytes"] == stats["page_size"] * stats["page_count"]
    assert stats["populations"]["evidence"] == 3
    assert stats["objects"]["evidence"]["overflow_pages"] > 0


def test_legacy_evidence_is_read_only_without_migration(tmp_path):
    path = tmp_path / "run.sqlite"
    store = Store(path, config(), {}, "legacy")
    store.db.execute("UPDATE state SET schema=?", [LEGACY_SCHEMA])
    store.close()
    with Store(path).db as db:
        before = json.loads(db.execute("SELECT config FROM state").fetchone()[0])
        assert before["horizons"] == [1, 3, 6, 24]
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            db.execute("UPDATE state SET phase=1")


def test_legacy_backup_cannot_be_silently_restored_as_v2(tmp_path):
    from flowcast_app.operations.state import Workspace

    path = tmp_path / "legacy.sqlite"
    store = Store(path, config(), {}, "legacy")
    store.change("paused")
    store.db.execute("UPDATE state SET schema=?", [LEGACY_SCHEMA])
    store.close()
    legacy = Store(path)
    try:
        manifest = legacy.backup(tmp_path / "backup.sqlite")
    finally:
        legacy.close()
    assert manifest["schema"] == LEGACY_SCHEMA
    with Workspace(tmp_path / "workspace") as host:
        with pytest.raises(ValueError, match="Legacy"):
            host.restore((tmp_path / "backup.sqlite").resolve())
