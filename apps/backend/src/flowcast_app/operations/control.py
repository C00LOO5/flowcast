"""Trusted local metadata/control clients; never a second inference host."""

import json
import sqlite3

from flowcast_app.config import safe_path
from flowcast_app.errors import AppError
from flowcast_app.operations.state import LEGACY_SCHEMA, SCHEMA, Store


def control(settings, run, action, command_id=None, revision=None, speed=None):
    if not 1 <= len(run) <= 128 or any(
        c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in run
    ):
        raise ValueError("Invalid run identity")
    root = safe_path(settings.workspace, "data/operations/phase06")
    index = sqlite3.connect((root / "index.sqlite").as_uri() + "?mode=ro", uri=True)
    try:
        if index.execute("SELECT ready FROM runs WHERE id=?", [run]).fetchone() != (1,):
            raise ValueError("Unknown/incomplete run")
    finally:
        index.close()
    path = safe_path(root, run + "/run.sqlite")
    if action == "status":
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        try:
            row = dict(
                db.execute(
                    "SELECT schema,run,state,reason,revision,clock,phase FROM state"
                ).fetchone()
            )
            if row.pop("schema") not in (SCHEMA, LEGACY_SCHEMA) or row["run"] != run:
                raise ValueError("Invalid run schema/identity")
            return row, row
        finally:
            db.close()
    if action not in ("pause", "stop") or not command_id or not 1 <= len(command_id) <= 128:
        raise ValueError("Invalid control action/identity")
    store = Store(path, verify=False)
    try:
        if store.read_only:
            raise AppError(409, "legacy_read_only", "Accepted legacy evidence is read-only.")
        before = store.info()
        if revision is None:
            previous = store.db.execute(
                "SELECT result FROM commands WHERE id=?", [command_id]
            ).fetchone()
            revision = json.loads(previous[0])["revision"] - 1 if previous else before["revision"]
        result = store.command(command_id, revision, action, speed=speed)
        if action == "stop" and before["state"] == "paused":
            store.recover()  # No native work exists in paused state; safe terminal transition.
        return result, store.info()
    finally:
        store.close()
