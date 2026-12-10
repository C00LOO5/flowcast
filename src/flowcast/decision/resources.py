"""Cooperative unchanged resource guards and existing workspace lock without DB writes."""

import json
import os
import shutil
import threading
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter

from flowcast.decision.artifacts import write_json
from flowcast.forecasting.ml_resources import process_rss, system_memory
from flowcast.forecasting.resources import memory_snapshot

GIB = 1024**3


def size(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction():
        return 0
    if path.is_file():
        return path.stat().st_size
    total = 0
    pending = [path] if path.exists() else []
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                if entry.is_symlink() or getattr(entry, "is_junction", lambda: False)():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    pending.append(entry.path)
                else:
                    total += entry.stat(follow_symlinks=False).st_size
    return total


@contextmanager
def ownership(lock_path):
    """Use exactly the existing host byte lock; never initialize/open an operational DB."""
    with Path(lock_path).open("r+b") as handle:
        handle.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


class Guard:
    def __init__(self, workspace):
        self.workspace = Path(workspace)
        self.started = perf_counter()
        self.minimum_available = 2**64
        self.peak_rss = 0
        self.breach = None
        self.stop = threading.Event()
        self.samples = 0
        self.lock = threading.Lock()
        self.check(admission=True)
        self.thread = threading.Thread(target=self._watch, daemon=True)
        self.thread.start()

    def sample(self):
        with self.lock:
            rss, available = process_rss(os.getpid()), system_memory()
            self.samples += 1
            self.minimum_available = min(self.minimum_available, available)
            self.peak_rss = max(self.peak_rss, rss)
            if available < 3 * GIB or rss > 6 * GIB:
                self.breach = "memory_guard"
            return rss

    def _watch(self):
        while not self.stop.wait(0.1):
            try:
                self.sample()
            except OSError:
                self.breach = "memory_measurement_failed"

    def check(self, *, admission=False, remaining_bytes=0):
        rss = self.sample()
        if admission and rss >= 4 * GIB:
            self.breach = "rss_admission"
        retained = sum(size(p) for p in (self.workspace / "data/processed").glob("phase07*"))
        temporary = sum(size(p) for p in (self.workspace / "data/tmp").glob("phase07*"))
        if (
            retained > GIB
            or temporary > GIB
            or retained + temporary + 2 * remaining_bytes >= 0.9 * 3 * GIB
            or shutil.disk_usage(self.workspace).free < (30 if admission else 20) * GIB
        ):
            self.breach = "storage_guard"
        if perf_counter() - self.started > 300:
            self.breach = "segment_time_limit"
        if self.breach:
            error = RuntimeError(self.breach)
            error.measurements = {
                "rss": rss,
                "minimum_available": self.minimum_available,
                "retained_bytes": retained,
                "temporary_bytes": temporary,
                "free_disk_bytes": shutil.disk_usage(self.workspace).free,
            }
            raise error
        return {"retained_bytes": retained, "temporary_bytes": temporary}

    def close(self):
        self.stop.set()
        self.thread.join()
        self.sample()
        return {
            "pid": os.getpid(),
            "sampled_peak_rss": self.peak_rss,
            "minimum_available": self.minimum_available,
            "samples": self.samples,
            "breach": self.breach,
            "native": memory_snapshot(),
            "segment_seconds": perf_counter() - self.started,
            "sampling_seconds": 0.1,
            "process_tree": "single worker; no child jobs launched",
            "limitation": "Sampling may miss transient peaks; native peak recorded separately",
        }


class Ledger:
    def __init__(self, path):
        self.path = Path(path)

    def records(self):
        return (
            [json.loads(v) for v in self.path.read_text().splitlines()]
            if self.path.exists()
            else []
        )

    @contextmanager
    def call(self, kind, *, limit=None):
        records = self.records()
        if (
            limit is not None
            and sum(r["event"] == "started" and r["kind"] == kind for r in records) >= limit
        ):
            raise RuntimeError("Call budget exhausted; retained calls cannot be hidden")
        if sum(r.get("seconds", 0) for r in records) >= 4 * 3600:
            raise RuntimeError("Cumulative execution allowance exhausted")
        number = sum(r["event"] == "started" for r in records) + 1
        self._append({"event": "started", "id": number, "kind": kind})
        started = perf_counter()
        details = {"status": "completed"}
        try:
            yield details
        except BaseException:
            self._append(
                {
                    "event": "finished",
                    "id": number,
                    "kind": kind,
                    "status": "failed",
                    "seconds": perf_counter() - started,
                }
            )
            raise
        else:
            self._append(
                {
                    "event": "finished",
                    "id": number,
                    "kind": kind,
                    **details,
                    "seconds": perf_counter() - started,
                }
            )

    def _append(self, record):
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())


@contextmanager
def monitored(workspace, evidence):
    guard = Guard(workspace)
    try:
        yield guard
    finally:
        write_json(evidence, guard.close())
