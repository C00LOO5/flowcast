import json
import os
import subprocess
import sys

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_pipeline import pipeline_inputs as pipeline_inputs

from flowcast.preprocessing.inputs import FINANCIAL_FIELDS
from flowcast.preprocessing.pipeline import code_provenance, preprocess
from flowcast.preprocessing.reconciliation import reconcile
from flowcast.preprocessing.storage import file_digest
from flowcast.validation import DataValidationError
from scripts.verify_preprocessing import verify


def pair(con):
    fields = ", ".join(f"sign::DOUBLE AS {name}" for name in FINANCIAL_FIELDS)
    con.execute(f"""CREATE TABLE eligible AS SELECT 1.0::DOUBLE AS VendorID,
        TIMESTAMP '2024-01-01' AS tpep_pickup_datetime,
        TIMESTAMP '2024-01-01 00:01' AS tpep_dropoff_datetime,
        1 AS PULocationID, 2 AS DOLocationID, 1.0::DOUBLE AS trip_distance,
        1.0::DOUBLE AS passenger_count, 1.0::DOUBLE AS payment_type, {fields}
        FROM (VALUES (1),(-1)) t(sign)""")


@pytest.mark.parametrize("mode,accepted", [("same", 0), ("opposite", 1), ("large_group", 0)])
def test_large_financial_pair_and_group(mode, accepted):
    with duckdb.connect() as con:
        pair(con)
        con.execute("ALTER TABLE eligible ALTER extra TYPE DECIMAL(37,0)")
        magnitude = "9999999999999999999999999999999999999"
        con.execute(f"UPDATE eligible SET extra = {magnitude}::DECIMAL(37,0)")
        if mode != "same":
            con.execute(
                f"UPDATE eligible SET extra = -{magnitude}::DECIMAL(37,0) WHERE fare_amount < 0"
            )
        if mode == "large_group":
            con.execute(
                "INSERT INTO eligible SELECT e.* FROM eligible e,range(30) WHERE fare_amount > 0"
            )
        assert reconcile(con)["accepted_pairs"] == accepted
        records, financial_ok = con.execute(
            "SELECT records,extra_balanced FROM r3_groups"
        ).fetchone()
        assert records == (32 if mode == "large_group" else 2)
        assert financial_ok == bool(accepted)
        assert con.execute("SELECT count(*) FROM reconciled").fetchone()[0] == records


@pytest.mark.parametrize(
    "field,bad",
    [
        ("VendorID", "'NaN'::DOUBLE"),
        ("VendorID", "1.5"),
        ("VendorID", "-1"),
        ("passenger_count", "'NaN'::DOUBLE"),
        ("passenger_count", "-1"),
        ("payment_type", "'Infinity'::DOUBLE"),
        ("payment_type", "1.5"),
        ("trip_distance", "'Infinity'::DOUBLE"),
    ],
)
def test_invalid_r3_matching_values(field, bad):
    with duckdb.connect() as con:
        pair(con)
        con.execute(f"UPDATE eligible SET {field} = {bad}")
        assert reconcile(con)["accepted_pairs"] == 0
        assert con.execute("SELECT count(*) FROM reconciled WHERE NOT r3_excluded").fetchone() == (
            2,
        )
        if field in ("payment_type", "passenger_count"):
            column = "payments_match" if field == "payment_type" else "passengers_match"
            assert con.execute(f"SELECT {column} FROM r3_groups").fetchone() == (False,)


def test_cli_outside_checkout_and_missing_git(pipeline_inputs, tmp_path, monkeypatch):
    environment = os.environ.copy()
    environment["GIT_CEILING_DIRECTORIES"] = str(tmp_path.parent)
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from flowcast.cli import main; raise SystemExit(main())",
            "preprocess",
            "--year",
            "2024",
            "--months",
            "11",
            "--policy",
            "baseline",
            "--raw-dir",
            str(pipeline_inputs.raw_data_dir),
            "--destination",
            str(tmp_path / "outside"),
        ],
        cwd=tmp_path,
        env=environment,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    expected = code_provenance()
    manifest = json.loads((tmp_path / "outside/manifest.json").read_text())
    assert manifest["code_revision"] == expected["code_revision"]

    def missing(*args, **kwargs):
        raise FileNotFoundError("git unavailable")

    monkeypatch.setattr(subprocess, "check_output", missing)
    assert code_provenance() == {"code_revision": None, "code_dirty": None}
    path = preprocess(pipeline_inputs, 2024, [11], tmp_path / "without_git", policies=("baseline",))
    assert json.loads((path / "manifest.json").read_text())["code_revision"] is None

    def failed(*args, **kwargs):
        raise subprocess.CalledProcessError(128, ["git"])

    monkeypatch.setattr(subprocess, "check_output", failed)
    assert code_provenance() == {"code_revision": None, "code_dirty": None}


def test_optional_large_string_control(pipeline_inputs, tmp_path):
    source = pipeline_inputs.raw_data_dir / "yellow_tripdata_2024-11.parquet"
    table = pq.read_table(source).append_column(
        "store_and_fwd_flag", pa.array(["N", "N"], type=pa.large_string())
    )
    pq.write_table(table, source)
    path = preprocess(pipeline_inputs, 2024, [11], tmp_path / "run", policies=("baseline",))
    assert verify(path)["baseline"] == 2


@pytest.mark.parametrize(
    "field,values",
    [
        ("RatecodeID", pa.array([{"a": 1}, {"a": 2}])),
        ("store_and_fwd_flag", pa.array([1, 2])),
    ],
)
def test_optional_types(pipeline_inputs, tmp_path, field, values):
    source = pipeline_inputs.raw_data_dir / "yellow_tripdata_2024-11.parquet"
    pq.write_table(pq.read_table(source).append_column(field, values), source)
    with pytest.raises(DataValidationError, match=f"invalid type for {field}"):
        preprocess(pipeline_inputs, 2024, [11], tmp_path / "run", policies=("baseline",))


def test_duplicate_name_error(pipeline_inputs, tmp_path):
    source = pipeline_inputs.raw_data_dir / "yellow_tripdata_2024-11.parquet"
    table = pq.read_table(source)
    pq.write_table(table.append_column("PULocationID", table["PULocationID"]), source)
    with pytest.raises(DataValidationError, match="duplicate fields.*pulocationid"):
        preprocess(pipeline_inputs, 2024, [11], tmp_path / "run")


@pytest.mark.parametrize(
    "mutation,reason",
    [
        ("version", "Unsupported manifest semantics"),
        ("timezone", "Unsupported manifest semantics"),
        ("policy", "Unsupported manifest semantics"),
        ("volume", "Citywide summary mismatch"),
        ("order", "UTC ordering mismatch"),
        ("header", "Coverage CSV schema mismatch"),
        ("nested_manifest", "Artifact inventory mismatch"),
        ("audit_schema", "Schema mismatch"),
    ],
)
def test_publication_contract(pipeline_inputs, tmp_path, mutation, reason):
    policies = ("baseline",) if mutation == "audit_schema" else ("baseline", "r3")
    root = preprocess(pipeline_inputs, 2024, [11], tmp_path / "run", policies=policies)
    assert (
        verify(root, expected_year=2024, expected_months=[11], expected_policies=policies)["input"]
        == 2
    )
    with pytest.raises(ValueError, match="Expected publication scope mismatch"):
        verify(root, expected_year=2024)
    manifest_path = root / "manifest.json"
    m = json.loads(manifest_path.read_text())
    artifact = None
    if mutation == "version":
        m["schema_version"] = 999
    elif mutation == "timezone":
        m["settings"]["timezone"] = "UTC"
    elif mutation == "policy":
        m["coverage_policy"] = "wrong"
    elif mutation == "volume":
        m["months"][0]["citywide_min_median_max"] = [-10, -9, -8]
    elif mutation == "nested_manifest":
        (root / "r3/manifest.json").write_text("{}")
    elif mutation == "order":
        artifact = root / "r3/2024-11/utc.parquet"
        table = pq.read_table(artifact)
        pq.write_table(table.take(pa.array(list(reversed(range(len(table)))))), artifact)
        m["months"][0]["files"]["r3/2024-11/utc"] = file_digest(artifact)
    elif mutation == "header":
        artifact = root / "audit/2024-11/citywide_coverage.csv"
        lines = artifact.read_text().splitlines()
        lines[0] = "wrong_hour,wrong_volume"
        artifact.write_text("\n".join(lines) + "\n")
    else:
        artifact = root / "audit/2024-11/reconciliation.parquet"
        pq.write_table(pa.table({"wrong": pa.array([], type=pa.int64())}), artifact)
    if artifact:
        m["artifact_hashes"][artifact.relative_to(root).as_posix()] = file_digest(artifact)
    manifest_path.write_text(json.dumps(m))
    with pytest.raises(ValueError, match=reason):
        verify(root)
