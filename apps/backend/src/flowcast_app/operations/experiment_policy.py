"""Fixed protocol030 cases; no arbitrary HTTP event-policy or resource override."""

import json
from dataclasses import asdict, dataclass, replace

from flowcast_app.operations.events import Configuration, deliveries, digest, encoded, instant
from flowcast_app.operations.limits import GIB, Storage, projection
from flowcast_app.operations.state import transaction

SCENARIOS = {
    "C12": "none",
    "F01": "duplicates",
    "F02": "delays",
    "F03": "outage",
    "F04": "drops",
    "F05": "invalid",
    "F06a": "crash_before_ingestion",
    "F06b": "crash_after_ingestion",
    "F06c": "crash_before_publish",
    "F06d": "crash_after_publish",
    "F07": "none",
    "F08": "inference",
    "F09c": "late_truth",
}
VERSION = "phase06-bounded-fault-policy-v1"


@dataclass(frozen=True)
class Case:
    name: str

    def __post_init__(self):
        if self.name not in SCENARIOS:
            raise ValueError("Unknown protocol030 case")

    @property
    def config(self):
        return Configuration(
            instant("2026-02-10T05Z"),
            instant("2026-02-10T17Z"),
            horizons=(1, 3),
            uncertainty=True,
            seed=6004,
            scenario=SCENARIOS[self.name],
        )

    @property
    def definition(self):
        return {
            "version": VERSION,
            "protocol": "phase06-resource-constrained-v1",
            "case": self.name,
            "configuration": asdict(self.config),
            "outage": [instant("2026-02-10T08Z"), instant("2026-02-10T10Z")],
            "selected_drop": [instant("2026-02-10T10Z"), instant("2026-02-10T13Z")],
            "selected_zones": [1, 161, 263],
            "other_parameters": "unchanged seed-v1/F05/F06/F08/F09c definitions",
        }

    @property
    def identity(self):
        return digest(VERSION, self.definition)

    @property
    def storage(self):
        estimate = projection(self.config)["twofold_database_bytes"]
        quarter = GIB // 4
        cap = max(2 * GIB, (estimate * 10 // (9 * quarter) + 1) * quarter)
        if cap > 8 * GIB:
            raise ValueError("Protocol030 projection exceeds conditional owner ceiling")
        return Storage("phase06-rcp-storage-v1", cap, 20 * GIB, 30 * GIB, 20 * GIB)

    def deliveries(self, observation):
        t = observation.start
        if self.name == "F03" and instant("2026-02-10T08Z") <= t < instant("2026-02-10T10Z"):
            return []
        if (
            self.name == "F04"
            and observation.zone in (1, 161, 263)
            and instant("2026-02-10T10Z") <= t < instant("2026-02-10T13Z")
        ):
            return []
        return [
            replace(
                d,
                identity=digest(
                    "delivery-v1", [self.identity, observation.source_id, n, d.observation.checksum]
                ),
            )
            for n, d in enumerate(deliveries(observation, self.config))
        ]

    def install(self, store):
        if store.config != self.config:
            raise ValueError("Protocol030 case configuration mismatch")
        with transaction(store.db):
            store.db.execute(
                "CREATE TABLE event_policy_v1(id INTEGER PRIMARY KEY CHECK(id=1),"
                "payload TEXT NOT NULL,checksum TEXT NOT NULL)"
            )
            store.db.execute(
                "INSERT INTO event_policy_v1 VALUES(1,?,?)",
                [encoded(self.definition), self.identity],
            )


def load(store):
    if not store.db.execute("SELECT 1 FROM sqlite_schema WHERE name='event_policy_v1'").fetchone():
        return None
    row = store.db.execute("SELECT payload,checksum FROM event_policy_v1 WHERE id=1").fetchone()
    if not row:
        raise ValueError("Missing event-policy evidence")
    body = json.loads(row[0])
    case = Case(body.get("case"))
    if (
        encoded(body) != encoded(case.definition)
        or row[1] != case.identity
        or store.config != case.config
    ):
        raise ValueError("Event-policy evidence/configuration mismatch")
    return case
