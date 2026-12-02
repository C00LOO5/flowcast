"""Bounded subprocess execution with observed memory/time controls and retained logs."""

import json
import os
import subprocess
from pathlib import Path
from time import perf_counter, sleep


def system_memory():
    if os.name == "nt":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong)
                for name in (
                    "total",
                    "available",
                    "page_total",
                    "page_available",
                    "virtual_total",
                    "virtual_available",
                    "extended",
                )
            ]

        status = Status()
        status.length = ctypes.sizeof(status)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise OSError("Cannot measure available system memory")
        return status.available
    lines = Path("/proc/meminfo").read_text().splitlines()
    return int(next(v for v in lines if v.startswith("MemAvailable:")).split()[1]) * 1024


def process_rss(pid):
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                (name, ctypes.c_size_t)
                for name in (
                    "peak",
                    "rss",
                    "paged_peak",
                    "paged",
                    "nonpaged_peak",
                    "nonpaged",
                    "pagefile",
                    "pagefile_peak",
                    "private",
                )
            ]

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        handle = kernel.OpenProcess(0x410, False, pid)
        if not handle:
            return 0
        try:
            counters = Counters()
            counters.cb = ctypes.sizeof(counters)
            query = ctypes.WinDLL("psapi").GetProcessMemoryInfo
            query.argtypes = [ctypes.c_void_p, ctypes.POINTER(Counters), wintypes.DWORD]
            if not query(handle, ctypes.byref(counters), counters.cb):
                return 0
            return counters.rss
        finally:
            kernel.CloseHandle(handle)
    try:
        line = next(
            v
            for v in Path(f"/proc/{pid}/status").read_text().splitlines()
            if v.startswith("VmRSS:")
        )
        return int(line.split()[1]) * 1024
    except (OSError, StopIteration):
        return 0


def run_bounded(
    command,
    evidence,
    *,
    seconds=600,
    rss_limit=8 * 1024**3,
    minimum_available=4 * 1024**3,
    require_worker_pid=False,
):
    evidence = Path(evidence)
    evidence.mkdir(parents=True, exist_ok=False)
    available = system_memory()
    if available < minimum_available:
        (evidence / "preflight.json").write_text(
            json.dumps(
                {
                    "status": "blocked_preflight",
                    "available_system_bytes": available,
                    "required_available_bytes": minimum_available,
                    "experimental_training_calls": 0,
                    "reason": "Training subprocess not started",
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        raise RuntimeError("Insufficient system memory headroom; training not started")
    started = perf_counter()
    peak = 0
    status = "completed"
    env = {
        **os.environ,
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "MKL_NUM_THREADS": "4",
        "NUMEXPR_NUM_THREADS": "4",
    }
    options = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    with (evidence / "stdout.log").open("wb") as stream:
        process = subprocess.Popen(
            command,
            stdout=stream,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            env=env,
            **options,
        )
        while process.poll() is None:
            worker_path = evidence / "worker-pid.json"
            worker = json.loads(worker_path.read_text())["pid"] if worker_path.exists() else None
            peak = max(peak, process_rss(worker if worker is not None else process.pid))
            if (
                perf_counter() - started > seconds
                or peak > rss_limit
                or (require_worker_pid and worker is None and perf_counter() - started > 10)
            ):
                status = "interrupted_resource_limit"
                if worker is not None and worker != process.pid:
                    import signal

                    os.kill(worker, signal.SIGTERM)
                if process.poll() is None:
                    process.terminate()
                process.wait(timeout=10)
                break
            sleep(0.1)
    code = process.wait()
    if code != 0 and status == "completed":
        status = "failed"
    report = {
        "status": status,
        "exit_code": code,
        "wall_seconds": perf_counter() - started,
        "sampled_peak_rss_bytes": peak,
        "pid_method": "Worker self-reported PID when available; launcher PID otherwise",
        "available_system_bytes_before": available,
        "sampling_seconds": 0.1,
        "time_limit_seconds": seconds,
        "rss_limit_bytes": rss_limit,
        "limitation": "Sampled RSS may miss transient peaks; child reports native lifetime peak",
    }
    (evidence / "supervisor.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
