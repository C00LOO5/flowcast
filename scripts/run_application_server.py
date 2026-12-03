"""Verification harness: real loopback Uvicorn, controlled stop file, native worker RSS.

No additional HTTP endpoint. The supported application is flowcast_app.http:create_app.
"""

import argparse
import json
import logging
import os
import threading
from pathlib import Path

import uvicorn
from flowcast_app.http import create_app

from flowcast.forecasting.resources import memory_snapshot


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    app = create_app()
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=args.port, workers=1, log_level="warning")
    )
    stop = threading.Event()
    measurements = []
    cache_sizes = []

    def sample():
        while not stop.wait(0.05):
            measurements.append(memory_snapshot())
            state = getattr(app.state, "services", None)
            if state is not None:
                cache_sizes.append(len(state.registry.cache))

    def shutdown():
        while not stop.wait(0.1):
            if args.report.with_suffix(".stop").read_text() == "stop":
                server.should_exit = True
                return

    watcher = threading.Thread(target=sample, daemon=True)
    watcher.start()
    threading.Thread(target=shutdown, daemon=True).start()
    try:
        server.run()
    finally:
        stop.set()
        watcher.join()
        s = getattr(app.state, "services", None)
        report = {
            "worker_pid": os.getpid(),
            "memory": memory_snapshot(),
            "sampling_seconds": 0.05,
            "rss_samples": len(measurements),
            "sampled_max_cached_bundles": max(cache_sizes, default=0),
            "sampled_peak_rss_bytes": max(
                (m.get("rss_bytes", m["peak_rss_bytes"]) for m in measurements), default=0
            ),
            "cache": (
                {
                    "hits": s.registry.hits,
                    "misses": s.registry.misses,
                    "maximum_bundles": s.settings.cache_bundles,
                }
                if s
                else None
            ),
            "sampled_peak_spill_bytes": s.resources.peak_spill_bytes if s else None,
            "shutdown": "graceful should_exit via harness stop file",
        }
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
