"""Immutable operational references from accepted training and January publications."""

import argparse
import hashlib
import json
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from flowcast.forecasting.features import build_features, feature_contract
from flowcast.preprocessing.settings import PreprocessingSettings
from flowcast_app.forecast import now
from flowcast_app.operations.events import digest, encoded, instant, stamp
from flowcast_app.operations.resources import Budgets
from flowcast_app.operations.statistics import SENTINELS, VERSION, bins, calendar_cells, histogram

ACTIVATION = instant("2026-02-02T05:00:00Z")
JAN_START = pd.Timestamp("2026-01-01T04:00:00Z")
JAN_END = pd.Timestamp("2026-02-01T04:00:00Z")


def settings(services):
    return PreprocessingSettings(
        temp_dir=services.settings.workspace / services.settings.temp_relative,
        memory_limit=services.settings.memory_limit,
        threads=services.settings.sql_threads,
    )


def distribution(values, times, horizon):
    definitions = [bins(values[:, z]) for z in range(263)]
    cells, _ = calendar_cells(times, horizon)
    counts = []
    for z, definition in enumerate(definitions):
        small = histogram(values[:, z], cells, definition)
        # Fixed width includes unused zero bins; no pseudocounts.
        counts.append(np.pad(small, ((0, 0), (0, 12 - small.shape[1]))).tolist())
    return {"bins": definitions, "counts": counts}


def cell_sums(frame, values, valid):
    cells, _ = calendar_cells(pd.DatetimeIndex(frame.origin_utc), int(frame.horizon_hours.iloc[0]))
    zones = frame.zone_id.to_numpy(dtype=int) - 1
    counts = np.zeros((263, 168), dtype=np.int64)
    sums = np.zeros((263, 168))
    selected = np.asarray(valid, dtype=bool) & np.isfinite(values)
    np.add.at(counts, (zones[selected], cells[selected]), 1)
    np.add.at(sums, (zones[selected], cells[selected]), np.asarray(values)[selected])
    return {"count": counts.tolist(), "sum": sums.tolist(), "rows": int(selected.sum())}


def build(services, version, budgets=None):
    end = pd.Timestamp("2026-01-01T05Z" if version == "full-2025" else "2025-09-01T04Z")
    panel, _ = services.observations.history(end - pd.Timedelta(hours=1), full=True)
    origins = panel.times
    values = np.empty((len(origins), 263, len(SENTINELS)), dtype=np.float32)
    for start in range(0, len(origins), 168):
        if budgets:
            budgets.check()
        batch = origins[start : start + 168]
        frame = build_features(panel, batch, 1, "F04", settings=settings(services))
        values[start : start + len(batch)] = (
            frame[list(SENTINELS)].to_numpy().reshape(len(batch), 263, 4)
        )
    path = services.catalog.verify("statistics-" + version)
    with np.load(path, allow_pickle=False) as data:
        groups = data["activity"].tolist()
    cohorts = {"all": list(range(263))}
    for label in sorted(set(services.observations.geography.Borough)):
        cohorts["borough:" + label] = np.flatnonzero(
            services.observations.geography.Borough.eq(label)
        ).tolist()
    for label in sorted(set(groups)):
        cohorts["activity:" + label] = [i for i, x in enumerate(groups) if x == label]
    result = {
        "version": VERSION,
        "model_version": version,
        "feature_contract": feature_contract("F04"),
        "feature_activation": instant(
            "2026-01-01T05Z" if version == "full-2025" else "2025-11-01T04Z"
        ),
        "prediction_activation": ACTIVATION if version == "full-2025" else None,
        "training_start": stamp(int(origins[0].value // 1000)),
        "training_end": stamp(int(end.value // 1000)),
        "cohorts": cohorts,
        "distributions": {},
        "errors": {},
        "coverage": None,
        "sources": {},
        "membership": {
            "training": (
                "complete UTC origins in declared training scope; preceding context in scope"
            ),
            "January": (
                "origin>=2026-01-01T04Z AND origin<2026-02-01T04Z; "
                "outcomes target_end<=2026-02-02T05Z"
            ),
        },
        "training_key_digest": digest(
            "reference-training-keys-v1", [version, [str(t) for t in origins], list(range(1, 264))]
        ),
    }
    for h in (1, 3, 6, 24):
        for i, sentinel in enumerate(SENTINELS):
            result["distributions"][f"feature/{sentinel}/{h}"] = distribution(
                values[:, :, i], origins, h
            )
    del values, panel
    if version == "full-2025":
        root = "phase04-stage-c-v1/generalization-v1"
        condition = "origin_utc>=? AND origin_utc<?"
        params = [JAN_START.to_pydatetime(), JAN_END.to_pydatetime()]
        for h in (1, 3, 6, 24):
            ref, key = services.evidence.read(
                root + f"/reference-h{h:02}.parquet", condition, params
            )
            result["sources"][key] = services.catalog.entries[key].sha256
            ref = ref.sort_values(["origin_utc", "zone_id"]).reset_index(drop=True)
            ml, key = services.evidence.read(
                root + f"/predictions-h{h:02}-ML03.parquet", condition, params
            )
            result["sources"][key] = services.catalog.entries[key].sha256
            ml = ml.sort_values(["origin_utc", "zone_id"]).reset_index(drop=True)
            if not ml[["origin_utc", "zone_id"]].equals(ref[["origin_utc", "zone_id"]]):
                raise ValueError("January reference support mismatch")
            released = (
                ref.target_available.to_numpy()
                & (
                    (ref.target_timestamp_utc + pd.Timedelta(hours=1))
                    <= pd.Timestamp(stamp(ACTIVATION))
                ).to_numpy()
            )
            actual = ref.actual.to_numpy(dtype=float, na_value=np.nan)
            times = pd.DatetimeIndex(ref.origin_utc.unique())
            for model, pred in [
                ("ML03", ml.prediction.to_numpy(dtype=float)),
                ("B05", ref.B05.to_numpy(dtype=float)),
            ]:
                result["distributions"][f"prediction/{model}/{h}"] = distribution(
                    pred.reshape(-1, 263), times, h
                )
                result["errors"][f"{model}/{h}"] = cell_sums(ref, np.abs(pred - actual), released)
            result["membership"][f"January/h{h}"] = {
                "rows": len(ref),
                "target_months": ref.target_timestamp_utc.dt.strftime("%Y-%m")
                .value_counts()
                .to_dict(),
                "released": int(released.sum()),
                "excluded_unavailable_or_unmatured": int((~released).sum()),
                "keys_digest": digest(
                    "january-keys-v1",
                    [[str(t), int(z)] for t, z in zip(ref.origin_utc, ref.zone_id, strict=True)],
                ),
            }
        u, key = services.evidence.read(root + "/quantile-intervals.parquet", condition, params)
        result["sources"][key] = services.catalog.entries[key].sha256
        ref, key = services.evidence.read(root + "/reference-h01.parquet", condition, params)
        u = u.sort_values(["origin_utc", "zone_id"]).reset_index(drop=True)
        ref = ref.sort_values(["origin_utc", "zone_id"]).reset_index(drop=True)
        if not u[["origin_utc", "zone_id"]].equals(ref[["origin_utc", "zone_id"]]):
            raise ValueError("U01 reference keys")
        actual = ref.actual.to_numpy(dtype=float, na_value=np.nan)
        included = (actual >= u.final_q10.to_numpy()) & (actual <= u.final_q90.to_numpy())
        valid = (
            ref.target_available.to_numpy()
            & u.interval_available.to_numpy()
            & (
                (ref.target_timestamp_utc + pd.Timedelta(hours=1))
                <= pd.Timestamp(stamp(ACTIVATION))
            ).to_numpy()
        )
        result["coverage"] = cell_sums(ref, included.astype(float), valid)
    for key in ("reference", "observations-2025", "statistics-" + version, "freeze"):
        services.catalog.verify(key)
        result["sources"][key] = services.catalog.entries[key].sha256
    for h in (1, 3, 6, 24):
        key = f"{version}-ML03-h{h:02}"
        services.catalog.verify(key)
        result["sources"][key] = services.catalog.entries[key].sha256
    result["identity"] = digest("operational-reference-v1", result)
    return result


def save(services, reference):
    root = services.operations_workspace.root / "references" / reference["identity"]
    root.mkdir(parents=True, exist_ok=False)
    raw = encoded(reference).encode()
    payload = zlib.compress(raw, 6)
    (root / "reference.zlib").write_bytes(payload)
    metadata = {
        "identity": reference["identity"],
        "model_version": reference["model_version"],
        "constructed_at_utc": now(),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "bytes": len(payload),
    }
    (root / "manifest.json").write_text(encoded(metadata), encoding="utf-8")
    return metadata


def load(root, version):
    candidates = []
    for p in (Path(root) / "references").glob("*/manifest.json"):
        m = json.loads(p.read_text(encoding="utf-8"))
        if m["model_version"] == version:
            candidates.append((p, m))
    if len(candidates) != 1:
        raise ValueError(
            "Exactly one pinned operational reference is required for this model version"
        )
    p, m = candidates[0]
    raw = (p.parent / "reference.zlib").read_bytes()
    if hashlib.sha256(raw).hexdigest() != m["sha256"]:
        raise ValueError("Reference byte integrity")
    result = json.loads(zlib.decompress(raw))
    identity = result.pop("identity")
    if digest("operational-reference-v1", result) != identity or identity != m["identity"]:
        raise ValueError("Reference logical identity")
    result["identity"] = identity
    return result


if __name__ == "__main__":
    from flowcast_app.config import Settings
    from flowcast_app.service import Services

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=["full-2025", "original-2025-jan-aug"], required=True)
    args = parser.parse_args()
    service = Services(Settings(temp_relative="data/tmp/phase06c-spill"))
    budgets = Budgets(
        service.operations_workspace.root,
        service.settings.workspace / service.settings.temp_relative,
        service.settings.workspace,
    )
    budgets.start()
    try:
        with service.resources.admit(heavy=True):
            result = save(service, build(service, args.version, budgets))
            result["resources"] = budgets.close()
            print(encoded(result), flush=True)
    finally:
        budgets.close()
        service.close()
