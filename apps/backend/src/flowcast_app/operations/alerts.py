"""Durable engineering alert episodes; human acknowledgement is orthogonal."""

import json
from contextlib import nullcontext

from flowcast_app.errors import AppError
from flowcast_app.forecast import now
from flowcast_app.operations.events import DAY, HOUR, digest, encoded
from flowcast_app.operations.state import transaction


def initialize(store):
    store.db.executescript("""
        CREATE TABLE IF NOT EXISTS conditions(key TEXT PRIMARY KEY,episode INTEGER,
          last INTEGER,warning INTEGER NOT NULL,high INTEGER NOT NULL,healthy INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS episodes(id INTEGER PRIMARY KEY,key TEXT NOT NULL,
          family TEXT NOT NULL,state TEXT NOT NULL,severity INTEGER NOT NULL,revision
          INTEGER NOT NULL,
          first INTEGER NOT NULL,last INTEGER NOT NULL,evidence TEXT NOT NULL,reference TEXT,
          threshold TEXT NOT NULL,acknowledgement TEXT,suppression TEXT,expires
          INTEGER,parent INTEGER);
        CREATE TABLE IF NOT EXISTS transitions(seq INTEGER PRIMARY KEY,episode INTEGER NOT NULL
          REFERENCES episodes(id),action TEXT NOT NULL,actual TEXT NOT NULL,simulated
          INTEGER NOT NULL,
          payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS alert_commands(id TEXT PRIMARY KEY,hash TEXT NOT
          NULL,result TEXT NOT NULL);
    """)


def transition(store, episode, action, clock, payload):
    payload = {
        **payload,
        "episode": dict(
            store.db.execute("SELECT * FROM episodes WHERE id=?", [episode]).fetchone()
        ),
    }
    store.db.execute(
        "INSERT INTO transitions(episode,action,actual,simulated,payload) VALUES(?,?,?,?,?)",
        [episode, action, now(), clock, encoded(payload)],
    )


def observe(
    store,
    key,
    family,
    clock,
    level,
    evidence,
    reference=None,
    *,
    primary=True,
    verified_recovery=False,
    observation_time=None,
):
    """Unknown breaks pending streaks, never resolves. Revisions never advance persistence."""
    # Monitoring owns the transaction when committing an evidence/observation pair.
    with nullcontext() if store.db.in_transaction else transaction(store.db):
        c = store.db.execute("SELECT * FROM conditions WHERE key=?", [key]).fetchone()
        if not c:
            store.db.execute("INSERT INTO conditions VALUES(?,NULL,NULL,0,0,0)", [key])
            c = store.db.execute("SELECT * FROM conditions WHERE key=?", [key]).fetchone()
        episode = store.db.execute("SELECT * FROM episodes WHERE id=?", [c["episode"]]).fetchone()
        tick = clock if observation_time is None else observation_time
        if not primary or (c["last"] == tick and not verified_recovery):
            if episode:
                transition(
                    store,
                    episode["id"],
                    "evidence_revision",
                    clock,
                    {"evidence": evidence, "level": level},
                )
            return
        step = HOUR if family == "delivery" else DAY
        immediate = family in ("quality", "integrity", "inference", "heartbeat", "resource")
        consecutive = c["last"] is not None and (immediate or tick == c["last"] + step)
        warning = (c["warning"] if consecutive else 0) + 1 if level and level >= 1 else 0
        high = (c["high"] if consecutive else 0) + 1 if level == 2 else 0
        healthy = (c["healthy"] if consecutive else 0) + 1 if level == 0 else 0
        opening = level is not None and (
            (level > 0 and immediate) or (family == "delivery" and level > 0) or warning >= 2
        )
        severity = (
            2
            if immediate and level
            else 2
            if family == "delivery" and (level == 2 or warning >= 3)
            else 2
            if high >= 2
            else 1
        )
        if level and (not episode or episode["state"] == "resolved"):
            parent = episode["id"] if episode else None
            cur = store.db.execute(
                (
                    "INSERT INTO "
                    "episodes(key,family,state,severity,revision,first,last,evidence,"
                    "reference,threshold,parent) VALUES(?,?,?,?,0,?,?,?,?,?,?)"
                ),
                [
                    key,
                    family,
                    "open" if opening else "pending",
                    severity,
                    clock,
                    clock,
                    evidence,
                    reference,
                    "phase06-monitoring-v1",
                    parent,
                ],
            )
            episode = store.db.execute(
                "SELECT * FROM episodes WHERE id=?", [cur.lastrowid]
            ).fetchone()
            transition(
                store,
                episode["id"],
                "reopened" if parent else episode["state"],
                clock,
                dict(episode),
            )
        elif episode and episode["state"] != "resolved":
            state = "open" if opening or episode["state"] == "open" else "pending"
            severity = max(episode["severity"], severity) if opening else episode["severity"]
            resolve = healthy >= 2
            if family in ("integrity", "resource"):
                resolve = level == 0 and verified_recovery
            if resolve:
                state = "resolved"
            store.db.execute(
                "UPDATE episodes SET state=?,severity=?,revision=revision+1,last=?,evidence=? "
                "WHERE id=?",
                [state, severity, clock, evidence, episode["id"]],
            )
            transition(
                store,
                episode["id"],
                "resolved" if resolve else "unknown" if level is None else "observation",
                clock,
                {"state": state, "severity": severity, "level": level, "evidence": evidence},
            )
        store.db.execute(
            "UPDATE conditions SET episode=?,last=?,warning=?,high=?,healthy=? WHERE key=?",
            [episode["id"] if episode else None, tick, warning, high, healthy, key],
        )


def human(store, episode, command, revision, action, note, clock, expiry=None):
    if not 1 <= len(note) <= 500 or action not in ("acknowledge", "suppress"):
        raise ValueError("Bounded action/note required")
    body = digest("alert-command-v1", [episode, revision, action, note, expiry])
    with transaction(store.db):
        prior = store.db.execute("SELECT * FROM alert_commands WHERE id=?", [command]).fetchone()
        if prior:
            if prior["hash"] != body:
                raise AppError(409, "command_conflict", "Command identity reused.")
            return json.loads(prior["result"])
        if action == "suppress" and (expiry is None or not clock < expiry <= clock + 7 * DAY):
            raise ValueError("Suppression expiry must be within seven simulated days")
        row = store.db.execute("SELECT * FROM episodes WHERE id=?", [episode]).fetchone()
        if not row:
            raise AppError(404, "alert_not_found", "Unknown alert.")
        if row["revision"] != revision:
            raise AppError(409, "state_conflict", "Stale alert revision.")
        if action == "acknowledge":
            store.db.execute(
                "UPDATE episodes SET acknowledgement=?,revision=revision+1 WHERE id=?",
                [note, episode],
            )
        else:
            store.db.execute(
                "UPDATE episodes SET suppression=?,expires=?,revision=revision+1 WHERE id=?",
                [note, expiry, episode],
            )
        transition(
            store, episode, action, clock, {"command": command, "note": note, "expires": expiry}
        )
        result = dict(store.db.execute("SELECT * FROM episodes WHERE id=?", [episode]).fetchone())
        store.db.execute(
            "INSERT INTO alert_commands VALUES(?,?,?)", [command, body, encoded(result)]
        )
        return result


def expire(store, clock):
    with transaction(store.db):
        for row in store.db.execute("SELECT id FROM episodes WHERE expires<=?", [clock]).fetchall():
            store.db.execute(
                "UPDATE episodes SET suppression=NULL,expires=NULL,revision=revision+1 WHERE id=?",
                [row["id"]],
            )
            transition(store, row["id"], "suppression_expired", clock, {})
