"""Shared headless/application operational runner with durable monitoring."""

import json
from dataclasses import asdict
from time import perf_counter
from uuid import uuid4

import numpy as np

from flowcast_app.errors import AppError
from flowcast_app.forecast import now
from flowcast_app.operations import (
    alerts,
    evaluation,
    experiment_policy,
    forecasting,
    health,
    scopes,
)
from flowcast_app.operations.codec import pack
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
from flowcast_app.operations.limits import persisted, projection, selected
from flowcast_app.operations.monitoring import Monitor
from flowcast_app.operations.monitoring import initialize as initialize_monitoring
from flowcast_app.operations.resources import Budgets, log_boundary
from flowcast_app.operations.state import transaction


class Runner:
    def __init__(self, services):
        self.services = services
        self.host = services.operations_workspace
        self.sources = Sources(services.observations)
        self.engine = forecasting.FrozenForecasts(services)
        self.monitor = Monitor(services)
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
        reference = self.monitor.reference(config.version)
        return {key: catalog.entries[key].sha256 for key in required} | {
            "catalog": catalog.identity,
            "operational_reference": reference["identity"] if reference else "unavailable",
        }

    def expected_anchors(self, store):
        anchors = self.anchors(store.config)
        case = experiment_policy.load(store)
        return anchors | {"event_policy": case.identity} if case else anchors

    def create(self, config, *, case=None):
        if case is not None and config != case.config:
            raise ValueError("Protocol030 case configuration mismatch")
        if isinstance(self.budgets, Budgets):
            self.budgets.storage = case.storage if case else selected(config)
        self.budgets.check(resume=True, admission=True)
        estimated = projection(config)
        cap = (
            case.storage.database
            if case
            else selected(config).database
            if isinstance(self.budgets, Budgets)
            else 2 * 1024**3
        )
        if estimated["twofold_database_bytes"] >= 0.9 * cap:
            raise RuntimeError("Initial conservative database projection exceeds cap")
        self.budgets.check(
            projected=estimated["twofold_database_bytes"]
            + 2 * estimated["export_and_logs_allowance_bytes"]
        )
        anchors = self.anchors(config)
        if case:
            anchors |= {"event_policy": case.identity}
        store = self.host.create(config, anchors)
        if case:
            case.install(store)
        forecasting.initialize(store)
        evaluation.initialize(store)
        initialize_monitoring(store)
        health.initialize(store)
        reference = (
            self.monitor.reference(config.version) if getattr(self, "monitor", None) else None
        )
        store.db.execute(
            "CREATE TABLE monitor_protocol(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)"
        )
        store.db.execute(
            "INSERT INTO monitor_protocol VALUES(1,?)",
            [
                json.dumps(
                    {
                        "reference": reference["identity"] if reference else None,
                        "feature_activation": reference["feature_activation"]
                        if reference
                        else None,
                        "prediction_activation": reference["prediction_activation"]
                        if reference
                        else None,
                        "cohorts": {k: len(v) for k, v in reference["cohorts"].items()}
                        if reference
                        else {},
                        "reason": None if reference else "reference_unavailable",
                    },
                    sort_keys=True,
                )
            ],
        )
        store.db.execute(
            "CREATE TABLE storage_policy(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)"
        )
        store.db.execute(
            "INSERT INTO storage_policy VALUES(1,?)",
            [
                json.dumps(
                    {
                        "limits": asdict(case.storage if case else selected(config)),
                        "projection": estimated,
                    },
                    sort_keys=True,
                )
            ],
        )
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
                        else case.deliveries(o)
                        if case
                        else deliveries(o, config)
                    )
                    batch.append((o, ds))
                    if len(batch) == 2630:
                        self._prepare(store, batch)
                        batch = []
                self._prepare(store, batch)
            store.change("paused", "initialized")
            return store
        except BaseException as exc:
            self.measurements = self.budgets.close()
            self.failed_creation = {
                "run": store.info()["run"],
                "actual_at_utc": now(),
                "state": "failed",
                "reason": "initialization_incomplete",
                "error_type": type(exc).__name__,
                "resources": self.measurements,
                "prepared_rows": store.db.execute("SELECT count(*) FROM expected").fetchone()[0],
                "resumable": False,
            }
            try:
                store.change("failed", "initialization_incomplete")
                (store.path.parent / "initialization-failure.json").write_text(
                    json.dumps(self.failed_creation, sort_keys=True, allow_nan=False),
                    encoding="utf-8",
                )
            finally:
                store.close()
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
        self.configure_storage(store, forecasting=False)
        self.budgets.check(store, store.path.stat().st_size)
        return store.backup(destination)

    def restore(self, backup):
        backup = backup.resolve()
        if not backup.is_relative_to(self.host.root.resolve()):
            raise ValueError("Restore source must stay in operational workspace")
        if isinstance(self.budgets, Budgets):
            from flowcast_app.operations.events import Configuration

            manifest = json.loads(backup.with_suffix(".json").read_text(encoding="utf-8"))
            cfg = json.loads(manifest["parent"]["config"])
            cfg["horizons"] = tuple(cfg["horizons"])
            self.budgets.storage = selected(Configuration(**cfg))
        self.budgets.check(projected=backup.stat().st_size, resume=True, admission=True)
        store = self.host.restore(backup)
        if json.loads(store.info()["anchors"]) != self.expected_anchors(store):
            store.change("failed", "restore_anchor_mismatch")
            store.close()
            raise ValueError("Restored scientific anchors changed")
        return store

    def configure_storage(self, store, forecasting=True):
        if isinstance(self.budgets, Budgets):
            self.budgets.storage = persisted(store.db)
            estimate = scopes.estimate(store) if forecasting else None
            if (
                forecasting
                and estimate["twofold_database_bytes"] >= 0.9 * self.budgets.storage.database
            ):
                raise RuntimeError("Stored ceiling requires explicit storage readmission")
            if forecasting and estimate.get("scope_identity"):
                allocated = sum(
                    p.stat().st_size
                    for p in (store.path, store.path.with_name(store.path.name + "-wal"))
                    if p.exists()
                )
                self.budgets.check(
                    projected=max(0, estimate["twofold_database_bytes"] - allocated)
                    + 2 * estimate["export_and_logs_allowance_bytes"],
                    resume=True,
                    admission=True,
                )

    def run(self, store, speed=0, step=False, fault=lambda stage: None, stop=lambda: False):
        if store.read_only:
            raise ValueError("Accepted legacy evidence is read-only")
        initialize_monitoring(store)
        health.initialize(store)
        self.configure_storage(store)
        if store.db.execute("SELECT 1 FROM blockers LIMIT 1").fetchone():
            raise ValueError("Integrity block requires verified restore, not acknowledgement")
        if json.loads(store.info()["anchors"]) != self.expected_anchors(store):
            raise ValueError("Run scientific anchors changed")
        self.host.activate(store.info()["run"])
        self.budgets.check(store, resume=True)
        if store.db.execute("SELECT 1 FROM conditions WHERE key='resource'").fetchone():
            alerts.observe(
                store,
                "resource",
                "resource",
                store.info()["clock"],
                0,
                "explicit healthy resume",
                verified_recovery=True,
            )
        if store.info()["state"] == "paused":
            store.command(uuid4().hex, store.info()["revision"], "step" if step else "resume")
        if store.info()["state"] != "running":
            raise ValueError("Run is not resumable")
        scales = self.scales(store.config.version)
        clock = Clock(speed)
        started = perf_counter()
        initial_clock = store.info()["clock"]
        self.budgets.start()
        heartbeat = health.Heartbeat(store, self.budgets, self.services, speed)
        cfg = store.config
        scope = scopes.load(store)
        segment = uuid4().hex
        store.db.execute(
            "INSERT INTO segments VALUES(?,?,NULL,?,?,?,NULL)",
            [segment, now(), initial_clock, speed, "running"],
        )
        cache_start = (
            (self.services.registry.hits, self.services.registry.misses)
            if hasattr(self.services, "registry")
            else (0, 0)
        )
        try:
            heartbeat.start()
            while store.info()["state"] == "running":
                if stop():
                    store.change("paused", "host_shutdown")
                    break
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
                if not clock.advance(current, lambda: store.info()["state"] != "running" or stop()):
                    if stop():
                        store.change("paused", "host_shutdown")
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
                if scope and current == scope["hard_stop"]:
                    scopes.finalize(self, store, scope, scales)
                    break
                if store.info()["phase"] < 5:
                    if cfg.start <= current < cfg.end and current % HOUR == 0:
                        with self.services.resources.admit(heavy=True):
                            sid, panel = forecasting.seal(
                                store, current - HOUR, self.engine.geography
                            )
                            if getattr(self, "monitor", None):
                                self.monitor.capture(store, current - HOUR, panel, sid)
                            forecasting.execute(store, self.engine, sid, panel, fault)
                    store.checkpoint(current, 5)
                if store.info()["phase"] < 6:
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
                        if getattr(self, "monitor", None):
                            with self.services.resources.admit(heavy=True):
                                self.monitor.evaluate(
                                    store,
                                    end,
                                    current,
                                    primary=current % DAY == 0 and current <= cfg.end,
                                )
                                old_ends = [
                                    r[0]
                                    for r in store.db.execute(
                                        (
                                            "SELECT DISTINCT end FROM monitor_evidence WHERE "
                                            "final=0 AND end!=?"
                                        ),
                                        [end],
                                    )
                                ]
                                for old_end in old_ends:
                                    self.monitor.evaluate(store, old_end, current, primary=False)
                    health.boundary(store, current)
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
            alerts.observe(store, "resource", "resource", store.info()["clock"], 2, str(exc)[:500])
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
            store.db.execute(
                "INSERT OR REPLACE INTO blockers VALUES('integrity','verified restore required')"
            )
            alerts.observe(
                store,
                "integrity",
                "integrity",
                store.info()["clock"],
                2,
                "integrity_or_contract_failure",
            )
            raise
        except Exception as exc:
            store.change("failed", "unexpected_worker_error")
            alerts.observe(
                store, "worker", "inference", store.info()["clock"], 2, type(exc).__name__
            )
            raise
        finally:
            heartbeat.close()
            self.measurements = self.budgets.close()
            registry = getattr(self.services, "registry", None)
            if registry is not None:
                self.measurements["model_cache"] = {
                    "resident": len(registry.cache),
                    "identities": list(registry.cache),
                    "hits": registry.hits,
                    "misses": registry.misses,
                    "limit": self.services.settings.cache_bundles,
                    "segment_hits": registry.hits - cache_start[0],
                    "segment_misses": registry.misses - cache_start[1],
                }
            record = {
                "state": store.info()["state"],
                "end_clock": store.info()["clock"],
                "wall_seconds": perf_counter() - started,
                "resources": self.measurements,
                "memory_scope": "native peak since host start; sampler includes run initialization",
                "reason": store.info()["reason"],
            }
            store.db.execute(
                "UPDATE segments SET ended=?,state=?,result=? WHERE id=?",
                [
                    now(),
                    record["state"],
                    pack(json.dumps(record, sort_keys=True, allow_nan=False)),
                    segment,
                ],
            )
