"""Versioned causal features, shared by historical batches and single-origin inference."""

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from flowcast.forecasting.protocol import TIMEZONE
from flowcast.preprocessing.database import preprocessing_connection
from flowcast.preprocessing.settings import PreprocessingSettings

FEATURE_VERSION = "phase04-features-v1"
LAGS = (0, 1, 2, 3, 5, 23, 47, 167)
WINDOWS = (3, 6, 24, 168)
CATEGORIES = ("zone_id", "borough", "service_zone", "target_hour", "target_weekday")


@dataclass(frozen=True)
class Feature:
    name: str
    dtype: str
    units: str
    family: str
    formula: str
    lookback_hours: int
    missing: str = "Unavailable history remains missing"
    fitting_scope: str = "No target fitting; estimator transforms fit training samples only"


def registry(feature_set="F05"):
    """Expand the accepted registry in deterministic estimator-column order."""
    if feature_set not in ("F01", "F02", "F03", "F04", "F05"):
        raise ValueError("Unknown feature set")
    result = []

    def add(name, dtype, units, family, formula, lookback=0, missing=None):
        args = {} if missing is None else {"missing": missing}
        result.append(Feature(name, dtype, units, family, formula, lookback, **args))

    for name, dtype, formula in (
        ("zone_id", "int32", "Original mapped identifier"),
        ("borough", "string", "Reference Borough, preserving N/A"),
        ("service_zone", "string", "Reference service_zone, preserving N/A"),
        ("target_hour", "int8", "New York hour of origin+horizon"),
        ("target_weekday", "int8", "New York weekday, Monday=0"),
        ("target_weekend", "bool", "target_weekday>=5"),
    ):
        add(
            name,
            dtype,
            "category" if name in CATEGORIES else "indicator",
            "F01",
            formula,
            missing="Not missing; incompatible reference is an error",
        )
    for period, denominator in (("hour", 24), ("weekday", 7)):
        for trig in ("sin", "cos"):
            add(
                f"{period}_{trig}",
                "float32",
                "unitless",
                "F01",
                f"{trig}(2*pi*target_{period}/{denominator})",
                missing="Never missing",
            )
    for k in LAGS:
        add(f"lag_origin_{k}", "float32", "pickups/hour", "F02", f"y(origin-{k}h)", k)
    for d in (24, 168):
        add(
            f"seasonal_lag_{d}",
            "float32",
            "pickups/hour",
            "F02",
            f"y(target-{d}h), source<=origin",
            d - 1,
        )
    for w in WINDOWS:
        for stat in ("mean", "std"):
            add(
                f"rolling_{stat}_{w}",
                "float32",
                "pickups/hour",
                "F03",
                f"available-value {stat} over [origin-{w - 1}h,origin], population std",
                w - 1,
            )
        add(
            f"rolling_n_{w}",
            "int16",
            "observed hours",
            "F03",
            f"available positions in last {w} positions",
            w - 1,
            "0 if none",
        )
        add(
            f"rolling_fraction_{w}",
            "float32",
            "fraction",
            "F03",
            f"rolling_n_{w}/{w}",
            w - 1,
            "Always defined",
        )
    for k in LAGS:
        add(
            f"lag_missing_{k}",
            "bool",
            "indicator",
            "F03",
            f"lag_origin_{k} is null",
            k,
            "True for unavailable/outside grid",
        )
    for d in (24, 168):
        add(
            f"seasonal_missing_{d}",
            "bool",
            "indicator",
            "F03",
            f"seasonal_lag_{d} is null",
            d - 1,
            "True for unavailable/outside grid",
        )
    add(
        "observation_age_hours",
        "Int16",
        "hours",
        "F03",
        "origin-latest available source in [origin-671h,origin]",
        671,
    )
    add(
        "no_observation_672",
        "bool",
        "indicator",
        "F03",
        "no available source in [origin-671h,origin]",
        671,
        "Always defined",
    )
    for group in ("borough", "city"):
        for k in (0, 23, 167):
            add(
                f"geo_{group}_lag_{k}",
                "float32",
                "pickups/hour",
                "F04",
                f"complete {group} sum at origin-{k}h",
                k,
            )
        for w in (24, 168):
            add(
                f"geo_{group}_mean_{w}",
                "float32",
                "pickups/hour",
                "F04",
                f"mean of complete {group} sums in last {w} positions",
                w - 1,
            )
            add(
                f"geo_{group}_n_{w}",
                "int16",
                "observed aggregate hours",
                "F04",
                f"number of complete {group} sums in last {w} positions",
                w - 1,
                "0 if none",
            )
    add(
        "seasonal_four_week_mean",
        "float32",
        "pickups/hour",
        "F05",
        "mean available y(target-168*j hours), j=1..4",
        671,
    )
    add(
        "seasonal_four_week_n",
        "int8",
        "observed references",
        "F05",
        "available y(target-168*j hours), j=1..4",
        671,
        "0 if none",
    )
    return tuple(f for f in result if f.family <= feature_set)


def feature_contract(feature_set="F05"):
    return {
        "version": FEATURE_VERSION,
        "feature_set": feature_set,
        "history_positions": 672,
        "inclusive_bounds": "[origin-671h,origin]",
        "features": [asdict(f) for f in registry(feature_set)],
    }


def build_features(panel, origins, horizon=1, feature_set="F05", *, issued_at=None, settings=None):
    """Compute causal SQL windows. A batch is equivalent to independent bounded prefixes.

    No label/target-availability join occurs here. All windows end at their row's origin.
    An origin labelled 03:00 can first be issued at 04:00, not at 03:00.
    """
    definitions = registry(feature_set)
    origins = pd.DatetimeIndex(origins)
    if (
        horizon not in (1, 3, 6, 24)
        or origins.empty
        or origins.tz is None
        or str(origins.tz) != "UTC"
        or not origins.is_unique
        or not origins.is_monotonic_increasing
    ):
        raise ValueError("Ordered unique UTC origins and approved horizon required")
    if issued_at is not None and pd.Timestamp(issued_at) < origins[-1] + pd.Timedelta(hours=1):
        raise ValueError("Origin hour has not completed at issuance")
    positions = panel.times.get_indexer(origins)
    if panel.policy != "baseline" or np.any(positions < 0):
        raise ValueError("Baseline history and origins on its grid required")
    start, end = max(0, positions[0] - 671), positions[-1] + 1
    times = panel.times[start:end]
    if not times.equals(pd.date_range(times[0], times[-1], freq="h")):
        raise ValueError("History must preserve the complete elapsed UTC grid")
    z = len(panel.zones)
    values = panel.values[start:end]
    available = panel.available[start:end]
    if (
        values.shape != (len(times), z)
        or not np.array_equal(np.isfinite(values), available)
        or np.any(values[available] < 0)
        or not np.array_equal(available, panel.coverage[start:end] & ~panel.ambiguous[start:end])
        or len(set(panel.zones)) != z
    ):
        raise ValueError("Invalid observed count/mask or zone universe")
    geography = panel.geography.loc[panel.zones, ["Borough", "service_zone"]]
    if geography.isna().any().any():
        raise ValueError("Incomplete geographical metadata")
    source = pd.DataFrame(
        {
            "step": np.repeat(np.arange(len(times)), z),
            "zone_id": np.tile(panel.zones, len(times)),
            "y": values.reshape(-1),
            "borough": np.tile(geography.Borough, len(times)),
        }
    )
    expressions = []

    def lag(column, offset):
        return f"lag({column},{offset}) over (partition by zone_id order by step)"

    def window(w):
        return (
            f"(partition by zone_id order by step rows between {w - 1} preceding and current row)"
        )

    for k in LAGS:
        expressions.append(f"{lag('y', k)} as lag_origin_{k}")
    for d in (24, 168):
        expressions.append(f"{lag('y', d - horizon)} as seasonal_lag_{d}")
    for w in WINDOWS:
        for name, sql in (("mean", "avg"), ("std", "stddev_pop"), ("n", "count")):
            expressions.append(f"{sql}(y) over {window(w)} as rolling_{name}_{w}")
    expressions.append(
        f"step-max(case when y is not null then step end) over {window(672)} "
        "as observation_age_hours"
    )
    for group in ("borough", "city"):
        for k in (0, 23, 167):
            expressions.append(f"{lag(group + '_sum', k)} as geo_{group}_lag_{k}")
        for w in (24, 168):
            for name, sql in (("mean", "avg"), ("n", "count")):
                expressions.append(f"{sql}({group}_sum) over {window(w)} as geo_{group}_{name}_{w}")
    for j in range(1, 5):
        expressions.append(f"{lag('y', 168 * j - horizon)} as week_{j}")
    query = f"""
        with sums as (
            select *, case when count(y) over b=count(*) over b then sum(y) over b end
                as borough_sum,
                case when count(y) over c=count(*) over c then sum(y) over c end as city_sum
            from source window b as (partition by step,borough), c as (partition by step)
        ), features as (select step,zone_id,{",".join(expressions)} from sums)
        select * from features where step in (select step from requested) order by step,zone_id
    """
    settings = settings or PreprocessingSettings()
    with preprocessing_connection(settings) as connection:
        connection.register("source", source)
        connection.register("requested", pd.DataFrame({"step": positions - start}))
        result = connection.execute(query).fetchdf()
    result["origin_utc"] = times.take(result.pop("step").to_numpy(dtype=int))
    result["target_timestamp_utc"] = result.origin_utc + pd.Timedelta(hours=horizon)
    result["horizon_hours"] = np.int16(horizon)
    local = result.target_timestamp_utc.dt.tz_convert(TIMEZONE)
    result["target_hour"], result["target_weekday"] = local.dt.hour, local.dt.day_of_week
    result["target_weekend"] = result.target_weekday >= 5
    for period, denominator in (("hour", 24), ("weekday", 7)):
        angle = 2 * np.pi * result[f"target_{period}"] / denominator
        result[f"{period}_sin"], result[f"{period}_cos"] = np.sin(angle), np.cos(angle)
    result["borough"] = result.zone_id.map(geography.Borough)
    result["service_zone"] = result.zone_id.map(geography.service_zone)
    for w in WINDOWS:
        result[f"rolling_fraction_{w}"] = result[f"rolling_n_{w}"] / w
    for k in LAGS:
        result[f"lag_missing_{k}"] = result[f"lag_origin_{k}"].isna()
    for d in (24, 168):
        result[f"seasonal_missing_{d}"] = result[f"seasonal_lag_{d}"].isna()
    result["no_observation_672"] = result.observation_age_hours.isna()
    weeks = result[[f"week_{j}" for j in range(1, 5)]]
    result["seasonal_four_week_mean"] = weeks.mean(axis=1)
    result["seasonal_four_week_n"] = weeks.count(axis=1)
    for definition in definitions:
        result[definition.name] = result[definition.name].astype(definition.dtype)
    columns = ["origin_utc", "target_timestamp_utc", "horizon_hours"]
    return result[columns + [f.name for f in definitions]]
