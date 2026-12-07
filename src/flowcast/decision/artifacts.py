"""Exclusive, lossless partition publications with manifest-last completion."""

import gzip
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


def read_metadata(directory, name):
    """Read a fixed lossless metadata member in either accepted publication encoding."""
    if name not in ("evaluation", "ledger"):
        raise ValueError("Unknown metadata member")
    directory = Path(directory)
    marker = json.loads((directory / "partition.json").read_text())
    encoding = marker.get("json_encoding", "plain")
    if encoding not in ("plain", "gzip"):
        raise ValueError("Unknown publication metadata encoding")
    path = directory / (name + (".json.gz" if encoding == "gzip" else ".json"))
    data = gzip.decompress(path.read_bytes()) if encoding == "gzip" else path.read_bytes()
    return json.loads(data)


def allocation_rows(decisions):
    """Compute each immutable vector identity once, rather than once per zone."""
    for decision in decisions:
        key = decision.id
        for i, x in enumerate(decision.solution.allocation):
            yield {"decision_id": key, "policy": decision.policy, "zone_id": i + 1, "x": x}


def restore_decision(data):
    """Reconstruct the lossless payload shared by publications and recovery journals."""
    epoch, solution = data["epoch"], data["solution"]
    return Decision(
        Epoch(datetime.fromisoformat(epoch["origin"]), epoch["version"], epoch["horizon"]),
        data["reference_id"],
        data["input_id"],
        data["policy"],
        Solution(
            tuple(solution["allocation"]),
            solution["adjustment"],
            Fraction(*map(int, solution["served"])),
            Fraction(*map(int, solution["objective"])),
            solution["status"],
        ),
        data["wall_seconds"],
    )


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
        self.json_encoding = self.configuration.get("json_encoding", "plain")
        self.parquet_compression = self.configuration.get("parquet_compression", "snappy")
        if self.json_encoding not in ("plain", "gzip") or self.parquet_compression not in (
            "snappy",
            "zstd",
        ):
            raise ValueError("Unsupported lossless publication encoding")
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
        allocations = list(allocation_rows(decisions))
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
            pa.Table.from_pylist(allocations, schema=schema),
            directory / "allocations.parquet",
            compression=self.parquet_compression,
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
            compression=self.parquet_compression,
        )
        for name, value in (("evaluation", evaluation), ("ledger", ledger)):
            if self.json_encoding == "gzip":
                content = (
                    json.dumps(encoded(value), sort_keys=True, indent=2, allow_nan=False) + "\n"
                ).encode("utf-8")
                with (directory / (name + ".json.gz")).open("xb") as stream:
                    stream.write(gzip.compress(content, compresslevel=6, mtime=0))
            else:
                write_json(directory / (name + ".json"), value)
        write_json(
            marker,
            {
                "input_id": expected,
                "decisions": ids,
                "rows": len(allocations),
                **({"json_encoding": "gzip"} if self.json_encoding == "gzip" else {}),
                "files": {p.name: file_digest(p) for p in directory.iterdir()},
            },
        )
        return True

    @staticmethod
    def _verify_partition(directory):
        marker = json.loads((directory / "partition.json").read_text())
        encoding = marker.get("json_encoding", "plain")
        if encoding not in ("plain", "gzip"):
            raise ValueError("Unsupported metadata encoding")
        suffix = ".json.gz" if encoding == "gzip" else ".json"
        required = {
            "allocations.parquet",
            "epochs.parquet",
            "evaluation" + suffix,
            "ledger" + suffix,
        }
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
                "schema": "phase07-publication-v2"
                if self.json_encoding == "gzip"
                else "phase07-publication-v1",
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
        manifest["schema"] not in ("phase07-publication-v1", "phase07-publication-v2")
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
        decision = restore_decision(data)
        if decision.id != row["decision_id"]:
            raise ValueError("Lossless decision identity mismatch")
        decisions.append(decision)
    if [d.id for d in decisions] != marker["decisions"]:
        raise ValueError("Partition decision membership mismatch")
    stored = pq.read_table(directory / "allocations.parquet").to_pylist()
    expected = list(allocation_rows(decisions))
    if stored != expected or len(stored) != marker["rows"]:
        raise ValueError("Allocation/epoch readback mismatch")
    return tuple(decisions)
