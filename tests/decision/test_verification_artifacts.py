import json
from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

import numpy as np
import pytest

from flowcast.decision.artifacts import Publication, read_metadata, read_publication, write_json
from flowcast.decision.contracts import Problem
from flowcast.decision.optimization import optimize
from flowcast.decision.policies import allocate
from flowcast.decision.verification import _matrix, lp_bound, reference, validate_result


def test_compressed_publication_is_lossless_and_restartable(context, tmp_path):
    from flowcast.decision.contracts import encoded

    reference_, epoch, forecasts, _ = context
    decisions, _ = allocate(reference_, epoch, forecasts)
    rows = tuple(decisions.values())
    config = {"json_encoding": "gzip", "parquet_compression": "zstd", "fixed": "inputs"}
    evaluation = {"exact": Fraction(2**60 + 1, 2**59), "missing": None, "rows": [0, 3]}
    ledger = [{"event": "started", "id": 1}, {"event": "finished", "id": 1, "status": "failed"}]
    publication = Publication(tmp_path / "compressed", config)
    assert publication.partition("day", rows, evaluation, ledger)
    directory = publication.path / "day"
    assert (directory / "evaluation.json.gz").is_file()
    assert not (directory / "evaluation.json").exists()
    assert read_metadata(directory, "evaluation") == encoded(evaluation)
    assert read_metadata(directory, "ledger") == ledger
    resumed = Publication(publication.path, config, resume=True)
    assert not resumed.partition("day", rows, evaluation, ledger)
    assert resumed.complete() == rows == read_publication(publication.path)
    assert (
        json.loads((publication.path / "manifest.json").read_text())["schema"]
        == "phase07-publication-v2"
    )
    with pytest.raises(ValueError):
        read_metadata(directory, "arbitrary")
    with pytest.raises(ValueError):
        Publication(tmp_path / "unsupported", {"json_encoding": "lossy"})
    (directory / "evaluation.json.gz").write_bytes(b"corrupt")
    with pytest.raises(ValueError):
        read_publication(publication.path)


def test_reference_status_and_exact_comparison(monkeypatch):
    problem = Problem((1, 2), (2, 0), 1, Fraction(1, 10))
    values = (0.25, 1.5)
    canonical = optimize(problem, values)
    vector = np.array([1.0, 1.0, 0.25, 1.0, 1.0, 1.0])

    def solver(costs, **kwargs):
        assert kwargs["options"]["time_limit"] == (2 if np.any(costs < 0) else 15)
        return SimpleNamespace(status=0, message="mock optimum", x=vector, fun=costs @ vector)

    checks = reference(problem, values, canonical, solver=solver)
    assert len(checks) == 2
    assert all(
        r.feasible and r.exact_objective_equal and r.minimum_adjustment_equal and r.allocation_equal
        for r in checks
    )
    costs, bounds, constraint, _ = _matrix(problem, tuple(map(Fraction, values)))
    for changed in [
        np.full(6, np.nan),
        np.array([1.5, 0.5, 0.25, 0.5, 1, 1]),
        np.zeros(2),
        np.array([0, 2, 0, 1.5, 2, 2]),
    ]:
        raw = SimpleNamespace(status=0, message="false success", x=changed, fun=0.0)
        checked = validate_result(
            problem, values, canonical, raw, costs, bounds, constraint, stage="primary", elapsed=0
        )
        assert not checked.feasible and not checked.solver_optimal
    raw = SimpleNamespace(status=1, message="limit", x=vector, fun=costs @ vector)
    limited = reference(problem, values, canonical, solver=lambda *a, **k: raw)
    assert len(limited) == 1 and limited[0].feasible and not limited[0].solver_optimal
    infeasible = reference(
        problem,
        values,
        canonical,
        solver=lambda *a, **k: SimpleNamespace(status=2, x=None, message="infeasible"),
    )
    assert not infeasible[0].feasible

    def fail(*args, **kwargs):
        raise RuntimeError("solver exception")

    assert reference(problem, values, canonical, solver=fail)[0].status == -1
    monkeypatch.setattr("flowcast.decision.verification.version", lambda _: "wrong")
    with pytest.raises(ValueError):
        reference(problem, values, canonical)


def test_alternative_primary_near_tie_and_lp_mock(monkeypatch):
    problem = Problem((1, 2), (1, 0), 1, Fraction())
    values = (0.5, 0.5 + 2**-50)
    canonical = optimize(problem, values)
    c, bounds, constraint, _ = _matrix(problem, tuple(map(Fraction, values)))
    vector = np.array([1, 0, 0.5, 0, 0, 0])
    raw = SimpleNamespace(status=0, message="float-equivalent", x=vector, fun=c @ vector)
    result = validate_result(
        problem, values, canonical, raw, c, bounds, constraint, stage="primary", elapsed=0
    )
    assert result.numerical_agreement and not result.exact_objective_equal
    assert not result.allocation_equal
    monkeypatch.setattr(
        "scipy.optimize.linprog", lambda *a, **k: SimpleNamespace(status=0, fun=-0.5, x=vector)
    )
    assert lp_bound(problem, values, canonical)["bound_agreement"]
    monkeypatch.setattr(
        "scipy.optimize.linprog", lambda *a, **k: SimpleNamespace(status=1, fun=None)
    )
    assert lp_bound(problem, values, canonical)["upper_bound"] is None


def test_lossless_publication_restart_and_aliases(context, tmp_path):
    reference, epoch, forecasts, _ = context
    decisions, _ = allocate(reference, epoch, forecasts)
    rows = tuple(decisions.values())
    path = tmp_path / "publication"
    config = {"input": "fixed", "penalty": Fraction(1, 10)}
    publication = Publication(path, config)
    with pytest.raises(FileNotFoundError):
        read_publication(path)
    with pytest.raises(ValueError):
        publication.complete()
    with pytest.raises(ValueError):
        Publication(path, {"input": "changed"}, resume=True)
    with pytest.raises(ValueError):
        publication.partition("../escape", rows, {}, {})
    assert publication.partition("part0", rows, {}, {"calls": 4})
    resumed = Publication(path, config, resume=True)
    assert not resumed.partition("part0", rows, {}, {"calls": 4})
    with pytest.raises(ValueError):
        resumed.partition("part0", rows, {"changed": True}, {"calls": 4})
    restored = resumed.complete()
    assert restored == rows
    assert len(restored) == 7 and all(r.policy != "P04" for r in restored)
    with pytest.raises(ValueError):
        Publication(path, config, resume=True)
    with pytest.raises(FileExistsError):
        resumed.complete()
    (path / "part0/ledger.json").write_text("{}")
    with pytest.raises(ValueError):
        read_publication(path)


def test_partial_duplicate_corrupt_publications(context, tmp_path, monkeypatch):
    reference, epoch, forecasts, _ = context
    rows = tuple(allocate(reference, epoch, forecasts)[0].values())
    publication = Publication(tmp_path / "duplicate", {})
    with pytest.raises(ValueError):
        publication.partition("bad", (replace(rows[0], policy="P04"),), {}, {})
    (publication.path / "partial").mkdir()
    with pytest.raises(FileNotFoundError):
        publication.complete()
    duplicate = Publication(tmp_path / "repeat", {})
    duplicate.partition("a", rows, {}, {})
    duplicate.partition("b", rows, {}, {})
    with pytest.raises(ValueError):
        duplicate.complete()
    corrupt = Publication(tmp_path / "corrupt", {})
    corrupt.partition("a", rows, {}, {})
    corrupt.complete()
    marker = corrupt.path / "a/partition.json"
    data = json.loads(marker.read_text())
    marker.write_text(json.dumps({**data, "files": {}}))
    with pytest.raises(ValueError):
        read_publication(corrupt.path)
    with pytest.raises(ValueError):
        Publication._verify_partition(marker.parent)
    other = Publication(tmp_path / "config", {})
    other.partition("a", rows, {}, {})
    other.complete()
    (other.path / "configuration.json").write_text("[]")
    with pytest.raises(ValueError):
        read_publication(other.path)
    incomplete = Publication(tmp_path / "interruption", {})
    original = write_json

    def interrupt(path, value):
        if path.name == "partition.json":
            raise RuntimeError("simulated interruption before marker")
        original(path, value)

    monkeypatch.setattr("flowcast.decision.artifacts.write_json", interrupt)
    with pytest.raises(RuntimeError):
        incomplete.partition("a", rows, {}, {})
    assert not (incomplete.path / "manifest.json").exists()
    with pytest.raises(FileExistsError):
        incomplete.partition("a", rows, {}, {})
