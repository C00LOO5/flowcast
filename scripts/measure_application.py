"""Checkpoint B real TCP measurements: bounded local workloads, never training."""

import json
import math
import os
import platform
import socket
import statistics
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "data/processed/phase05-backend-verification-v1"
PYTHON = ROOT / "apps/backend/.venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def summary(values):
    ordered = sorted(values)
    return {
        "n": len(values),
        "median_seconds": statistics.median(values),
        "p95_nearest_rank_seconds": ordered[math.ceil(0.95 * len(values)) - 1],
        "maximum_seconds": max(values),
        "samples_seconds": values,
    }


def start(index):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    log = (EVIDENCE / f"server-{index}.log").open("w", encoding="utf-8")
    report = EVIDENCE / f"server-{index}-resources.json"
    report.with_suffix(".stop").write_text("run")
    process = subprocess.Popen(
        [
            str(PYTHON),
            "-u",
            "-B",
            str(ROOT / "scripts/run_application_server.py"),
            "--port",
            str(port),
            "--report",
            str(report),
        ],
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=log,
        text=True,
        cwd=ROOT,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    session = requests.Session()
    session.trust_env = False
    base = f"http://127.0.0.1:{port}"
    began = time.perf_counter()
    while time.perf_counter() - began < 60:
        if process.poll() is not None:
            raise RuntimeError("Native server exited during startup; inspect retained log")
        try:
            response = session.get(base + "/health/ready", timeout=2)
            if response.status_code == 200:
                return process, session, base, log, report, time.perf_counter() - began
        except requests.RequestException:
            pass
        time.sleep(0.1)
    process.terminate()
    process.wait(timeout=10)
    log.close()
    raise RuntimeError("Readiness timeout; inspect retained native log")


def stop(server):
    process, session, _, log, report, _ = server
    report.with_suffix(".stop").write_text("stop")
    process.wait(timeout=30)
    session.close()
    log.close()
    assert process.returncode == 0
    return json.loads(report.read_text())


def measure():
    cold = []
    resources = []
    warm = {}
    failures = []
    first_results = {}
    for i in range(5):
        server = start(i)
        cold.append(server[-1])
        print("cold", i, server[-1], flush=True)
        if i < 4:
            resources.append(stop(server))
    _, session, base, _, _, _ = server
    body = {
        "origin_utc": "2026-01-02T03:00:00Z",
        "model_version": "full-2025",
        "model_ids": ["ML03"],
        "horizons": [1],
        "zones": {"all": True},
    }
    cases = {
        "observations-24h-all": (
            "GET",
            "/api/v1/observations",
            {
                "start_utc": "2026-01-01T05:00:00Z",
                "end_utc": "2026-01-02T05:00:00Z",
                "all_zones": "true",
            },
        ),
        "observations-31d-zone": (
            "GET",
            "/api/v1/observations",
            {"start_utc": "2025-12-01T05:00:00Z", "end_utc": "2026-01-01T05:00:00Z", "zone_id": 1},
        ),
        "replay-24h-all": (
            "GET",
            "/api/v1/replay",
            {
                "evidence_id": "B-2026",
                "origin_start_utc": "2026-01-01T04:00:00Z",
                "origin_end_utc": "2026-01-02T04:00:00Z",
                "model_ids": "ML03",
                "horizons": "1",
                "all_zones": "true",
            },
        ),
        "ML03-h1-all": ("POST", "/api/v1/forecasts", body),
        "ML03-h1-U01-all": ("POST", "/api/v1/forecasts", {**body, "include_uncertainty": True}),
        "ML03-B05-four-horizons": (
            "POST",
            "/api/v1/forecasts",
            {**body, "model_ids": ["ML03", "B05"], "horizons": [1, 3, 6, 24]},
        ),
        "original-ML03-h1-all": (
            "POST",
            "/api/v1/forecasts",
            {
                **body,
                "model_version": "original-2025-jan-aug",
                "origin_utc": "2025-11-03T05:00:00Z",
            },
        ),
        "B02-B06-h1-all": ("POST", "/api/v1/forecasts", {**body, "model_ids": ["B02", "B06"]}),
    }

    def request(method, path, data, client=session):
        return client.request(
            method,
            base + path,
            params=data if method == "GET" else None,
            json=data if method == "POST" else None,
            timeout=60,
        )

    try:
        for name, (method, path, data) in cases.items():
            values = []
            statuses = []
            for n in range(33):
                before = time.perf_counter()
                response = request(method, path, data)
                elapsed = time.perf_counter() - before
                if response.status_code != 200:
                    failures.append(
                        {
                            "case": name,
                            "iteration": n,
                            "status": response.status_code,
                            "seconds": elapsed,
                            "error": response.json(),
                        }
                    )
                    raise RuntimeError("Unexpected benchmark request failure")
                if n >= 3:
                    values.append(elapsed)
                    statuses.append(response.status_code)
                if n == 3:
                    payload = response.json()
                    first_results[name] = {
                        "row_count": payload["meta"]["row_count"],
                        "mode": payload["mode"],
                        "request_id": payload["request_id"],
                    }
            warm[name] = {
                **summary(values),
                "warmups_excluded": 3,
                "statuses": statuses,
                "population": data,
            }
            print(
                name,
                warm[name]["median_seconds"],
                warm[name]["p95_nearest_rank_seconds"],
                flush=True,
            )
        # A long stateful request holds the heavy gate; health must bypass it.
        with ThreadPoolExecutor(max_workers=2) as pool:
            pending = pool.submit(request, *cases["B02-B06-h1-all"])
            time.sleep(0.05)
            t = time.perf_counter()
            live = session.get(base + "/health/live", timeout=5)
            health_seconds = time.perf_counter() - t
            rejected = session.get(base + "/api/v1/zones", timeout=5)
            heavy_status = pending.result().status_code
        concurrency = {
            "heavy_status": heavy_status,
            "health_status": live.status_code,
            "health_seconds": health_seconds,
            "overlapping_read_status": rejected.status_code,
        }
        large = {
            "start_utc": "2026-01-01T05:00:00Z",
            "end_utc": "2026-01-09T03:00:00Z",
            "all_zones": "true",
        }

        def read():
            client = requests.Session()
            client.trust_env = False
            try:
                return request("GET", "/api/v1/observations", large, client).status_code
            finally:
                client.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(read) for _ in range(2)]
            time.sleep(0.05)
            third = session.get(base + "/api/v1/zones", timeout=5)
            concurrency.update(
                {
                    "two_read_statuses": [j.result() for j in jobs],
                    "third_read_status": third.status_code,
                }
            )
        oversized = request(
            "GET", "/api/v1/observations", {**large, "end_utc": "2026-02-01T05:00:00Z"}
        )
        concurrency["oversized_query_status"] = oversized.status_code
        assert live.status_code == 200 and heavy_status == 200 and rejected.status_code == 429
        assert concurrency["two_read_statuses"] == [200, 200] and third.status_code == 429
        assert oversized.status_code == 422
    except Exception as exc:
        failures.append({"exception": type(exc).__name__, "message": str(exc)[:500]})
        raise
    finally:
        resources.append(stop(server))
        report = {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "logical_cpus": os.cpu_count(),
            "python": platform.python_version(),
            "cold": {
                **summary(cold),
                "qualification": (
                    "Five fresh processes; OS file cache uncontrolled/warm. "
                    "Not stable tail evidence."
                ),
            },
            "warm": warm,
            "failures": failures,
            "first_results": first_results,
            "native_process_resources": resources,
            "measurement": (
                "Real loopback TCP; one worker; sequential warm requests, logs enabled; "
                "50ms RSS/spill sampling plus native process lifetime peak."
            ),
        }
        if "concurrency" in locals():
            report["concurrency"] = concurrency
        (EVIDENCE / "performance.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("measurements retained", flush=True)


if __name__ == "__main__":
    measure()
