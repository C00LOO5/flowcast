"""Typed final prediction/scoring rows; label joins occur only after prediction."""

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

UTC = pa.timestamp("us", tz="UTC")
PREDICTION = pa.schema(
    [
        ("zone_id", pa.int32()),
        ("origin_utc", UTC),
        ("target_timestamp_utc", UTC),
        ("horizon_hours", pa.int16()),
        *[(c, pa.float64()) for c in ("raw_prediction", "native_prediction", "prediction")],
        *[
            (c, pa.bool_())
            for c in (
                "clipped",
                "native_prediction_available",
                "prediction_available",
                "fallback_used",
            )
        ],
        *[
            (c, pa.string())
            for c in (
                "fallback_id",
                "prediction_status",
                "failure_code",
                "constraint_version",
                "model_id",
                "experiment_id",
                "model_bundle_sha256",
                "freeze_sha256",
                "input_policy",
                "target_policy",
                "schema_version",
                "split",
            )
        ],
    ]
)
EVALUATION = pa.schema(
    list(PREDICTION)
    + [
        ("actual", pa.int64()),
        ("target_available", pa.bool_()),
        ("source_coverage_available", pa.bool_()),
        ("dst_ambiguous", pa.bool_()),
        ("mase_scale", pa.float64()),
        ("activity_group", pa.string()),
        ("borough", pa.string()),
        *[
            (c, pa.bool_())
            for c in (
                "native_support",
                "final_support",
                "common_native_support",
                "common_final_support",
            )
        ],
        *[
            (c, pa.float64())
            for c in (
                "signed_error",
                "absolute_error",
                "squared_error",
                "native_signed_error",
                "native_absolute_error",
                "native_squared_error",
            )
        ],
    ]
)


def scoring_rows(prediction, reference):
    result = prediction.copy()
    for column in (
        "actual",
        "target_available",
        "source_coverage_available",
        "dst_ambiguous",
        "mase_scale",
        "activity_group",
        "borough",
        "common_native_support",
        "common_final_support",
    ):
        result[column] = reference[column].to_numpy()
    actual = reference.actual.to_numpy(dtype=float, na_value=np.nan)
    for prefix, column in (("", "prediction"), ("native_", "native_prediction")):
        error = prediction[column].to_numpy() - actual
        result[prefix + "signed_error"] = error
        result[prefix + "absolute_error"] = np.abs(error)
        result[prefix + "squared_error"] = error**2
    result["native_support"] = (
        reference.target_available.to_numpy() & prediction.native_prediction_available.to_numpy()
    )
    result["final_support"] = (
        reference.target_available.to_numpy() & prediction.prediction_available.to_numpy()
    )
    return result


def write_rows(frame, path, schema):
    table = pa.Table.from_pandas(frame, schema=schema, preserve_index=False, safe=True)
    pq.write_table(table, path, compression="zstd", row_group_size=65536)
