"""Measured cooperative budgets; no native hard-cancellation claims."""

import json
import os
import shutil
import threading
from pathlib import Path

from flowcast.forecasting.ml_resources import process_rss, system_memory
from flowcast.forecasting.resources import memory_snapshot
from flowcast_app.operations.limits import Storage

GIB = 1024**3


def size(root):
    """Fresh logical bytes without repeated path-stat calls for cached directory entries."""
    total = 0
    if not Path(root).exists():
        return total
    pending = [root]
    while pending:
        try:
            entries = os.scandir(pending.pop())
        except OSError:
            # Match os.walk's default behavior for a missing/inaccessible directory.
            continue
        with entries:
            for entry in entries:
                try:
                    if entry.is_symlink():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        if not getattr(entry, "is_junction", lambda: False)():
                            pending.append(entry.path)
                    else:
                        total += entry.stat().st_size
                except FileNotFoundError:
                    pass
    return total


class Budgets:
    def __init__(self, root, spill, workspace=None):
        self.root, self.spill = Path(root), Path(spill)
        self.workspace = Path(workspace) if workspace is not None else None
        self.stop = threading.Event()
        self.peak_rss = 0
        self.minimum_available = None
        self.peak_spill = 0
        self.samples = 0
        self.breach = None
        self.current_spill = 0
        self.thread = None
        self.storage = Storage()
        self.database_path = None
        self.peak_database = self.peak_wal = self.peak_database_wal = 0

    def sample(self):
        rss, available = process_rss(os.getpid()), system_memory()
        if self.database_path is not None:
            sizes = []
            for path in (self.database_path, Path(str(self.database_path) + "-wal")):
                try:
                    sizes.append(path.stat().st_size)
                except FileNotFoundError:
                    sizes.append(0)
            self.peak_database = max(self.peak_database, sizes[0])
            self.peak_wal = max(self.peak_wal, sizes[1])
            self.peak_database_wal = max(self.peak_database_wal, sum(sizes))
        self.peak_rss = max(self.peak_rss, rss)
        self.minimum_available = (
            available if self.minimum_available is None else min(self.minimum_available, available)
        )
        self.current_spill = size(self.spill)
        self.peak_spill = max(self.peak_spill, self.current_spill)
        self.samples += 1
        if rss > 6 * GIB or available < 3 * GIB or self.current_spill > GIB:
            self.breach = "memory_or_spill_limit"
        return rss, available

    def start(self):
        if self.thread is not None and self.thread.is_alive():
            return
        self.stop.clear()
        self.sample()

        def watch():
            while not self.stop.wait(0.1):
                self.sample()

        self.thread = threading.Thread(target=watch, daemon=True)
        self.thread.start()

    def check(self, store=None, projected=0, resume=False, admission=False):
        if store is not None:
            self.database_path = Path(store.path)
        rss, available = self.sample()
        if resume and rss < 4 * GIB and available >= 3 * GIB and self.current_spill <= GIB:
            self.breach = None
        if self.breach or (resume and rss >= 4 * GIB) or available < 3 * GIB:
            raise RuntimeError("Cooperative memory/spill admission failed")
        generated = size(self.root) + size(self.spill)
        if self.workspace is not None:
            for pattern in (
                "data/tmp/phase06b*",
                "data/processed/phase06b*",
                "data/tmp/phase06c*",
                "data/processed/phase06c*",
            ):
                generated += sum(
                    size(p) if p.is_dir() else p.stat().st_size
                    for p in self.workspace.glob(pattern)
                    if not p.is_symlink() and not p.is_junction()
                )
        minimum_free = self.storage.admission_free if admission else self.storage.running_free
        if (
            shutil.disk_usage(self.root).free < minimum_free
            or generated + projected >= 0.9 * self.storage.aggregate
        ):
            raise RuntimeError("Disk/storage admission failed")
        if store:
            db = sum(
                p.stat().st_size for p in [store.path, Path(str(store.path) + "-wal")] if p.exists()
            )
            if db + projected >= 0.9 * self.storage.database:
                raise RuntimeError("Projected database ceiling")

    def close(self):
        self.stop.set()
        if self.thread:
            self.thread.join()
        return {
            "sampled_peak_rss": self.peak_rss,
            "minimum_available": self.minimum_available,
            "sampled_peak_spill": self.peak_spill,
            "sampled_peak_database_bytes": self.peak_database,
            "sampled_peak_wal_bytes": self.peak_wal,
            "sampled_peak_database_wal_bytes": self.peak_database_wal,
            "samples": self.samples,
            "native_memory": memory_snapshot(),
            "breach": self.breach,
            "sampling_seconds": 0.1,
            "limitation": "Sampling may miss transient peaks",
        }


def log_boundary(store, record):
    root = store.path.parent
    files = sorted(root.glob("operation-*.jsonl"))
    if sum(p.stat().st_size for p in files) >= 90 * 1024**2:
        raise RuntimeError("Log budget pause")
    current = files[-1] if files else root / "operation-00.jsonl"
    if current.exists() and current.stat().st_size >= 10 * 1024**2:
        if len(files) >= 10:
            raise RuntimeError("Log segment ceiling")
        current = root / f"operation-{len(files):02}.jsonl"
    with current.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, allow_nan=False) + "\n")
