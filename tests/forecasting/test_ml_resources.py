import json
import os
import sys

import pytest

from flowcast.forecasting.ml_resources import process_rss, run_bounded, system_memory


def test_native_memory_and_bounded_subprocess(tmp_path):
    assert system_memory() > 0
    assert process_rss(os.getpid()) > 0
    assert process_rss(99999999) == 0
    report = run_bounded(
        [sys.executable, "-c", "print('evidence')"],
        tmp_path / "success",
        seconds=10,
        minimum_available=0,
    )
    assert report["status"] == "completed" and report["exit_code"] == 0
    assert "evidence" in (tmp_path / "success/stdout.log").read_text()
    assert json.loads((tmp_path / "success/supervisor.json").read_text())["wall_seconds"] > 0
    code = (
        "import os,json,time; from pathlib import Path; "
        f"p=Path({str(tmp_path / 'worker/worker-pid.json')!r}); "
        "p.write_text(json.dumps({'pid':os.getpid()})); "
        "x=bytearray(20_000_000); time.sleep(.5)"
    )
    worker = run_bounded(
        [sys.executable, "-c", code],
        tmp_path / "worker",
        minimum_available=0,
        require_worker_pid=True,
    )
    assert worker["sampled_peak_rss_bytes"] > 20_000_000
    limited_code = code.replace(
        repr(str(tmp_path / "worker/worker-pid.json")),
        repr(str(tmp_path / "limited/worker-pid.json")),
    )
    limited = run_bounded(
        [sys.executable, "-c", limited_code],
        tmp_path / "limited",
        minimum_available=0,
        rss_limit=15 * 1024**2,
        require_worker_pid=True,
    )
    assert limited["status"] == "interrupted_resource_limit"


def test_resource_and_process_failure_paths(tmp_path):
    with pytest.raises(RuntimeError, match="headroom"):
        run_bounded([sys.executable, "-c", "pass"], tmp_path / "headroom", minimum_available=2**63)
    timeout = run_bounded(
        [sys.executable, "-c", "import time; time.sleep(20)"],
        tmp_path / "timeout",
        seconds=0.1,
        minimum_available=0,
    )
    assert timeout["status"] == "interrupted_resource_limit"
    failed = run_bounded(
        [sys.executable, "-c", "raise SystemExit(2)"], tmp_path / "failed", minimum_available=0
    )
    assert failed["status"] == "failed" and failed["exit_code"] == 2
