"""Bounded admission and per-operation workspace-controlled DuckDB resources."""

import threading
from contextlib import contextmanager
from tempfile import TemporaryDirectory

import duckdb

from flowcast_app.config import safe_path
from flowcast_app.errors import AppError


class Resources:
    def __init__(self, settings):
        self.settings = settings
        self.lock = threading.Lock()
        self.readers, self.inference = 0, False
        self.peak_spill_bytes = 0

    @contextmanager
    def admit(self, heavy=False):
        with self.lock:
            if (
                self.inference
                or (heavy and self.readers)
                or (not heavy and self.readers >= self.settings.read_concurrency)
            ):
                raise AppError(429, "capacity_exceeded", "Local service is busy.")
            if heavy:
                self.inference = True
            else:
                self.readers += 1
        try:
            yield
        finally:
            with self.lock:
                if heavy:
                    self.inference = False
                else:
                    self.readers -= 1

    @contextmanager
    def connection(self):
        root = safe_path(self.settings.workspace, self.settings.temp_relative)
        root.mkdir(parents=True, exist_ok=True)
        size = sum(p.stat().st_size for p in root.rglob("*") if p.is_file() and not p.is_symlink())
        if size >= self.settings.spill_bytes:
            raise AppError(503, "resource_limit_exceeded", "Temporary storage limit reached.")
        with TemporaryDirectory(prefix="query-", dir=root) as temporary:
            with duckdb.connect(
                config={
                    "memory_limit": self.settings.memory_limit,
                    "threads": str(self.settings.sql_threads),
                    "temp_directory": temporary,
                    "max_temp_directory_size": str(self.settings.spill_bytes - size) + "B",
                }
            ) as con:
                con.execute("SET TimeZone='UTC'")
                stop, exceeded = threading.Event(), threading.Event()

                def monitor():
                    while not stop.wait(0.05):
                        used = 0
                        for path in root.rglob("*"):
                            try:
                                if path.is_file() and not path.is_symlink():
                                    used += path.stat().st_size
                            except FileNotFoundError:
                                continue
                        self.peak_spill_bytes = max(self.peak_spill_bytes, used)
                        if used > self.settings.spill_bytes:
                            exceeded.set()
                            con.interrupt()

                watcher = threading.Thread(target=monitor, daemon=True)
                watcher.start()
                try:
                    yield con
                finally:
                    stop.set()
                    watcher.join()
                    if exceeded.is_set():
                        raise AppError(
                            503, "resource_limit_exceeded", "Temporary storage limit exceeded."
                        )
