"""Managed fixed protocol030 sequence; stop on first blocked or failed gate, no retries."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

from flowcast_app.operations import scopes
from flowcast_app.operations.events import Configuration
from flowcast_app.operations.experiment_policy import Case, load
from flowcast_app.operations.state import Workspace
from operational_diagnostics import native
from verify_resource_constrained_experiment import EVIDENCE, ROOT, open_run

R02 = "4462215a1cc94d7f810a00546142bb5c"

CASES = (
    "C12",
    "F01",
    "F02",
    "F03",
    "F04",
    "F06a",
    "F06b",
    "F06c",
    "F06d",
    "F08",
    "F05",
    "F07",
    "F09c",
)
CHECKS = ROOT / "data/tmp/phase06c-resource-constrained-checks"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_resource_history(attempt):
    """A normal terminal state cannot excuse an observed resource guard crossing."""
    resources = attempt.get("resources") or attempt.get("crash", {}).get("resources_before_exit")
    if (
        not resources
        or resources.get("breach") is not None
        or resources.get("minimum_available", 0) < 3 * 1024**3
    ):
        raise RuntimeError(
            "Observed resource guard or missing measurements; downstream admission stopped"
        )


def validate_control_recovery(info, policy):
    config = json.loads(info["config"])
    config["horizons"] = tuple(config["horizons"])
    if (
        info["state"] != "paused"
        or info["reason"] not in ("control", "host_shutdown")
        or Configuration(**config) != Case("C12").config
        or policy != Case("C12")
    ):
        raise ValueError("Only the exact planned-paused C12 control may be resumed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait-primary-attempt")
    parser.add_argument("--resume-control", help="Continue the same planned-paused C12 run")
    parser.add_argument("--maximum-wall-seconds", type=int, default=14400)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error(
            "This assignment supervisor requires Windows telemetry; use individual drivers"
        )
    if not 3600 <= args.maximum_wall_seconds <= 21600:
        parser.error("Supervisor window must be3600..21600 seconds")
    if args.wait_primary_attempt and (
        len(args.wait_primary_attempt) != 32
        or any(c not in "0123456789abcdef" for c in args.wait_primary_attempt)
    ):
        parser.error("Opaque primary attempt identity required")
    if args.resume_control and (
        len(args.resume_control) != 32
        or any(c not in "0123456789abcdef" for c in args.resume_control)
    ):
        parser.error("Opaque C12 recovery run identity required")
    if any((EVIDENCE / "attempts").glob("C12-*.json")) and not args.resume_control:
        parser.error(
            "Retained C12 exists; continue/verify its physical run explicitly, do not repeat it"
        )
    if args.resume_control:
        db, _ = open_run(args.resume_control)
        try:
            info = dict(db.execute("SELECT * FROM state").fetchone())
            config = json.loads(info["config"])
            config["horizons"] = tuple(config["horizons"])
            policy = load(SimpleNamespace(db=db, config=Configuration(**config)))
            validate_control_recovery(info, policy)
        finally:
            db.close()
    identity = uuid4().hex
    progress = EVIDENCE / f"matrix-{identity}.jsonl"
    deadline = time.monotonic() + args.maximum_wall_seconds
    done = {}
    control_wall = None
    stream = progress.open("x", encoding="utf-8")

    def record(action, **values):
        item = {"actual_utc": datetime.now(UTC).isoformat(), "action": action, **values}
        stream.write(json.dumps(item, separators=(",", ":")) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
        print(json.dumps(item, separators=(",", ":")), flush=True)

    def admission(case, required_seconds=600):
        observed = native()
        free = shutil.disk_usage(ROOT).free
        record(
            "preflight",
            case=case,
            available=observed.get("available"),
            free_disk=free,
            observer=observed,
            remaining_wall_seconds=deadline - time.monotonic(),
        )
        if observed.get("available", 0) < 3 * 1024**3 or free < 30 * 1024**3:
            raise RuntimeError("Resource preflight blocks the next heavy operation")
        if deadline - time.monotonic() < required_seconds:
            raise RuntimeError("Insufficient remaining supervisor window; no new run admitted")

    def call(script, arguments, label):
        log = CHECKS / f"matrix-{identity}-{label}.log"
        command = [sys.executable, "-B", str(ROOT / "scripts" / script), *arguments]
        record("child_start", label=label, command=command, log=str(log.relative_to(ROOT)))
        with log.open("x", encoding="utf-8") as output:
            with subprocess.Popen(
                command,
                cwd=ROOT,
                stdout=output,
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            ) as child:
                record("owned_child", label=label, pid=child.pid)
                try:
                    code = child.wait()
                except BaseException:
                    record(
                        "awaiting_owned_child_checkpoint_after_supervisor_interrupt",
                        label=label,
                        pid=child.pid,
                    )
                    child.wait()
                    raise
        record("child_exit", label=label, exit_code=code, log_sha256=sha(log))
        return code

    def execute(case, *, resume=None, controls=False):
        before = set((EVIDENCE / "attempts").glob(f"{case}-*.json"))
        if controls:
            code = call("run_resource_constrained_controls.py", ["--control", done["C12"]], case)
        else:
            arguments = [case, "--segment-seconds", "7200" if case == "primary" else "1800"]
            if resume:
                arguments += ["--resume", resume]
            code = call(
                "run_resource_constrained_experiment.py",
                arguments,
                case + ("-recovery" if resume else "-initial"),
            )
        created = set((EVIDENCE / "attempts").glob(f"{case}-*.json")) - before
        if len(created) != 1:
            raise RuntimeError(f"Expected one durable {case} attempt, observed{len(created)}")
        path = created.pop()
        attempt = json.loads(path.read_text())
        record(
            "attempt_retained",
            case=case,
            run=attempt.get("run"),
            attempt=str(path.relative_to(ROOT)),
            attempt_sha256=sha(path),
            exit_code=code,
            state=attempt.get("state"),
            reason=attempt.get("reason"),
        )
        check_resource_history(attempt)
        return code, attempt

    try:
        record(
            "supervisor_started",
            protocol=scopes.PROTOCOL,
            identity=identity,
            source_head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            maximum_wall_seconds=args.maximum_wall_seconds,
            classification="Managed sequential execution, not M06.9 acceptance",
        )
        if args.wait_primary_attempt:
            path = EVIDENCE / "attempts" / f"primary-{args.wait_primary_attempt}.json"
            record("waiting_for_owned_bounded_segment", attempt=str(path.relative_to(ROOT)))
            while True:
                try:
                    previous = json.loads(path.read_text())
                except json.JSONDecodeError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError(
                            "Wait window exhausted with incomplete attempt metadata"
                        ) from None
                    time.sleep(2)
                    continue
                assert previous["run"] == R02 and previous["case"] == "primary"
                if previous["state"] not in ("running", "preflight"):
                    assert previous["state"] == "paused" and previous["reason"] in (
                        "host_shutdown",
                        "bounded_scope_complete",
                    ), previous
                    check_resource_history(previous)
                    break
                if time.monotonic() >= deadline:
                    raise RuntimeError(
                        "Wait window exhausted; existing segment remains managed separately"
                    )
                time.sleep(5)
        db, _ = open_run(R02)
        info = dict(db.execute("SELECT * FROM state").fetchone())
        db.close()
        assert info["state"] == "paused"
        if info["clock"] < scopes.HARD_STOP:
            assert info["reason"] == "host_shutdown"
            admission("primary", 1800)
            code, attempt = execute("primary", resume=R02)
            if code or attempt.get("reason") != "bounded_scope_complete":
                raise RuntimeError(
                    "Primary safely partial or failed; no downstream experiments admitted"
                )
        publication = EVIDENCE / "R02-P14-windowed-publication.json"
        if not publication.exists():
            if call("publish_resource_constrained_primary.py", [], "primary-publication"):
                raise RuntimeError("Primary publication verification failed")
        proof = json.loads(publication.read_text())
        assert (
            proof["primary_windowed_evaluation_complete"]
            and not proof["original_28day_run_complete"]
        )
        assert proof["original_run"] == R02
        with Workspace(ROOT) as host:
            active = host.db.execute("SELECT run FROM active WHERE id=1").fetchone()[0]
            already_parked = bool(args.resume_control and active == args.resume_control)
            parked = (
                False
                if already_parked
                else host.park(R02, "protocol030 verified bounded primary publication")
            )
        assert (
            sha(ROOT / "data/operations/phase06" / R02 / "run.sqlite")
            == proof["source_database_sha256"]
        )
        record(
            "primary_verified_and_parked",
            run=R02,
            parked=parked,
            publication_sha256=sha(publication),
            original_state="paused",
            already_parked_for_control_recovery=already_parked,
        )
        for case in CASES:
            admission(case, max(1800, 2 * control_wall) if control_wall else 1800)
            began = time.monotonic()
            code, attempt = execute(
                case,
                resume=args.resume_control if case == "C12" else None,
                controls=case == "F07",
            )
            if case.startswith("F06") and code == 73:
                assert attempt["crash"]["planned_exit_code"] == 73
                assert attempt["crash"]["resources_before_exit"]["breach"] is None
                original = attempt["run"]
                admission(case + "-recovery")
                code, attempt = execute(case, resume=original)
                assert attempt["run"] == original
            if code or attempt.get("state") != "completed":
                raise RuntimeError(f"{case} incomplete; preserve attempt and stop without retry")
            run = attempt["run"]
            if case != "F07":
                output = EVIDENCE / f"{case}-verified-{run}.json"
                comparison = R02 if case == "C12" else done["C12"]
                code = call(
                    "verify_resource_constrained_experiment.py",
                    [case, run, "--control", comparison, "--output", str(output)],
                    case + "-verification",
                )
                if code:
                    raise RuntimeError(f"{case} comparison failed; no further heavy run admitted")
                verification = str(output.relative_to(ROOT))
            else:
                assert attempt["verification"]["normalized_outcomes_exact"]
                verification = "Embedded verification in durable F07 attempt"
            done[case] = run
            if case == "C12":
                control_wall = time.monotonic() - began
            record(
                "case_verified",
                case=case,
                run=run,
                verification=verification,
                actual_wall_seconds=time.monotonic() - began,
            )
        record(
            "execution_matrix_complete",
            cases=done,
            original_R02_complete=False,
            M06_9_acceptance=False,
            remaining="Final preservation, retention and report gates",
        )
    except BaseException as exc:
        record(
            "supervisor_stopped",
            error_type=type(exc).__name__,
            error=str(exc)[:1500],
            verified_cases=done,
            uncompleted_cases=[c for c in CASES if c not in done],
        )
        raise
    finally:
        stream.close()


if __name__ == "__main__":
    main()
