"""Exclusive, lossless partition publications with manifest-last completion."""

import json
import re
from dataclasses import asdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from flowcast.decision.contracts import Decision, Epoch, Solution, encoded, identity
from flowcast.preprocessing.storage import file_digest


def write_json(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(encoded(value), stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def _safe(root, name):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", name):
        raise ValueError("Bounded partition name required")
    path = root / name
    if path.is_symlink() or path.is_junction():
        raise ValueError("Publication links unsupported")
    return path


class Publication:
    def __init__(self, path, configuration, *, resume=False):
        self.path = Path(path)
        self.configuration = encoded(configuration)
        if resume:
            if self.path.is_symlink() or self.path.is_junction():
                raise ValueError("Publication links unsupported")
            if json.loads((self.path / "configuration.json").read_text()) != self.configuration:
                raise ValueError("Restart configuration mismatch")
            if (self.path / "manifest.json").exists():
                raise ValueError("Completed publication is immutable")
        else:
            self.path.mkdir(parents=True, exist_ok=False)
            write_json(self.path / "configuration.json", configuration)

    def partition(self, name, decisions, evaluation, ledger):
        directory = _safe(self.path, name)
        expected = identity("partition-input-v1", [[d.id for d in decisions], evaluation, ledger])
        marker = directory / "partition.json"
        if marker.exists():
            old = self._verify_partition(directory)
            if old["input_id"] != expected:
                raise ValueError("Restart decision identity mismatch")
            return False
        directory.mkdir(exist_ok=False)
        allocations = [
            {"decision_id": d.id, "policy": d.policy, "zone_id": i + 1, "x": x}
            for d in decisions
            for i, x in enumerate(d.solution.allocation)
        ]
        ids = [d.id for d in decisions]
        if len(set(ids)) != len(ids) or any(d.policy == "P04" for d in decisions):
            raise ValueError("Duplicate physical decision or alias allocation")
        schema = pa.schema(
            [
                ("decision_id", pa.string()),
                ("policy", pa.string()),
                ("zone_id", pa.int32()),
                ("x", pa.int64()),
            ]
        )
        pq.write_table(
            pa.Table.from_pylist(allocations, schema=schema), directory / "allocations.parquet"
        )
        payload = [
            {
                "decision_id": d.id,
                "payload": json.dumps(encoded(asdict(d)), sort_keys=True, allow_nan=False),
            }
            for d in decisions
        ]
        pq.write_table(
            pa.Table.from_pylist(
                payload, schema=pa.schema([("decision_id", pa.string()), ("payload", pa.string())])
            ),
            directory / "epochs.parquet",
        )
        write_json(directory / "evaluation.json", evaluation)
        write_json(directory / "ledger.json", ledger)
        write_json(
            marker,
            {
                "input_id": expected,
                "decisions": ids,
                "rows": len(allocations),
                "files": {p.name: file_digest(p) for p in directory.iterdir()},
            },
        )
        return True

    @staticmethod
    def _verify_partition(directory):
        marker = json.loads((directory / "partition.json").read_text())
        required = {"allocations.parquet", "epochs.parquet", "evaluation.json", "ledger.json"}
        if set(marker["files"]) != required:
            raise ValueError("Partition inventory mismatch")
        for name, digest in marker["files"].items():
            path = directory / name
            if path.is_symlink() or path.is_junction() or file_digest(path) != digest:
                raise ValueError("Partition hash mismatch")
        return marker

    def complete(self):
        partitions = {}
        seen = set()
        for child in self.path.iterdir():
            if child.is_dir():
                _safe(self.path, child.name)
                marker = self._verify_partition(child)
                if seen.intersection(marker["decisions"]):
                    raise ValueError("Duplicate physical decisions across partitions")
                seen.update(marker["decisions"])
                partitions[child.name] = file_digest(child / "partition.json")
        if not partitions:
            raise ValueError("Cannot complete empty publication")
        write_json(
            self.path / "manifest.json",
            {
                "schema": "phase07-publication-v1",
                "configuration_sha256": file_digest(self.path / "configuration.json"),
                "partitions": partitions,
                "physical_decisions": len(seen),
                "aliases": {"P04": "P06"},
            },
        )
        return read_publication(self.path)


def read_publication(path):
    path = Path(path)
    manifest = json.loads((path / "manifest.json").read_text())
    if (
        manifest["schema"] != "phase07-publication-v1"
        or file_digest(path / "configuration.json") != manifest["configuration_sha256"]
    ):
        raise ValueError("Publication configuration identity mismatch")
    decisions = []
    for name, digest in manifest["partitions"].items():
        directory = _safe(path, name)
        if file_digest(directory / "partition.json") != digest:
            raise ValueError("Partition marker identity mismatch")
        decisions.extend(read_partition(directory))
    if len(decisions) != manifest["physical_decisions"] or len({d.id for d in decisions}) != len(
        decisions
    ):
        raise ValueError("Publication decision inventory mismatch")
    return tuple(decisions)


def read_partition(directory):
    directory = Path(directory)
    marker = Publication._verify_partition(directory)
    decisions = []
    for row in pq.read_table(directory / "epochs.parquet").to_pylist():
        data = json.loads(row["payload"])
        epoch, s = data["epoch"], data["solution"]
        solution = Solution(
            tuple(s["allocation"]),
            s["adjustment"],
            Fraction(*map(int, s["served"])),
            Fraction(*map(int, s["objective"])),
            s["status"],
        )
        decision = Decision(
            Epoch(datetime.fromisoformat(epoch["origin"]), epoch["version"], epoch["horizon"]),
            data["reference_id"],
            data["input_id"],
            data["policy"],
            solution,
            data["wall_seconds"],
        )
        if decision.id != row["decision_id"]:
            raise ValueError("Lossless decision identity mismatch")
        decisions.append(decision)
    if [d.id for d in decisions] != marker["decisions"]:
        raise ValueError("Partition decision membership mismatch")
    stored = pq.read_table(directory / "allocations.parquet").to_pylist()
    expected = [
        {"decision_id": d.id, "policy": d.policy, "zone_id": i + 1, "x": x}
        for d in decisions
        for i, x in enumerate(d.solution.allocation)
    ]
    if stored != expected or len(stored) != marker["rows"]:
        raise ValueError("Allocation/epoch readback mismatch")
    return tuple(decisions)
