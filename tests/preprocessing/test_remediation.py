import json

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_pipeline import pipeline_inputs as pipeline_inputs

from flowcast.preprocessing.inputs import FINANCIAL_FIELDS
from flowcast.preprocessing.pipeline import preprocess
from flowcast.preprocessing.reconciliation import reconcile
from flowcast.preprocessing.storage import file_digest
from flowcast.validation import DataValidationError
from scripts.verify_preprocessing import verify


def test_source_timezone_contract():
    from flowcast.preprocessing.settings import PreprocessingSettings

    with pytest.raises(ValueError, match="America/New_York"):
        PreprocessingSettings(timezone="UTC")


def test_exact_reconciled_identity_and_hourly_values(pipeline_inputs):
    from flowcast.preprocessing.aggregation import aggregate
    from flowcast.preprocessing.eligibility import classify_month
    from flowcast.preprocessing.inputs import discover_inputs

    path = pipeline_inputs.raw_data_dir / "yellow_tripdata_2024-11.parquet"
    table = pq.read_table(path)
    third = table.slice(1).to_pydict()
    from datetime import datetime

    third["tpep_pickup_datetime"] = [datetime(2024, 11, 3, 2, 30)]
    pq.write_table(
        pa.concat_tables([table, pa.Table.from_pydict(third, schema=table.schema)]), path
    )
    source = discover_inputs(path.parent, 2024, [11], stage="r3")[0]
    with duckdb.connect() as con:
        classify_month(con, source, list(range(1, 264)), [264, 265])
        reconcile(con)
        assert con.execute(
            "SELECT file_row_number FROM reconciled WHERE r3_excluded"
        ).fetchall() == [(1,)]
        aggregate(con)
        assert con.execute(
            "SELECT baseline,r3 FROM hourly_counts ORDER BY timestamp_local"
        ).fetchall() == [(2, 1), (1, 1)]


@pytest.mark.parametrize("field", FINANCIAL_FIELDS)
@pytest.mark.parametrize("bad", ["NULL", "'NaN'::DOUBLE", "'Infinity'::DOUBLE"])
def test_nonfinite_and_null_financial_rejection(field, bad):
    with duckdb.connect() as con:
        fields = ", ".join(f"sign::DOUBLE AS {name}" for name in FINANCIAL_FIELDS)
        con.execute(f"""CREATE TABLE eligible AS SELECT 1 AS VendorID,
            TIMESTAMP '2024-01-01' AS tpep_pickup_datetime,
            TIMESTAMP '2024-01-01 00:01' AS tpep_dropoff_datetime,
            1 AS PULocationID, 2 AS DOLocationID, 1.0 AS trip_distance,
            1 AS passenger_count, 1 AS payment_type, {fields}
            FROM (VALUES (1),(-1)) t(sign)""")
        con.execute(f"UPDATE eligible SET {field}={bad} WHERE fare_amount < 0")
        assert reconcile(con)["accepted_pairs"] == 0


@pytest.mark.parametrize("field", FINANCIAL_FIELDS)
@pytest.mark.parametrize("residual,accepted", [("0.009", 1), ("0.01", 0), ("0.011", 0)])
def test_decimal_cancellation(field, residual, accepted):
    with duckdb.connect() as con:
        fields = ", ".join(f"sign::DOUBLE AS {name}" for name in FINANCIAL_FIELDS)
        con.execute(f"""CREATE TABLE eligible AS SELECT 1 AS VendorID,
            TIMESTAMP '2024-01-01' AS tpep_pickup_datetime,
            TIMESTAMP '2024-01-01 00:01' AS tpep_dropoff_datetime,
            1 AS PULocationID, 2 AS DOLocationID, 1.0 AS trip_distance,
            1 AS passenger_count, 1 AS payment_type, {fields}
            FROM (VALUES (1),(-1)) t(sign)""")
        # Preserve opposite fare signs when fare itself is the tested component.
        con.execute(
            f"UPDATE eligible SET {field} = CASE WHEN fare_amount > 0 "
            f"THEN 10 + {residual} ELSE -10 END"
        )
        assert reconcile(con)["accepted_pairs"] == accepted


@pytest.mark.parametrize(
    "name",
    ["r3_excluded", "special_pickup", "SPECIAL_PICKUP", "start", "file_row_number", 'quoted"name'],
)
def test_source_shadowing_rejected(pipeline_inputs, tmp_path, name):
    path = pipeline_inputs.raw_data_dir / "yellow_tripdata_2024-11.parquet"
    table = pq.read_table(path)
    if name.lower() == "special_pickup":
        index = table.schema.get_field_index("PULocationID")
        table = table.set_column(index, "PULocationID", pa.array([264, 264]))
    if name == "r3_excluded":
        from datetime import datetime

        third = table.slice(1).to_pydict()
        third["tpep_pickup_datetime"] = [datetime(2024, 11, 3, 2, 30)]
        table = pa.concat_tables([table, pa.Table.from_pydict(third, schema=table.schema)])
    shadow = [False] * len(table)
    if name == "r3_excluded":
        shadow[-1] = True
    pq.write_table(table.append_column(name, pa.array(shadow)), path)
    before = file_digest(path)
    with pytest.raises(DataValidationError, match="unsupported"):
        preprocess(pipeline_inputs, 2024, [11], tmp_path / "output")
    assert not (tmp_path / "output").exists()
    assert file_digest(path) == before


@pytest.mark.parametrize(
    "field", ["RatecodeID", "store_and_fwd_flag", "tpep_dropoff_datetime", "trip_distance"]
)
def test_isolated_missing_metadata(pipeline_inputs, tmp_path, field):
    path = pipeline_inputs.raw_data_dir / "yellow_tripdata_2024-11.parquet"
    table = pq.read_table(path).append_column("RatecodeID", pa.array([1, 1]))
    table = table.append_column("store_and_fwd_flag", pa.array(["N", "N"]))
    index = table.schema.get_field_index(field)
    values = table.column(field).to_pylist()
    values[1] = None
    table = table.set_column(index, field, pa.array(values, type=table.schema.field(index).type))
    pq.write_table(table, path)
    output = preprocess(pipeline_inputs, 2024, [11], tmp_path / "run", policies=("baseline",))
    manifest = json.loads((output / "manifest.json").read_text())
    assert manifest["months"][0]["quality"]["missing_metadata"] == 1
    assert manifest["months"][0]["counts"]["baseline"] == 2


def test_baseline_dependencies_and_calendar_candidates(pipeline_inputs, tmp_path):
    from flowcast.preprocessing.inputs import discover_inputs

    path = pipeline_inputs.raw_data_dir / "yellow_tripdata_2024-11.parquet"
    table = pq.read_table(path).drop(
        [
            "extra",
            "mta_tax",
            "tip_amount",
            "tolls_amount",
            "improvement_surcharge",
            "congestion_surcharge",
            "Airport_fee",
            "cbd_congestion_fee",
        ]
    )
    pq.write_table(table, path)
    output = preprocess(pipeline_inputs, 2024, [11], tmp_path / "run", policies=("baseline",))
    assert verify(output)["baseline"] == 2
    with pytest.raises(DataValidationError):
        preprocess(pipeline_inputs, 2024, [11], tmp_path / "r3")
    pq.write_table(table.select(["tpep_pickup_datetime", "PULocationID"]), path)
    assert discover_inputs(path.parent, 2024, [11])[0].rows == 2
    (path.parent / "yellow_tripdata_2024-13.parquet").touch()
    with pytest.raises(DataValidationError, match="Invalid source period"):
        discover_inputs(path.parent, 2024, [11])


@pytest.mark.parametrize("policies", [("baseline",), ("r3",), ("baseline", "r3")])
def test_policy_verification(pipeline_inputs, tmp_path, policies):
    path = preprocess(pipeline_inputs, 2024, [11], tmp_path / "run", policies=policies)
    assert verify(path)["input"] == 2


@pytest.mark.parametrize("corruption", ["utc_count", "missing_key", "mask", "hash", "manifest"])
def test_verifier_rejects_corruption(pipeline_inputs, tmp_path, corruption):
    path = preprocess(pipeline_inputs, 2024, [11], tmp_path / "run")
    manifest_path = path / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    target = path / "r3/2024-11/utc.parquet"
    if corruption == "manifest":
        manifest["months"][0]["counts"]["r3"] += 1
    elif corruption == "hash":
        manifest["artifact_hashes"]["r3/2024-11/utc.parquet"] = "bad"
    else:
        table = pq.read_table(target)
        if corruption == "missing_key":
            table = table.slice(1)
        else:
            column = "pickup_count" if corruption == "utc_count" else "target_available"
            index = table.schema.get_field_index(column)
            values = [0] * len(table) if column == "pickup_count" else [True] * len(table)
            table = table.set_column(
                index, column, pa.array(values, type=table.schema.field(index).type)
            )
        pq.write_table(table, target)
        # Also challenge source-derived verification after an attacker updates both hashes.
        digest = file_digest(target)
        manifest["artifact_hashes"]["r3/2024-11/utc.parquet"] = digest
        manifest["months"][0]["files"]["r3/2024-11/utc"] = digest
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        verify(path)


def test_competing_destination_is_preserved(pipeline_inputs, tmp_path, monkeypatch):
    from pathlib import Path

    destination = tmp_path / "run"
    original = Path.mkdir

    def competing(path, *args, **kwargs):
        if path == destination:
            original(path)
            (path / "sentinel").write_text("other writer")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "mkdir", competing)
    with pytest.raises(FileExistsError):
        preprocess(pipeline_inputs, 2024, [11], destination)
    assert (destination / "sentinel").read_text() == "other writer"
    assert not (destination / "manifest.json").exists()


def test_rename_failure_has_no_completion_manifest(pipeline_inputs, tmp_path, monkeypatch):
    from pathlib import Path

    original = Path.rename
    destination = tmp_path / "run"

    def fail(path, target):
        if Path(target).parent == destination:
            raise OSError("injected rename failure")
        return original(path, target)

    monkeypatch.setattr(Path, "rename", fail)
    with pytest.raises(OSError, match="injected"):
        preprocess(pipeline_inputs, 2024, [11], destination)
    assert destination.exists()
    assert not (destination / "manifest.json").exists()
