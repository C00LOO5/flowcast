"""Shared headless/application operational runner, stopped at Checkpoint B scope."""

import json
from time import perf_counter
from uuid import uuid4

import numpy as np

from flowcast_app.errors import AppError
from flowcast_app.operations import evaluation, forecasting
from flowcast_app.operations.events import (
    DAY,
    HOUR,
    Clock,
    Delivery,
    Sources,
    deliveries,
    digest,
    stamp,
)
from flowcast_app.operations.resources import Budgets, log_boundary
from flowcast_app.operations.state import transaction


class Runner:
    def __init__(self, services):
        self.services = services
        self.host = services.operations_workspace
        self.sources = Sources(services.observations)
        self.engine = forecasting.FrozenForecasts(services)
        self.budgets = Budgets(
            self.host.root,
            services.settings.workspace / services.settings.temp_relative,
            services.settings.workspace,
        )

    def anchors(self, config):
        catalog = self.services.catalog
        required = [
            "reference",
            "observations-2025",
            "observations-q1-2026",
            "freeze",
            "statistics-" + config.version,
        ]
        required += [f"{config.version}-ML03-h{h:02}" for h in config.horizons]
        if config.uncertainty:
            required += [f"{config.version}-U01-q{q}" for q in (10, 50, 90)]
        for key in required:
            catalog.verify(key)
        self.services.registry.freeze()
        return {key: catalog.entries[key].sha256 for key in required} | {
            "catalog": catalog.identity
        }

    def create(self, config):
        self.budgets.check(resume=True)
        expected = (672 + (config.end - config.start) // HOUR) * 263
        predictions = (
            (config.end - config.start)
            // HOUR
            * 263
            * (2 * len(config.horizons) + int(config.uncertainty))
        )
        if (expected + predictions) * 2048 >= 0.9 * 2 * 1024**3:
            raise RuntimeError("Initial conservative database projection exceeds cap")
        store = self.host.create(config, self.anchors(config))
        forecasting.initialize(store)
        evaluation.initialize(store)
        self.budgets.start()
        try:
            with self.services.resources.admit(heavy=True):
                batch = []
                for o in self.sources.rows(config.start - 672 * HOUR, config.end):
                    bootstrap = o.start < config.start
                    ds = (
                        [
                            Delivery(
                                o,
                                config.start,
                                digest("bootstrap-v1", [config.identity, o.source_id]),
                                o.checksum,
                                True,
                            )
                        ]
                        if bootstrap
                        else deliveries(o, config)
                    )
                    batch.append((o, ds))
                    if len(batch) == 2630:
                        self._prepare(store, batch)
                        batch = []
                self._prepare(store, batch)
            store.change("paused", "initialized")
            return store
        except BaseException:
            store.close()
            self.budgets.close()
            raise

    def _prepare(self, store, batch):
        self.budgets.check(store, len(batch) * 2048)
        with transaction(store.db):
            for o, ds in batch:
                store.prepare(o, ds)

    def scales(self, version):
        path = self.services.catalog.verify("statistics-" + version)
        with np.load(path, allow_pickle=False) as data:
            return data["mase_scales" if "mase_scales" in data else "scales"].copy()

    def backup(self, store, destination):
        destination = destination.resolve()
        if not destination.is_relative_to(self.host.root.resolve()):
            raise ValueError("Backup destination must stay in operational workspace")
        self.budgets.check(store, store.path.stat().st_size)
        return store.backup(destination)

    def restore(self, backup):
        backup = backup.resolve()
        if not backup.is_relative_to(self.host.root.resolve()):
            raise ValueError("Restore source must stay in operational workspace")
        self.budgets.check(projected=backup.stat().st_size)
        store = self.host.restore(backup)
        if json.loads(store.info()["anchors"]) != self.anchors(store.config):
            store.change("failed", "restore_anchor_mismatch")
            store.close()
            raise ValueError("Restored scientific anchors changed")
        return store

    def run(self, store, speed=0, step=False, fault=lambda stage: None):
        if json.loads(store.info()["anchors"]) != self.anchors(store.config):
            raise ValueError("Run scientific anchors changed")
        self.host.activate(store.info()["run"])
        self.budgets.check(store, resume=True)
        if store.info()["state"] == "paused":
            store.command(uuid4().hex, store.info()["revision"], "step" if step else "resume")
        if store.info()["state"] != "running":
            raise ValueError("Run is not resumable")
        scales = self.scales(store.config.version)
        clock = Clock(speed)
        started = perf_counter()
        initial_clock = store.info()["clock"]
        self.budgets.start()
        cfg = store.config
        try:
            while store.info()["state"] == "running":
                info = store.info()
                current = info["clock"]
                if info["phase"] == 7:
                    if current >= cfg.end + 7 * DAY:
                        store.change("completed")
                        break
                    next_arrival = store.db.execute(
                        "SELECT min(arrival) FROM schedule WHERE processed=0 AND arrival>?",
                        [current],
                    ).fetchone()[0]
                    future = [(current // HOUR + 1) * HOUR, cfg.end + 7 * DAY]
                    if next_arrival is not None:
                        future.append(next_arrival)
                    current = min(future)
                    store.checkpoint(current, 0)
                if not clock.advance(current, lambda: store.info()["state"] != "running"):
                    break
                self.budgets.check(store, 2630 * 2048)
                if store.info()["phase"] < 1:
                    fault("before_ingestion")
                    with self.services.resources.admit(heavy=True):
                        store.receive(current)
                    fault("after_ingestion")
                    store.checkpoint(current, 1)
                if store.info()["phase"] < 3:
                    with self.services.resources.admit(heavy=True):
                        evaluation.match(store, current)
                    store.checkpoint(current, 3)
                if store.info()["phase"] < 5:
                    if cfg.start <= current < cfg.end and current % HOUR == 0:
                        with self.services.resources.admit(heavy=True):
                            sid, panel = forecasting.seal(
                                store, current - HOUR, self.engine.geography
                            )
                            forecasting.execute(store, self.engine, sid, panel, fault)
                    store.checkpoint(current, 5)
                if store.info()["phase"] < 6:
                    # Checkpoint B persists delayed-evaluation windows only. No detector/alerts.
                    if current % DAY == 0 or current == cfg.end or current == cfg.end + 7 * DAY:
                        end = min(current, cfg.end)
                        if end > cfg.start:
                            with self.services.resources.admit(heavy=True):
                                evaluation.window(
                                    store, max(cfg.start, end - 7 * DAY), end, current, scales
                                )
                        for row in store.db.execute(
                            "SELECT DISTINCT start,end FROM windows WHERE final=0"
                        ).fetchall():
                            with self.services.resources.admit(heavy=True):
                                evaluation.window(store, row["start"], row["end"], current, scales)
                    store.checkpoint(current, 6)
                log_boundary(store, {"clock": stamp(current), "phase": 7, "state": "running"})
                store.checkpoint(current, 7)
                if step:
                    store.change("paused", "step")
                state = store.info()["state"]
                if state in ("pausing", "stopping"):
                    store.change("paused" if state == "pausing" else "stopped", "control")
            terminal_control = store.info()["state"]
            if terminal_control in ("pausing", "stopping"):
                store.change("paused" if terminal_control == "pausing" else "stopped", "control")
            elapsed = perf_counter() - started
            return {
                "state": store.info()["state"],
                "wall_seconds": elapsed,
                "requested_speed": speed,
                "segment_start_clock": initial_clock,
                "segment_end_clock": store.info()["clock"],
                "achieved_virtual_seconds_per_wall_second": (store.info()["clock"] - initial_clock)
                / 1_000_000
                / elapsed,
            }
        except RuntimeError as exc:
            store.change("paused", str(exc))
            raise
        except AppError as exc:
            store.change(
                "paused"
                if exc.status == 429 or exc.code == "resource_limit_exceeded"
                else "failed",
                exc.code,
            )
            raise
        except ValueError:
            store.change("failed", "integrity_or_contract_failure")
            raise
        finally:
            self.measurements = self.budgets.close()
            registry = getattr(self.services, "registry", None)
            if registry is not None:
                self.measurements["model_cache"] = {
                    "resident": len(registry.cache),
                    "identities": list(registry.cache),
                    "hits": registry.hits,
                    "misses": registry.misses,
                    "limit": self.services.settings.cache_bundles,
                }
