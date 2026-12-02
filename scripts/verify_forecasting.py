"""Read-only output verification using SQL arithmetic separate from model implementations."""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from flowcast.forecasting.artifacts import verify_publication
from flowcast.forecasting.protocol import BOUNDS
from flowcast.forecasting.settings import HORIZONS, MODELS
from flowcast.preprocessing.database import preprocessing_connection
from flowcast.preprocessing.settings import PreprocessingSettings


def verify(directory, dataset=Path("data/processed/phase02-remediation-2025-v1")):
    started = time.perf_counter()
    directory = Path(directory)
    dataset = Path(dataset)
    result = verify_publication(directory)
    manifest = json.loads((directory / "manifest.json").read_text())
    split = manifest["split"]
    start, end = BOUNDS[split]
    hours = int((end - start) / pd.Timedelta(hours=1))
    paths = [str(directory / "evaluation" / stem) for stem in manifest["row_counts"]]
    with preprocessing_connection(PreprocessingSettings()) as con:
        con.execute("SET TimeZone='UTC'")
        con.read_parquet(paths).create_view("e")
        groups = con.execute("""SELECT input_policy,model_id,horizon_hours,count(*) AS n,
            count(*) FILTER(WHERE NOT target_available) AS missing,
            min(target_timestamp_utc) AS first,max(target_timestamp_utc) AS last,
            count(DISTINCT zone_id) AS zones FROM e GROUP BY ALL""").fetchdf()
        if len(groups) != 2 * len(MODELS) * len(HORIZONS):
            raise ValueError("Benchmark scope mismatch")
        for row in groups.itertuples():
            expected = (hours - row.horizon_hours + 1) * 263
            if (
                row.n != expected
                or row.zones != 263
                or row.missing != (526 if split == "test" else 0)
                or row.first != start + pd.Timedelta(hours=row.horizon_hours - 1)
                or row.last != end - pd.Timedelta(hours=1)
            ):
                raise ValueError("Canonical target scope/count mismatch")
        invalid = con.execute("""SELECT count(*) FROM e WHERE
            date_diff('hour',origin_utc,target_timestamp_utc)<>horizon_hours
            OR target_available<>(actual IS NOT NULL) OR actual<0
            OR native_prediction_available<>(native_prediction IS NOT NULL)
            OR prediction_available<>(prediction IS NOT NULL)
            OR prediction<0 OR NOT isfinite(prediction) OR NOT isfinite(native_prediction)
            OR fallback_used<>(fallback_id IS NOT NULL)
            OR (fallback_used AND native_prediction_available)
            OR prediction_status='failed'
            OR prediction_status NOT IN ('native','fallback','unavailable','failed')
            OR history_timestamp_utc>origin_utc
            OR history_age_hours<>date_diff('hour',history_timestamp_utc,origin_utc)
            OR abs(signed_error-(prediction-actual))>1e-8
            OR abs(absolute_error-abs(prediction-actual))>1e-8
            OR (signed_error IS NULL)<>(NOT(target_available AND prediction_available))
        """).fetchone()[0]
        if invalid:
            raise ValueError(f"Prediction/error invariants: {invalid}")
        duplicates = con.execute("""SELECT count(*) FROM (SELECT input_policy,model_id,
            horizon_hours,zone_id,target_timestamp_utc,count(*) n FROM e GROUP BY ALL
            HAVING n<>1)""").fetchone()[0]
        if duplicates:
            raise ValueError("Duplicate prediction keys")
        con.execute("""CREATE TEMP VIEW support AS SELECT
            horizon_hours,zone_id,target_timestamp_utc,
            bool_and(native_prediction_available AND target_available) AS native,
            bool_and(prediction_available AND target_available) AS final,
            count(DISTINCT actual) AS target_values FROM e GROUP BY ALL""")
        inconsistent = con.execute("""SELECT count(*) FROM e JOIN support USING
            (horizon_hours,zone_id,target_timestamp_utc) WHERE
            common_native_support<>native OR common_final_support<>final OR target_values>1
            OR native_support<>(native_prediction_available AND target_available)
            OR final_support<>(prediction_available AND target_available)""").fetchone()[0]
        if inconsistent:
            raise ValueError("Target or common support inconsistency")
        computed = con.execute("""WITH rows AS (
            SELECT *,native_prediction AS p,'native' AS mode,
                common_native_support AS included FROM e
            UNION ALL
            SELECT *,prediction AS p,'fallback_assisted' AS mode,
                common_final_support AS included FROM e)
            SELECT input_policy,model_id,horizon_hours,mode,count(*) AS n,
              avg(abs(p-actual)) AS mae,sqrt(avg((p-actual)*(p-actual))) AS rmse,
              sum(abs(p-actual))/nullif(sum(actual),0) AS wape,
              avg(abs(p-actual)/mase_scale) FILTER(WHERE mase_scale>0) AS mase,
              avg(p-actual) AS mean_signed_error
            FROM rows WHERE included GROUP BY ALL""").fetchdf()
        metrics = pd.read_parquet(directory / "metrics/all.parquet")
        published = metrics[
            (metrics.aggregation == "pooled") & (metrics.support_id == "paired_all_models")
        ]
        checked = 0
        for row in computed.itertuples():
            selected = published[
                (published.input_policy == row.input_policy)
                & (published.model_id == row.model_id)
                & (published.horizon_hours == row.horizon_hours)
                & (published.scoring_mode == row.mode)
            ]
            for name in ("mae", "rmse", "wape", "mase", "mean_signed_error"):
                stored = selected[selected.metric == name].value.iloc[0]
                if not np.isclose(stored, getattr(row, name), rtol=0, atol=1e-8, equal_nan=True):
                    raise ValueError("Pooled metric reconstruction mismatch")
                checked += 1
        sampled = 0
        for policy in ("baseline", "r3"):
            sources = [
                str(dataset / f"{policy}/2025-{month:02}/utc.parquet") for month in range(1, 13)
            ]
            con.complete()
            con.read_parquet(sources).create_view("inputs", replace=True)
            con.execute(
                """CREATE OR REPLACE TEMP TABLE means AS
                SELECT zone_id,avg(pickup_count) AS zone_mean
                FROM inputs WHERE timestamp_utc < ? GROUP BY zone_id""",
                [BOUNDS["training"][1]],
            )
            con.execute(
                """CREATE OR REPLACE TEMP TABLE buckets AS SELECT zone_id,
                isodow(timestamp_local) AS weekday,hour(timestamp_local) AS local_hour,
                avg(pickup_count) AS bucket_mean FROM inputs
                WHERE timestamp_utc < ? GROUP BY ALL""",
                [BOUNDS["training"][1]],
            )
            con.execute(
                """CREATE OR REPLACE TEMP TABLE sample AS SELECT * FROM e WHERE input_policy=?
                AND hash(model_id,zone_id,target_timestamp_utc,horizon_hours)%521=0""",
                [policy],
            )
            con.execute("""CREATE OR REPLACE TEMP VIEW latest AS SELECT s.*,
                i.pickup_count AS expected_native FROM
                (SELECT * FROM sample WHERE model_id IN ('B02','B06')) s
                ASOF LEFT JOIN (SELECT * FROM inputs WHERE pickup_count IS NOT NULL) i
                ON s.zone_id=i.zone_id AND s.origin_utc>=i.timestamp_utc""")
            if manifest["selection"]["selected_alpha"] != 1:
                raise ValueError(
                    "Independent closed-form SES control requires the selected alpha 1"
                )
            control = con.execute("""WITH expected AS (
                SELECT s.*,CASE s.model_id WHEN 'B00' THEN 0 WHEN 'B01' THEN z.zone_mean
                    WHEN 'B05' THEN b.bucket_mean ELSE i.pickup_count END AS expected_native
                FROM sample s LEFT JOIN means z USING(zone_id)
                LEFT JOIN buckets b ON s.zone_id=b.zone_id AND isodow(s.timestamp_local)=b.weekday
                    AND hour(s.timestamp_local)=b.local_hour
                LEFT JOIN inputs i ON s.zone_id=i.zone_id AND i.timestamp_utc=
                    s.target_timestamp_utc-CASE WHEN s.model_id='B03' THEN INTERVAL '24 hours'
                        ELSE INTERVAL '168 hours' END
                WHERE s.model_id NOT IN ('B02','B06')
                UNION ALL SELECT * FROM latest), resolved AS (
                SELECT x.*,CASE WHEN model_id IN ('B00','B01') THEN expected_native
                    WHEN model_id='B05' THEN coalesce(expected_native,z.zone_mean)
                    ELSE coalesce(expected_native,b.bucket_mean,z.zone_mean) END AS expected_final
                FROM expected x LEFT JOIN means z USING(zone_id)
                LEFT JOIN buckets b ON x.zone_id=b.zone_id AND isodow(x.timestamp_local)=b.weekday
                    AND hour(x.timestamp_local)=b.local_hour)
                SELECT count(*),count(*) FILTER(WHERE
                    (native_prediction IS NULL)<>(expected_native IS NULL)
                    OR abs(native_prediction-expected_native)>1e-8
                    OR (prediction IS NULL)<>(expected_final IS NULL)
                    OR abs(prediction-expected_final)>1e-8) FROM resolved""").fetchone()
            if control[1]:
                raise ValueError(f"Independent native/fallback forecast controls failed: {control}")
            sampled += control[0]
    return {
        **result,
        "verification_seconds": time.perf_counter() - started,
        "pooled_metric_checks": checked,
        "independent_forecast_sample": sampled,
        "scope": "2025 canonical keys, errors/support, pooled metrics and SQL forecast samples",
        "numeric_comparison_absolute_tolerance": 1e-8,
    }


if __name__ == "__main__":
    import sys

    print(json.dumps(verify(Path(sys.argv[1])), indent=2))
