"""Frozen Phase07 research only. No API entry point, training, LP or adaptive cases."""

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import zlib
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from importlib.metadata import version
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace
from zoneinfo import ZoneInfo

PROCESS_STARTED = perf_counter()
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/backend/src"))

from flowcast.decision.artifacts import (  # noqa: E402
    Publication,
    read_partition,
    restore_decision,
    write_json,
)
from flowcast.decision.contracts import FULL, Epoch, encoded, identity  # noqa: E402
from flowcast.decision.evaluation import compare_epoch  # noqa: E402
from flowcast.decision.inputs import (  # noqa: E402
    Artifact,
    connection,
    read_forecasts,
    read_outcome,
    saved_reference,
)
from flowcast.decision.optimization import assess  # noqa: E402
from flowcast.decision.policies import ALIASES, PRIMARY, SOURCES, allocate  # noqa: E402
from flowcast.decision.resources import Ledger, monitored, ownership, size  # noqa: E402
from flowcast.decision.settings import SCENARIOS  # noqa: E402
from flowcast.decision.simulation import hindsight  # noqa: E402
from flowcast.decision.verification import reference  # noqa: E402
from flowcast.preprocessing.storage import file_digest  # noqa: E402

EVIDENCE = ROOT / "data/processed/phase07c-verification-v1"
OUTPUT = ROOT / "data/processed/phase07-final-v1"
FREEZE = EVIDENCE / "final-execution-freeze.json"
HOUR = timedelta(hours=1)
NY = ZoneInfo("America/New_York")
START = datetime(2026, 1, 1, 5, tzinfo=UTC)
END = datetime(2026, 4, 1, 4, tzinfo=UTC)
WEEKS = (
    (datetime(2026, 1, 5, 5, tzinfo=UTC), datetime(2026, 1, 12, 5, tzinfo=UTC)),
    (datetime(2026, 2, 2, 5, tzinfo=UTC), datetime(2026, 2, 9, 5, tzinfo=UTC)),
    (datetime(2026, 3, 2, 5, tzinfo=UTC), datetime(2026, 3, 9, 4, tzinfo=UTC)),
)
EXACT_POLICIES = {"P05", "P06", "P07", "P08", "S01", "H01"}


def hours(start, end):
    return [start + n * HOUR for n in range(int((end - start) / HOUR))]


def calendar_plan():
    targets = hours(START, END)
    sensitivity = [t for a, b in WEEKS for t in hours(a, b)]
    first = {t for t in targets if t.astimezone(NY).hour == 0}
    last = {
        datetime(2026, 2, 1, 5, tzinfo=UTC) - HOUR,
        datetime(2026, 3, 1, 5, tzinfo=UTC) - HOUR,
        END - HOUR,
    }
    spring = {t for t in targets if t.astimezone(NY).date().isoformat() == "2026-03-08"}
    selected = sorted(first | last | spring)
    assert len(targets) == 2159 and len(sensitivity) == 503 and len(selected) == 115
    cases = [("D00", p, t.isoformat()) for t in selected for p in ("P05", "P06", "P07", "P08")]
    cases += [
        (scenario, p, a.isoformat())
        for a, _ in WEEKS
        for scenario in SCENARIOS
        if scenario != "D00"
        for p in ("P05", "P06")
    ]
    cases += [("S01", "S01", a.isoformat()) for a, _ in WEEKS]
    cases += [("H01", "H01", t.isoformat()) for t in selected]
    assert len(cases) == len(set(cases)) == 620
    jobs = []
    for group in (*SCENARIOS, "S01", "H01"):
        schedule = targets if group in ("D00", "H01") else sensitivity
        days = {}
        for target in schedule:
            days.setdefault(target.astimezone(NY).date().isoformat(), []).append(target)
        for date, daily in days.items():
            step = 6 if group == "D00" and date == "2026-03-08" else 24
            for n in range(0, len(daily), step):
                jobs.append(
                    dict(
                        group=group,
                        partition="day-" + date.replace("-", "") + f"-{n:02}",
                        targets=[t.isoformat() for t in daily[n : n + step]],
                    )
                )
    return jobs, cases


def sources():
    from flowcast_app.catalog import Catalog
    from flowcast_app.config import Settings
    from flowcast_app.decision import decision_sources

    catalog = Catalog(Settings(workspace=ROOT))
    inputs = decision_sources(catalog, FULL)
    outcomes = {}
    for month in ("2026-01", "2026-02", "2026-03"):
        key = "observations-" + month
        outcomes[month] = Artifact(catalog.verify(key), catalog.entries[key].sha256, FULL)
    return catalog, inputs, outcomes


def source_files():
    names = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    return [
        n
        for n in names
        if n.startswith(("src/", "apps/backend/src/", "scripts/")) and n.endswith((".py", ".mjs"))
    ]


def prepare():
    if subprocess.check_output(["git", "status", "--porcelain"], text=True).strip():
        raise RuntimeError("Commit verified source before preparing the final freeze")
    began = PROCESS_STARTED
    catalog, inputs, outcomes = sources()  # Identity reads only; no outcome evaluation.
    jobs, cases = calendar_plan()
    prior = json.loads(
        (
            ROOT / "data/processed/phase07b-completion-review-v1/prospective-budget-proposal.json"
        ).read_text()
    )
    carry = prior["historical_known_guard_charge_carried_forward_seconds"]
    # Retained timer samples cover the read-only row-serialization diagnostic.
    diagnostic = json.loads((EVIDENCE / "identity-row-cost.json").read_text())
    carry += sum(sum(v) for v in diagnostic["samples_seconds"].values())
    # Conservative reserve for the diagnostic's startup/input read outside timed loops.
    carry += 5
    carry_sources = {}
    for path in [
        EVIDENCE / "resources-compression-pilot.json",
        *sorted(EVIDENCE.glob("browser-real-*/server-resources.json")),
    ]:
        data = json.loads(path.read_text())
        if data.get("breach"):
            raise RuntimeError("Retained verification resource breach blocks admission")
        seconds = data.get("segment_seconds", data.get("wall_seconds"))
        carry += seconds
        carry_sources[path.relative_to(ROOT).as_posix()] = {
            "sha256": file_digest(path),
            "seconds": seconds,
        }
    stats = {
        scenario: saved_reference(inputs["statistics"], FULL, scenario) for scenario in SCENARIOS
    }
    compression = json.loads((EVIDENCE / "compression-pilot.json").read_text())
    # Separate conservative capacity for compressed, append-only recovery payloads.
    projected = compression["projected_remaining_with_64MiB_evidence"] + 128 * 1024**2
    retained = sum(size(p) for p in (ROOT / "data/processed").glob("phase07*"))
    if retained + 2 * projected >= 1024**3:
        raise RuntimeError("Conservative retained-results admission exceeds1GiB")
    elapsed = perf_counter() - began
    carry += elapsed
    old_future_charge = (
        prior["projected_guard_charge_with_25pct_margin_and_known_prior_charge_seconds"]
        - prior["historical_known_guard_charge_carried_forward_seconds"]
    )
    if carry + old_future_charge >= 14400:
        raise RuntimeError("Conservative cumulative runtime admission exceeds14400seconds")
    result = dict(
        schema="phase07-final-execution-freeze-v1",
        source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        source_sha256={n: file_digest(ROOT / n) for n in source_files()},
        protocol_sha256=file_digest(
            ROOT / "docs/research/038-phase07-prospective-decision-protocol.md"
        ),
        owner_authorization_sha256=file_digest(EVIDENCE / "owner-authorization.txt"),
        catalog_sha256=catalog.identity,
        dependency_lock_sha256={
            name: file_digest(ROOT / name)
            for name in ("uv.lock", "apps/backend/uv.lock", "apps/frontend/package-lock.json")
        },
        model_sha256={
            key: entry.sha256 for key, entry in catalog.entries.items() if "model" in entry.role
        },
        model_version=FULL,
        algorithm="marginal-stream-v1",
        aliases=ALIASES,
        periods=[[START.isoformat(), END.isoformat()]],
        sensitivities=[[a.isoformat(), b.isoformat()] for a, b in WEEKS],
        scenarios=SCENARIOS,
        references={k: {"id": v.id, "problem": asdict(v.problem)} for k, v in stats.items()},
        policies={
            "D00": list(PRIMARY),
            **{k: list(PRIMARY[:6]) for k in SCENARIOS if k != "D00"},
            "S01": ["S01"],
            "H01": ["H01"],
        },
        jobs=jobs,
        reference_cases=cases,
        artifacts={
            k: {"path": a.path.relative_to(ROOT).as_posix(), "sha256": a.sha256}
            for k, a in {**inputs, **outcomes}.items()
        },
        versions={n: version(n) for n in ("scipy", "numpy", "duckdb", "pyarrow")},
        historical_calls={
            "milp_primary": 178,
            "milp_secondary": 178,
            "lp": 96,
            "lp_original_budget": 72,
            "lp_exception": 24,
            "specialized": 929,
            "checkpoint_c_application_specialized": 8,
            "checkpoint_c_application_baseline": 6,
        },
        new_limits={
            "milp_primary": 620,
            "milp_secondary": 620,
            "lp": 0,
            "specialized": 18340,
            "baseline": 17040,
        },
        cumulative_milp_limits={"primary": 798, "secondary": 798, "total": 1596},
        primary_seconds=2,
        secondary_seconds=5,
        json_encoding="gzip",
        parquet_compression="zstd",
        expected_physical_decisions=35380,
        expected_physical_rows=9304940,
        carried_guard_seconds=carry,
        carry_sources=carry_sources,
        preparation_seconds=elapsed,
        projected_guard_seconds=carry + old_future_charge,
        retained_bytes_now=retained,
        projected_remaining_bytes=projected,
        conservative_retained_bytes=retained + 2 * projected,
        limits={
            "available_GiB": 3,
            "rss_admission_GiB": 4,
            "rss_running_GiB": 6,
            "segment_seconds": 300,
            "cumulative_seconds": 14400,
            "retained_bytes": 1024**3,
            "temporary_bytes": 1024**3,
            "aggregate_bytes": 3 * 1024**3,
            "aggregate_fraction": 0.9,
            "disk_admission_GiB": 30,
            "disk_running_GiB": 20,
        },
        common_support=(
            "complete263zones; primaryP01-P08; separatepointP01-P06; "
            "scenariointersections; nooutcomemaskintopolicy"
        ),
        recovery=(
            "fsyncedinvocationstart; exactinput/settings/freeze-bound caches; "
            "no repeated completed work; incomplete attempts remain charged"
        ),
        failure="retain blocker and stop; no secondary5s retry or cap increase; no LP",
        publication=(
            "immutable daily partitions, lossless v2 gzipJSON/zstdParquet; "
            "hashes/readback; completion manifest last"
        ),
        activation_requires=(
            "clean frozen code, recorded local freeze commit, fresh resource admission"
        ),
    )
    if result["versions"]["scipy"] != "1.18.1":
        raise RuntimeError("Locked reference SciPy unavailable")
    write_json(FREEZE, result)
    print(
        json.dumps(
            {
                "freeze_sha256": file_digest(FREEZE),
                "projected_guard_seconds": result["projected_guard_seconds"],
                "conservative_retained_bytes": result["conservative_retained_bytes"],
            }
        )
    )


class Cache:
    """One append journal per record family, not a file per zone or epoch."""

    def __init__(self, path):
        self.path = Path(path)
        self.values = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                record = json.loads(line)
                raw = zlib.decompress(bytes.fromhex(record["zlib_hex"]))
                if hashlib.sha256(raw).hexdigest() != record["sha256"]:
                    raise ValueError("Recovery payload identity mismatch")
                if record["id"] in self.values:
                    raise ValueError("Duplicate recovery case")
                self.values[record["id"]] = record

    def get(self, key):
        raw = zlib.decompress(bytes.fromhex(self.values[key]["zlib_hex"]))
        return json.loads(raw)

    def put(self, key, value):
        if key in self.values:
            raise ValueError("Completed cache record cannot be overwritten")
        raw = json.dumps(encoded(value), sort_keys=True, allow_nan=False).encode()
        record = {
            "id": key,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "zlib_hex": zlib.compress(raw).hex(),
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.values[key] = record


class Journal:
    runtime_allowance = 14400

    def __init__(self, path, freeze_id, carry, limits):
        self.storage = Ledger(path)
        self.limits = limits
        self.rows = []
        self.counts = Counter()
        self.keys = set()
        self.charged = 0.0
        self.number = 0
        self.active_segment = None
        records = self.storage.records()
        if not records:
            record = {
                "event": "carried_forward",
                "freeze_id": freeze_id,
                "seconds": carry,
                "historical_primary": 178,
                "historical_secondary": 178,
                "historical_lp": 96,
            }
            self.storage._append(record)
            records = [record]
        elif records[0].get("freeze_id") != freeze_id:
            raise ValueError("Research journal belongs to another freeze")
        for record in records:
            self.index(record)
        finished = {r["id"] for r in records if r["event"] == "finished"}
        reserved = {r["id"] for r in records if r["event"] == "interruption_reserve"}
        for record in records:
            if (
                record["event"] == "started"
                and record["kind"] == "segment"
                and record["id"] not in finished | reserved
            ):
                # Missing final timing is unknown, never zero or falsely completed.
                self.append(
                    dict(
                        event="interruption_reserve",
                        id=record["id"],
                        seconds=300,
                        reason="unclosed worker; conservative full segment allowance",
                    )
                )

    def index(self, record):
        self.rows.append(record)
        self.charged += record.get("seconds", 0)
        if record["event"] == "started":
            self.counts[record["kind"]] += 1
            self.number = max(self.number, record["id"])
            self.keys.add(record["case_id"])

    def append(self, record):
        self.storage._append(record)
        self.index(record)

    def records(self):
        return self.rows

    def started(self, key):
        return key in self.keys

    @contextmanager
    def call(self, kind, key):
        if kind == "lp":
            raise RuntimeError("No LP authority")
        if self.started(key):
            raise RuntimeError(
                "Interrupted uncached attempt requires disposition; no automatic repetition"
            )
        if self.counts[kind] >= self.limits.get(kind, math.inf):
            raise RuntimeError("Authorized invocation budget exhausted")
        running = perf_counter() - self.active_segment if self.active_segment is not None else 0
        if self.charged + running >= self.runtime_allowance:
            raise RuntimeError("Cumulative research allowance exhausted")
        number = self.number + 1
        self.append({"event": "started", "id": number, "kind": kind, "case_id": key})
        started = perf_counter()
        if kind == "segment":
            self.active_segment = started
        details = {"status": "completed"}
        try:
            yield details
        except BaseException:
            self.append(
                {
                    "event": "finished",
                    "id": number,
                    "kind": kind,
                    "case_id": key,
                    "status": "failed",
                    "seconds": perf_counter() - started,
                }
            )
            raise
        else:
            self.append(
                {
                    "event": "finished",
                    "id": number,
                    "kind": kind,
                    "case_id": key,
                    **details,
                    "seconds": perf_counter() - started,
                }
            )
        finally:
            if kind == "segment":
                self.active_segment = None


def block(message, **details):
    if not (OUTPUT / "blocker.json").exists():
        write_json(OUTPUT / "blocker.json", dict(message=message, details=details))
    raise RuntimeError(message)


def check_reference(problem, values, canonical, key, journal, cache, guard):
    import numpy as np
    from scipy.optimize import milp

    def solve(costs, **kwargs):
        stage = "milp_primary" if np.any(costs < 0) else "milp_secondary"
        # Corrected secondaries carry a new cache domain so equality-era
        # secondary responses are never reused; primaries keep their original
        # domain and remain reusable without a new native call.
        domain = "reference-native-v1" if stage == "milp_primary" else "reference-native-v2"
        case = identity(domain, [key, stage, kwargs["options"]])
        if case in cache.values:
            raw = cache.get(case)
            return SimpleNamespace(
                status=raw["status"],
                message=raw["message"],
                fun=float.fromhex(raw["fun"]) if raw["fun"] is not None else None,
                x=np.array([float.fromhex(v) for v in raw["x"]]) if raw["x"] is not None else None,
            )
        guard.sample()
        if guard.breach:
            raise RuntimeError(guard.breach)
        expected = 2.0 if stage == "milp_primary" else 15.0
        if kwargs["options"]["time_limit"] != expected:
            raise ValueError("Unapproved native time limit")
        with journal.call(stage, case) as record:
            result = milp(costs, **kwargs)
            record["case_id"] = case
            record["solver_status"] = int(result.status)
            raw = {
                "status": int(result.status),
                "message": str(result.message),
                "fun": float(result.fun).hex()
                if getattr(result, "fun", None) is not None
                else None,
                "x": [float(v).hex() for v in result.x]
                if getattr(result, "x", None) is not None
                else None,
                "options": kwargs["options"],
                "mip_gap": float(result.mip_gap).hex()
                if getattr(result, "mip_gap", None) is not None
                else None,
                "mip_node_count": int(result.mip_node_count)
                if getattr(result, "mip_node_count", None) is not None
                else None,
            }
            cache.put(case, raw)
            if result.status != 0:
                record["status"] = "solver_nonoptimal"
            return result

    checks = reference(problem, values, canonical, solver=solve)
    evidence = [asdict(r) for r in checks]
    if any(not r.solver_optimal or not r.numerical_agreement for r in checks) or len(checks) != 2:
        block(
            "Reference verification incomplete; no automatic retry", case_id=key, reference=evidence
        )
    if any(r.objective > canonical.objective for r in checks):
        block("Reference exceeds exact canonical objective", case_id=key, reference=evidence)
    if any(
        r.stage == "secondary" and r.exact_objective_equal and not r.minimum_adjustment_equal
        for r in checks
    ):
        block("Minimum-adjustment verification mismatch", case_id=key, reference=evidence)
    if any(r.classification == "counterexample" for r in checks):
        block(
            "Genuine reference counterexample; stop and preserve evidence",
            case_id=key,
            reference=evidence,
        )
    if any(r.classification == "numerical_artifact" for r in checks):
        block(
            "Secondary numerical artifact; verification inconclusive",
            case_id=key,
            reference=evidence,
        )
    return evidence


def group_configuration(group, freeze, freeze_id):
    scenario = group if group in SCENARIOS else "D00"
    jobs = [j for j in freeze["jobs"] if j["group"] == group]
    targets = [t for j in jobs for t in j["targets"]]
    policies = freeze["policies"][group]
    return dict(
        schema="phase07-final-group-v1",
        group=group,
        version=FULL,
        scenario_id=scenario,
        reference_id=freeze["references"][scenario]["id"],
        physical_policy_ids=list(dict.fromkeys(ALIASES.get(p, p) for p in policies)),
        logical_policy_ids=policies,
        noncausal=group == "H01",
        start=min(targets),
        end=(datetime.fromisoformat(max(targets)) + HOUR).isoformat(),
        freeze_sha256=freeze_id,
        source_commit=freeze["source_commit"],
        json_encoding="gzip",
        parquet_compression="zstd",
        input_sha256={k: v["sha256"] for k, v in freeze["artifacts"].items()},
    )


def run_job(job, freeze, freeze_id, inputs, outcomes, con, journal, caches, guard, cases):
    group = job["group"]
    scenario = group if group in SCENARIOS else "D00"
    config = group_configuration(group, freeze, freeze_id)
    path = OUTPUT / group
    if (path / "manifest.json").exists():
        return True
    pub = Publication(path, config, resume=path.exists())
    marker = path / job["partition"] / "partition.json"
    if marker.exists():
        Publication._verify_partition(marker.parent)
        return True
    ref = saved_reference(inputs["statistics"], FULL, scenario)
    if ref.id != freeze["references"][scenario]["id"]:
        raise ValueError("Frozen reference changed")
    decisions_all = []
    scheduled = []
    reference_rows = []
    for timestamp in job["targets"]:
        if perf_counter() - guard.started > 230:
            return False
        guard.check(remaining_bytes=freeze["projected_remaining_bytes"])
        target = datetime.fromisoformat(timestamp)
        epoch = Epoch(target - HOUR, FULL)
        forecasts = (
            {}
            if group == "H01"
            else read_forecasts(
                con, epoch, inputs["ml"], inputs["statistical"], inputs["uncertainty"]
            )
        )
        outcome_artifact = outcomes[target.astimezone(NY).strftime("%Y-%m")]
        decisions = {}
        failures = {}
        outcome = None
        for policy in config["physical_policy_ids"]:
            if group == "H01":
                outcome = read_outcome(con, epoch, outcome_artifact)
                if any(v is None for v in outcome.values):
                    failures[policy] = "canonical_outcome_unavailable"
                    continue
                input_id = identity(
                    "noncausal-outcome-v1", [outcome.values, outcome.provenance.sha256]
                )
                values = outcome.values
            elif policy == "P01":
                input_id = identity("static-input-v1", ref.id)
                values = (0,) * 263
            else:
                forecast = forecasts[SOURCES[policy]]
                try:
                    values = forecast.complete()
                except ValueError:
                    failures[policy] = "required_forecast_unavailable"
                    continue
                input_id = forecast.id
            key = identity(
                "allocation-final-cache-v1",
                [freeze_id, group, epoch.origin, ref.id, policy, input_id],
            )
            if key in caches["allocation"].values:
                decision = restore_decision(caches["allocation"].get(key))
                checked = assess(
                    ref.problem,
                    values,
                    decision.solution.allocation,
                    status=decision.solution.status,
                )
                if (
                    decision.input_id != input_id
                    or decision.reference_id != ref.id
                    or decision.epoch != epoch
                    or decision.policy != policy
                    or checked != decision.solution
                ):
                    raise ValueError("Cached allocation identity/objective mismatch")
            else:
                kind = "specialized" if policy in EXACT_POLICIES else "baseline"
                with journal.call(kind, key) as record:
                    if group == "H01":
                        decision = hindsight(ref, outcome, outcome.released_at)
                    else:
                        made, rejected = allocate(ref, epoch, forecasts, (policy,))
                        if rejected:
                            raise ValueError("Unexpected policy failure")
                        decision = made[policy]
                    record["case_id"] = key
                    caches["allocation"].put(key, asdict(decision))
            decisions[policy] = decision
            if (group, policy, timestamp) in cases:
                case = identity(
                    "final-reference-v1",
                    [freeze_id, group, policy, timestamp, ref.id, input_id, decision.id],
                )
                checks = check_reference(
                    ref.problem,
                    values,
                    decision.solution,
                    case,
                    journal,
                    caches["reference"],
                    guard,
                )
                reference_rows.append(
                    {
                        "case_id": case,
                        "group": group,
                        "policy": policy,
                        "target": timestamp,
                        "checks": checks,
                    }
                )
        # Outcome access is after the causal allocations have been fixed and journaled.
        if outcome is None:
            outcome = read_outcome(con, epoch, outcome_artifact)
        evaluation_key = identity(
            "final-evaluation-cache-v1",
            [
                freeze_id,
                group,
                timestamp,
                [d.id for d in decisions.values()],
                failures,
                outcome.provenance.sha256,
            ],
        )
        if evaluation_key in caches["evaluation"].values:
            scoring = caches["evaluation"].get(evaluation_key)
        else:
            comparison = compare_epoch(
                ref,
                epoch,
                decisions,
                failures,
                outcome,
                outcome.released_at,
                tuple(config["logical_policy_ids"]),
            )
            point = (
                compare_epoch(
                    ref, epoch, decisions, failures, outcome, outcome.released_at, PRIMARY[:6]
                )
                if group == "D00"
                else comparison
            )
            scoring = encoded(
                dict(
                    epoch=epoch.origin,
                    primary_reason=comparison["reason"],
                    point_reason=point["reason"],
                    support_id=comparison["support_id"],
                    point_support_id=point["support_id"],
                    noncausal=group == "H01",
                    failures=failures,
                    evaluations={p: asdict(v) for p, v in comparison["own"].items()},
                )
            )
            if group in ("S01", "H01"):
                scoring["point_reason"] = "not_applicable"
                scoring["point_support_id"] = None
            if group == "H01" and failures:
                scoring["primary_reason"] = "canonical_outcome_unavailable"
            caches["evaluation"].put(evaluation_key, scoring)
        scheduled.append(scoring)
        decisions_all.extend(decisions.values())
    pub.partition(
        job["partition"],
        decisions_all,
        {"scheduled": scheduled, "reference": reference_rows},
        {"freeze_sha256": freeze_id, "job": job, "journal": "../workload.jsonl"},
    )
    restored = read_partition(path / job["partition"])
    if restored != tuple(decisions_all):
        raise ValueError("Final partition readback mismatch")
    return True


def segment(number):
    freeze = json.loads(FREEZE.read_text())
    freeze_id = file_digest(FREEZE)
    if (OUTPUT / "blocker.json").exists():
        raise RuntimeError("Retained blocker prohibits automatic new work")
    with (
        ownership(ROOT / "data/operations/phase06/host.lock"),
        monitored(ROOT, EVIDENCE / f"resources-research-{number:03}.json") as guard,
    ):
        OUTPUT.mkdir(exist_ok=True)
        journal = Journal(
            OUTPUT / "workload.jsonl",
            freeze_id,
            freeze["carried_guard_seconds"],
            freeze["new_limits"],
        )
        if not (EVIDENCE / "freeze-activation.json").exists():
            if subprocess.check_output(["git", "status", "--porcelain"], text=True).strip():
                raise RuntimeError("Freeze activation requires a clean checkout")
            subprocess.run(
                ["git", "merge-base", "--is-ancestor", freeze["source_commit"], "HEAD"],
                check=True,
            )
            recorded = subprocess.check_output(
                ["git", "grep", freeze_id, "HEAD", "--", "docs/"], text=True
            )
            if not recorded:
                raise RuntimeError("Record immutable freeze identity in a local commit first")
            guard.check(admission=True, remaining_bytes=freeze["projected_remaining_bytes"])
            write_json(
                EVIDENCE / "freeze-activation.json",
                dict(
                    freeze_sha256=freeze_id,
                    source_commit=freeze["source_commit"],
                    head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                    status="activated",
                    new_primary_limit=620,
                    new_secondary_limit=620,
                    new_lp_limit=0,
                ),
            )
        with journal.call("segment", f"segment-{number}"):
            try:
                # Includes interpreter/import, admission, activation and ledger-read overhead.
                journal.append(
                    dict(event="worker_startup", seconds=perf_counter() - PROCESS_STARTED)
                )
                for name, digest in freeze["source_sha256"].items():
                    if file_digest(ROOT / name) != digest:
                        raise ValueError("Frozen source changed")
                for artifact in freeze["artifacts"].values():
                    if file_digest(ROOT / artifact["path"]) != artifact["sha256"]:
                        raise ValueError("Frozen artifact changed")
                for name, digest in freeze["dependency_lock_sha256"].items():
                    if file_digest(ROOT / name) != digest:
                        raise ValueError("Frozen dependency lock changed")
                caches = {
                    kind: Cache(OUTPUT / (kind + "-cache.jsonl"))
                    for kind in ("allocation", "reference", "evaluation")
                }
                _, inputs, outcomes = sources()
                cases = {tuple(c) for c in freeze["reference_cases"]}
                with connection(ROOT / "data/tmp/phase07/final") as con:
                    for job in freeze["jobs"]:
                        if perf_counter() - guard.started > 230:
                            break
                        if not run_job(
                            job,
                            freeze,
                            freeze_id,
                            inputs,
                            outcomes,
                            con,
                            journal,
                            caches,
                            guard,
                            cases,
                        ):
                            break
                for group in freeze["policies"]:
                    path = OUTPUT / group
                    jobs = [j for j in freeze["jobs"] if j["group"] == group]
                    if (
                        path.exists()
                        and not (path / "manifest.json").exists()
                        and all((path / j["partition"] / "partition.json").exists() for j in jobs)
                    ):
                        if perf_counter() - guard.started > 230:
                            break
                        Publication(
                            path, group_configuration(group, freeze, freeze_id), resume=True
                        ).complete()
                guard.check()
            except BaseException as exc:
                if not (OUTPUT / "blocker.json").exists():
                    write_json(
                        OUTPUT / "blocker.json",
                        dict(
                            message="Research stopped; retain evidence before recovery",
                            error_type=type(exc).__name__,
                            reason=str(exc)[:1000],
                        ),
                    )
                raise
    counts = Counter(r["kind"] for r in journal.records() if r["event"] == "started")
    complete = all((OUTPUT / group / "manifest.json").exists() for group in freeze["policies"])
    print(
        json.dumps(
            {
                "segment": number,
                "complete": complete,
                "actual_new_invocations": dict(counts),
                "charged_seconds": sum(r.get("seconds", 0) for r in journal.records()),
            }
        )
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--segment", type=int)
    args = parser.parse_args()
    if args.prepare:
        with (
            ownership(ROOT / "data/operations/phase06/host.lock"),
            monitored(ROOT, EVIDENCE / "resources-freeze-preparation.json") as guard,
        ):
            prepare()
            guard.check()
    elif args.segment is not None:
        segment(args.segment)
    else:
        parser.error("Choose --prepare or --segment N")


if __name__ == "__main__":
    main()
