"""Single-epoch retained-input orchestration and bounded immutable result reads."""

import json
import os
import platform
import subprocess
from collections import OrderedDict
from contextlib import ExitStack, contextmanager
from datetime import timedelta
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

from flowcast.config import PROJECT_ROOT
from flowcast.decision.artifacts import Publication, read_metadata
from flowcast.decision.contracts import Epoch, encoded, identity
from flowcast.decision.inputs import connection, read_forecasts, saved_reference
from flowcast.decision.policies import ALIASES, PRIMARY, SOURCES, allocate
from flowcast.decision.resources import Guard
from flowcast.decision.settings import SCENARIOS
from flowcast.preprocessing.storage import file_digest
from flowcast_app.config import safe_path
from flowcast_app.data import hour
from flowcast_app.decision import decision_sources
from flowcast_app.decision_contracts import DecisionRequest
from flowcast_app.errors import AppError, unavailable
from flowcast_app.forecast import now

PERIODS = {
    "original-2025-jan-aug": ["2025-11-01T04:00:00Z", "2026-01-01T05:00:00Z"],
    "full-2025": ["2026-01-01T05:00:00Z", "2026-04-01T04:00:00Z"],
}
QUALIFICATIONS = [
    "Synthetic capacity units are not taxis; recorded pickups are not latent demand.",
    "Exact planning optimization need not maximize realized utility.",
    "U01 uses uncalibrated marginal quantiles, not simultaneous citywide protection.",
    "P04 and P06 alias one physical allocation. No routes, vehicle movement or causal benefits.",
]


def exact(value):
    value = Fraction(value)
    return {
        "numerator": str(value.numerator),
        "denominator": str(value.denominator),
        "approximate": float(value),
    }


def runtime_identity():
    paths = list((PROJECT_ROOT / "src/flowcast/decision").glob("*.py"))
    paths += list((PROJECT_ROOT / "apps/backend/src/flowcast_app").glob("decision*.py"))
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=PROJECT_ROOT, text=True, timeout=2, creationflags=flags
        ).strip()

    try:
        commit, dirty = git("rev-parse", "HEAD"), bool(git("status", "--porcelain"))
    except (OSError, subprocess.SubprocessError):
        commit, dirty = None, None
    return dict(
        source_commit=commit,
        source_dirty=dirty,
        source_sha256={p.relative_to(PROJECT_ROOT).as_posix(): file_digest(p) for p in paths},
        dependency_lock_sha256={
            name: file_digest(PROJECT_ROOT / name)
            for name in ("uv.lock", "apps/backend/uv.lock", "apps/frontend/package-lock.json")
        },
        package_versions={
            "python": platform.python_version(),
            **{name: version(name) for name in ("duckdb", "numpy", "pyarrow")},
        },
    )


@contextmanager
def admission(services):
    """Share host and heavy admission without writing the operational index."""
    host = services.operations_workspace
    stack = ExitStack()
    with host.lock:
        active = host.db.execute("SELECT run FROM active WHERE id=1").fetchone()[0]
        if active:
            import sqlite3

            path = safe_path(host.root, active + "/run.sqlite")
            db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
            try:
                state = db.execute("SELECT state FROM state WHERE id=1").fetchone()[0]
            finally:
                db.close()
            if state not in ("completed", "stopped", "failed"):
                raise AppError(
                    409, "active_run_conflict", "An operational run owns this workspace."
                )
        stack.enter_context(services.resources.admit(heavy=True))
        host.decision_busy = True
    try:
        yield
    finally:
        with host.lock:
            host.decision_busy = False
            stack.close()


class Decisions:
    def __init__(self, services):
        self.services = services
        self.runtime = runtime_identity()
        self.provenance = OrderedDict()
        self.publications = {
            "development": "data/processed/phase07b-verification-v1/development",
            "dst-control": "data/processed/phase07b-verification-v1/dst",
            **{
                "final-" + group: "data/processed/phase07-final-v4/" + group
                for group in (*SCENARIOS, "S01", "H01")
            },
        }

    def validate(self, body: DecisionRequest):
        if body.catalog_sha256 != self.services.catalog.identity:
            raise AppError(409, "stale_catalog", "Refresh local catalog before submitting.")
        epoch = Epoch(hour(body.origin_utc).to_pydatetime(), body.model_version)
        start, end = map(hour, PERIODS[body.model_version])
        if not start <= epoch.target < end:
            raise AppError(
                409, "retained_epoch_unavailable", "Choose an epoch in the retained period."
            )
        return epoch

    def capabilities(self, token):
        return dict(
            control_token=token,
            catalog_sha256=self.services.catalog.identity,
            policies={p: SOURCES.get(ALIASES.get(p, p), "B01") for p in PRIMARY + ("S01",)},
            aliases=ALIASES,
            scenarios={k: list(v) for k, v in SCENARIOS.items()},
            periods=PERIODS,
            algorithm="phase07-exact-marginal-v1",
            reference_solver_in_application=False,
            qualifications=QUALIFICATIONS,
        )

    def load(self, epoch, policies, con):
        catalog = self.services.catalog
        inputs = decision_sources(catalog, epoch.version, required=[])
        forecasts = {}
        needed = {SOURCES[p] for p in policies if p in SOURCES}
        for name, sources in (
            ("ml", {"ML03"}),
            ("statistical", {"B05"}),
            ("uncertainty", {"U01-q10", "U01-q50", "U01-q90"}),
        ):
            if not needed.intersection(sources):
                continue
            try:
                artifact = decision_sources(catalog, epoch.version, required=[name])[name]
                args = {
                    k: artifact if k == name else None for k in ("ml", "statistical", "uncertainty")
                }
                forecasts.update(read_forecasts(con, epoch, **args))
                inputs[name] = artifact
            except (AppError, ValueError, OSError, KeyError):
                # allocate exposes a controlled per-policy unavailable status; no fallback.
                continue
        return inputs, forecasts

    def compute(self, body):
        epoch = self.validate(body)
        with admission(self.services):
            guard = Guard(self.services.settings.workspace)
            started = perf_counter()
            try:
                result = self._compute(body, epoch)
                guard.check()
                if perf_counter() - started > self.services.settings.operation_budget_seconds:
                    raise AppError(
                        503,
                        "resource_limit_exceeded",
                        "Bounded computation exceeded its time budget.",
                    )
                return result
            except (ValueError, KeyError, OSError) as exc:
                raise unavailable("decision_inputs") from exc
            except RuntimeError as exc:
                raise AppError(
                    503, "resource_limit_exceeded", "Decision resource admission failed."
                ) from exc
            finally:
                measurement = guard.close()
                if measurement.get("breach"):
                    raise AppError(
                        503, "resource_limit_exceeded", "Decision resource guard breached."
                    )

    def _compute(self, body, epoch):
        physical = tuple(dict.fromkeys(ALIASES.get(p, p) for p in body.policy_ids))
        root = self.services.settings.workspace
        with connection(root / "data/tmp/phase07/application") as con:
            inputs, forecasts = self.load(epoch, physical, con)
            reference = saved_reference(inputs["statistics"], epoch.version, body.scenario_id)
            decisions, failures = allocate(reference, epoch, forecasts, physical)
        models = []
        if "ML03" in forecasts:
            models.append(epoch.version + "-ML03-h01")
        if any(s.startswith("U01") for s in forecasts):
            models.extend(epoch.version + "-U01-q" + q for q in ("10", "50", "90"))
        model_sha = {}
        for key in models:
            if key in getattr(self.services.catalog, "entries", {}):
                self.services.catalog.verify(key)
                model_sha[key] = self.services.catalog.entries[key].sha256
        provenance = dict(
            id=identity(
                "decision-api-provenance-v1",
                [reference.id, [d.id for d in decisions.values()], self.runtime],
            ),
            catalog_sha256=self.services.catalog.identity,
            model_version=epoch.version,
            scenario_id=body.scenario_id,
            reference_id=reference.id,
            algorithm="phase07-exact-marginal-v1",
            source_mode="accepted_retained_h1",
            artifact_sha256={k: a.sha256 for k, a in inputs.items()},
            model_sha256=model_sha,
            **self.runtime,
            limitations=QUALIFICATIONS,
        )
        self.provenance[provenance["id"]] = provenance
        while len(self.provenance) > 64:
            self.provenance.popitem(last=False)
        vectors = []
        for policy, d in decisions.items():
            source = forecasts.get(SOURCES.get(policy))
            vectors.append(
                dict(
                    decision_id=d.id,
                    physical_policy_id=policy,
                    logical_policy_ids=[p for p in body.policy_ids if ALIASES.get(p, p) == policy],
                    forecast_source=SOURCES.get(policy, "B01"),
                    input_id=d.input_id,
                    allocation=list(d.solution.allocation),
                    planning_objective=exact(d.solution.objective),
                    planning_served=exact(d.solution.served),
                    adjustment=d.solution.adjustment,
                    adjustment_cost=exact(reference.problem.penalty * d.solution.adjustment),
                    feasible=True,
                    method="static"
                    if policy == "P01"
                    else "constrained_proportional"
                    if policy in ("P02", "P03")
                    else "exact_marginal",
                    status=d.solution.status,
                    runtime_seconds=d.wall_seconds,
                    quantile_metadata=encoded(source.quantile_metadata) if source else [],
                )
            )
        return dict(
            origin_utc=epoch.origin.isoformat(),
            logical_issued_at_utc=epoch.issuance.isoformat(),
            target_start_utc=epoch.target.isoformat(),
            target_end_utc=(epoch.target + timedelta(hours=1)).isoformat(),
            computed_at_utc=now(),
            model_version=epoch.version,
            scenario_id=body.scenario_id,
            capacity=reference.problem.capacity,
            adjustment_budget=reference.problem.budget,
            penalty=exact(reference.problem.penalty),
            zone_ids=list(reference.problem.zones),
            reference_allocation=list(reference.problem.reference),
            decisions=vectors,
            failures={
                p: "required_forecast_unavailable"
                for p in body.policy_ids
                if ALIASES.get(p, p) in failures
            },
            aliases=ALIASES,
            provenance=provenance,
        )

    def publication(self, identifier):
        if identifier not in self.publications:
            raise AppError(404, "experiment_not_found", "Unknown completed experiment.")
        root = safe_path(self.services.settings.workspace, self.publications[identifier])
        if not (root / "manifest.json").is_file():
            raise AppError(404, "experiment_incomplete", "Experiment is unavailable or incomplete.")
        try:
            manifest = json.loads((root / "manifest.json").read_text())
            if (
                manifest["schema"] not in ("phase07-publication-v1", "phase07-publication-v2")
                or file_digest(root / "configuration.json") != manifest["configuration_sha256"]
            ):
                raise ValueError("Invalid completed publication")
            paths = []
            for name, digest in sorted(manifest["partitions"].items()):
                directory = safe_path(root, name)
                if file_digest(directory / "partition.json") != digest:
                    raise ValueError("Partition identity mismatch")
                Publication._verify_partition(directory)
                paths.append(directory)
            configuration = json.loads((root / "configuration.json").read_text())
            return root, manifest, configuration, paths
        except (KeyError, ValueError, OSError) as exc:
            raise unavailable("decision_publication") from exc

    def experiments(self):
        rows = []
        for identifier in self.publications:
            try:
                root, manifest, config, _ = self.publication(identifier)
            except AppError as exc:
                if exc.status == 404:
                    continue
                raise
            rows.append(
                dict(
                    id=identifier,
                    manifest_sha256=file_digest(root / "manifest.json"),
                    configuration_sha256=manifest["configuration_sha256"],
                    completed=True,
                    physical_decisions=manifest["physical_decisions"],
                    aliases=manifest["aliases"],
                    scenario_id=config.get("scenario_id", "D00"),
                    physical_policy_ids=config.get(
                        "physical_policy_ids", [p for p in PRIMARY if p != "P04"]
                    ),
                    noncausal=config.get("noncausal", False),
                    target_start_utc=config.get("start"),
                    target_end_utc=config.get("end"),
                    configuration=config,
                )
            )
        return rows

    def results(self, identifier, query):
        root, _, config, paths = self.publication(identifier)
        manifest_sha = file_digest(root / "manifest.json")
        if config.get("scenario_id", "D00") != query.scenario_id:
            return dict(
                experiment_id=identifier,
                scenario_id=query.scenario_id,
                total_selected_rows=0,
                next_offset=None,
                rows=[],
            )
        policy = ALIASES.get(query.policy_id, query.policy_id)
        zone_count = 1 if query.zone_id else 263
        frames = [str(p / "epochs.parquet") for p in paths]
        with self.services.resources.connection() as con:
            sql = (
                "SELECT decision_id,payload,"
                "json_extract_string(payload,'$.epoch.origin')::TIMESTAMPTZ AS origin,filename "
                "FROM read_parquet(?,filename=true) "
                "WHERE json_extract_string(payload,'$.policy')=? "
                "AND origin>=?::TIMESTAMPTZ AND origin<?::TIMESTAMPTZ"
            )
            args = [frames, policy, query.start_utc, query.end_utc]
            total = (
                con.execute("SELECT count(*) FROM (" + sql + ")", args).fetchone()[0] * zone_count
            )
            if total > 50000:
                raise AppError(422, "selection_too_large", "Selected population exceeds50000 rows.")
            data = con.execute(sql + " ORDER BY origin,decision_id", args).fetchall()
            evaluation_files = con.execute(
                "SELECT DISTINCT filename FROM read_parquet(?,filename=true) "
                "WHERE json_extract_string(payload,'$.epoch.origin')::TIMESTAMPTZ>=?::TIMESTAMPTZ "
                "AND json_extract_string(payload,'$.epoch.origin')::TIMESTAMPTZ<?::TIMESTAMPTZ",
                [frames, query.start_utc, query.end_utc],
            ).fetchall()
        total = len(data) * zone_count
        if total > 50000:
            raise AppError(422, "selection_too_large", "Selected population exceeds50000 rows.")
        evaluations = {}
        # Prelude decisions can be reused by an epoch scored in another partition.
        # Select evaluation partitions by epoch across all policies, not chosen-policy storage.
        for directory in sorted({Path(row[0]).parent for row in evaluation_files}):
            for scheduled in read_metadata(directory, "evaluation").get("scheduled", []):
                evaluations[scheduled["epoch"]] = scheduled
        selected = []
        for ordinal in range(query.offset, min(total, query.offset + query.limit)):
            row, index = divmod(ordinal, zone_count)
            identifier_, payload, _, _ = data[row]
            d = json.loads(payload)
            zone = query.zone_id or index + 1
            scheduled = evaluations.get(d["epoch"]["origin"], {})
            metrics = scheduled.get("evaluations", {}).get(query.policy_id, {})
            evaluation = {
                k: scheduled.get(k) for k in ("primary_reason", "point_reason", "support_id")
            }
            reason = scheduled.get(
                "point_reason" if query.support_mode == "point_only" else "primary_reason"
            )
            evaluation["comparison_reason"] = reason
            evaluation["comparison_mode"] = query.support_mode
            evaluation["comparison_support_id"] = identity(
                "decision-api-retained-support-v1",
                [
                    manifest_sha,
                    query.scenario_id,
                    query.support_mode,
                    d["epoch"]["origin"],
                    reason,
                    scheduled.get("support_id"),
                    d["reference_id"],
                ],
            )
            evaluation["totals"] = (
                None
                if not metrics
                else {
                    **{
                        k: metrics[k]
                        for k in ("decision_id", "adjustment", "actual_total", "capacity")
                    },
                    **{k: exact(Fraction(*map(int, metrics[k]))) for k in ("cost", "utility")},
                    **{k + "_total": sum(metrics[k]) for k in ("served", "unserved", "unused")},
                    "coverage_undefined_reason": "zero_requests"
                    if metrics["actual_total"] == 0
                    else None,
                }
            )
            evaluation["zone"] = (
                None
                if not metrics
                else {
                    k: metrics[k][zone - 1]
                    for k in ("served", "unserved", "unused")
                    if k in metrics
                }
            )
            selected.append(
                dict(
                    origin_utc=d["epoch"]["origin"],
                    logical_policy_id=query.policy_id,
                    physical_policy_id=policy,
                    zone_id=zone,
                    allocation=d["solution"]["allocation"][zone - 1],
                    decision_id=identifier_,
                    planning_objective=exact(Fraction(*map(int, d["solution"]["objective"]))),
                    adjustment=d["solution"]["adjustment"],
                    evaluation=evaluation,
                )
            )
        return dict(
            experiment_id=identifier,
            scenario_id=query.scenario_id,
            total_selected_rows=total,
            next_offset=query.offset + query.limit if query.offset + query.limit < total else None,
            rows=selected,
        )
