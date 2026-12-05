"""Bounded stdlib diagnostics; counters describe memory, not proof of a leak."""

import ctypes
import gc
import json
import os
import sqlite3
import threading
import tracemalloc
from ctypes import wintypes
from datetime import UTC, datetime
from pathlib import Path


class Memory(ctypes.Structure):
    _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
        (n, ctypes.c_ulonglong)
        for n in (
            "total",
            "available",
            "page_total",
            "page_available",
            "virtual_total",
            "virtual_available",
            "extended",
        )
    ]


class Performance(ctypes.Structure):
    _fields_ = (
        [("cb", wintypes.DWORD)]
        + [
            (n, ctypes.c_size_t)
            for n in (
                "commit_total",
                "commit_limit",
                "commit_peak",
                "physical_total",
                "physical_available",
                "system_cache",
                "kernel_total",
                "kernel_paged",
                "kernel_nonpaged",
                "page_size",
            )
        ]
        + [(n, wintypes.DWORD) for n in ("handles", "processes", "threads")]
    )


class ProcessMemory(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
        (n, ctypes.c_size_t)
        for n in (
            "peak_rss",
            "rss",
            "peak_paged",
            "paged",
            "peak_nonpaged",
            "nonpaged",
            "pagefile",
            "peak_pagefile",
            "private_commit",
        )
    ]


class Entry(ctypes.Structure):
    _fields_ = [
        ("size", wintypes.DWORD),
        ("usage", wintypes.DWORD),
        ("pid", wintypes.DWORD),
        ("heap", ctypes.c_size_t),
        ("module", wintypes.DWORD),
        ("threads", wintypes.DWORD),
        ("parent", wintypes.DWORD),
        ("priority", wintypes.LONG),
        ("flags", wintypes.DWORD),
        ("exe", wintypes.WCHAR * 260),
    ]


if os.name == "nt":
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
    kernel.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
    psapi.GetProcessMemoryInfo.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(ProcessMemory),
        wintypes.DWORD,
    ]


def native():
    if os.name != "nt":
        from flowcast.forecasting.resources import memory_snapshot

        return {
            "platform": os.name,
            "native": memory_snapshot(),
            "private_and_tree": "not measured by this Windows diagnostic",
        }
    memory = Memory()
    memory.length = ctypes.sizeof(memory)
    perf = Performance()
    perf.cb = ctypes.sizeof(perf)
    if not kernel.GlobalMemoryStatusEx(ctypes.byref(memory)) or not psapi.GetPerformanceInfo(
        ctypes.byref(perf), perf.cb
    ):
        raise OSError(ctypes.get_last_error(), "Memory diagnostic query failed")

    def process(handle):
        counter = ProcessMemory()
        counter.cb = ctypes.sizeof(counter)
        if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(counter), counter.cb):
            return None
        return {k: getattr(counter, k) for k in ("rss", "peak_rss", "private_commit")}

    own = process(kernel.GetCurrentProcess())
    children = []
    handle = kernel.CreateToolhelp32Snapshot(2, 0)
    if handle and handle != ctypes.c_void_p(-1).value:
        try:
            entry = Entry()
            entry.size = ctypes.sizeof(entry)
            parents = {}
            images = {}
            ok = kernel.Process32FirstW(handle, ctypes.byref(entry))
            while ok:
                parents[entry.pid] = entry.parent
                images[entry.pid] = entry.exe
                ok = kernel.Process32NextW(handle, ctypes.byref(entry))
            tree = {os.getpid()}
            while True:
                expanded = tree | {pid for pid, parent in parents.items() if parent in tree}
                if expanded == tree:
                    break
                tree = expanded
            for pid in sorted(tree - {os.getpid()}):
                child = kernel.OpenProcess(0x410, False, pid)
                try:
                    children.append(
                        {
                            "pid": pid,
                            "image": images[pid],
                            "memory": process(child) if child else None,
                        }
                    )
                finally:
                    if child:
                        kernel.CloseHandle(child)
        finally:
            kernel.CloseHandle(handle)
    return {
        "method": "Windows GetProcessMemoryInfo/GetPerformanceInfo/Toolhelp snapshot",
        "pid": os.getpid(),
        "process": own,
        "children": children,
        "tree_rss_sum": own["rss"] + sum(x["memory"]["rss"] for x in children if x["memory"]),
        "tree_private_sum": own["private_commit"]
        + sum(x["memory"]["private_commit"] for x in children if x["memory"]),
        "tree_caveat": "worker plus descendants only; summed RSS may double-count shared pages",
        "available": memory.available,
        "physical_total": memory.total,
        "system_commit": perf.commit_total * perf.page_size,
        "commit_limit": perf.commit_limit * perf.page_size,
        "system_cache_counter": perf.system_cache * perf.page_size,
        "cache_caveat": "system counter, not a FlowCast-specific filesystem allocation",
    }


class Diagnostics:
    def __init__(self, path):
        self.path = Path(path)
        self.stream = self.path.open("x", encoding="utf-8")
        self.store_path = None
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.records = 0
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.thread.start()

    def record(self, label):
        with self.lock:
            row = {"actual_utc": datetime.now(UTC).isoformat(), "label": label, **native()}
            row["python_traced_current_peak"] = (
                list(tracemalloc.get_traced_memory()) if tracemalloc.is_tracing() else None
            )
            row["python_gc_generation_counts"] = gc.get_count()
            if self.store_path is not None:
                db = sqlite3.connect(self.store_path.as_uri() + "?mode=ro", uri=True, timeout=1)
                try:
                    row["state_clock_phase"] = list(
                        db.execute("SELECT state,clock,phase FROM state").fetchone()
                    )
                    row["observer_sqlite_cache_size_setting"] = db.execute(
                        "PRAGMA cache_size"
                    ).fetchone()[0]
                    row["sqlite_caveat"] = (
                        "Observer connection setting, not a worker-cache measurement"
                    )
                finally:
                    db.close()
            self.stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            self.stream.flush()
            self.records += 1

    def watch(self):
        while not self.stop.is_set() and self.records < 10000:
            try:
                self.record("sample")
            except (OSError, sqlite3.Error) as exc:
                with self.lock:
                    self.stream.write(json.dumps({"diagnostic_error": str(exc)}) + "\n")
                    self.stream.flush()
            self.stop.wait(2)

    def close(self):
        self.stop.set()
        self.thread.join()
        self.stream.close()
