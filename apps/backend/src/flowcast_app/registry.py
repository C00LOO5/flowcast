"""Validated original/full-year bundle adapters without fitting or publication."""

import json
import threading
from collections import OrderedDict

import numpy as np
import pandas as pd

from flowcast.forecasting.ml_data import verify_identity
from flowcast.forecasting.ml_inference import frozen_model, load_freeze, load_model
from flowcast.forecasting.models import Fitted
from flowcast_app.config import safe_path
from flowcast_app.errors import unavailable

ORIGINAL = "original-2025-jan-aug"
FULL = "full-2025"
CUTOFF = {
    ORIGINAL: pd.Timestamp("2025-09-01T04:00:00Z"),
    FULL: pd.Timestamp("2026-01-01T05:00:00Z"),
}
EARLIEST = {
    ORIGINAL: pd.Timestamp("2025-11-01T03:00:00Z"),
    FULL: pd.Timestamp("2026-01-01T04:00:00Z"),
}


class Registry:
    def __init__(self, catalog):
        self.catalog = catalog
        self.cache, self.statistics = OrderedDict(), {}
        self.lock = threading.RLock()
        self.hits, self.misses = 0, 0
        self.config = None

    def freeze(self):
        self.catalog.require("freeze")
        if self.config is None:
            self.config, self.original_root = load_freeze(
                self.catalog.path("freeze-completion").parent
            )
        return self.config

    def get(self, version, key):
        identity = f"{version}-{key}"
        with self.lock:
            self.catalog.require(identity)
            if identity in self.cache:
                self.hits += 1
                self.cache.move_to_end(identity)
                return self.cache[identity]
            self.misses += 1
            config = self.freeze()
            reference = self.catalog.verify("reference")
            if version == ORIGINAL:
                model = frozen_model(config, self.original_root, key, reference)
            else:
                index = json.loads(self.catalog.verify("refitted-index").read_text())
                if (
                    set(index["models"]) != set(config["models"])
                    or index["freeze_sha256"] != self.catalog.entries["freeze"].sha256
                ):
                    raise unavailable(identity)
                item, frozen = index["models"][key], config["models"][key]
                root = self.catalog.path("refitted-index").parent.parent
                model = load_model(safe_path(root, item["path"]), reference)
                data = model.manifest["fitting"]["dataset"]
                scopes = data["input_provenance"]["publications"]
                if (
                    model.digest != item["manifest_sha256"]
                    or model.manifest["configuration"] != item["configuration"]
                    or item["configuration"] != frozen["configuration"]
                    or model.manifest["artifact_hashes"]["transform.json"]
                    != item["transform_sha256"]
                    or data["feature_contract"] != config["feature_contract"]
                    or data["role"] != "training"
                    or pd.Timestamp(data["fit_end"]) != CUTOFF[FULL]
                    or pd.Timestamp(data["fit_start"]) != pd.Timestamp("2025-01-01T05:00:00Z")
                    or len(scopes) != 1
                    or scopes[0]["periods"] != [f"2025-{m:02}" for m in range(1, 13)]
                    or scopes[0]["manifest_sha256"]
                    != self.catalog.entries["observations-2025"].sha256
                ):
                    raise unavailable(identity)
                if key.startswith("ML01"):
                    verify_identity(model.manifest["fitting"]["training_engine_source_identity"])
                model.selection_available_at = str(EARLIEST[FULL] + pd.Timedelta(hours=1))
            self.cache[identity] = model
            while len(self.cache) > self.catalog.settings.cache_bundles:
                self.cache.popitem(last=False)
            return model

    def fitted(self, version):
        with self.lock:
            self.catalog.require(f"statistics:{version}")
            if version not in self.statistics:
                with np.load(
                    self.catalog.verify(f"statistics-{version}"), allow_pickle=False
                ) as data:
                    if (
                        not np.array_equal(data["zones"], np.arange(1, 264))
                        or data["zone_mean"].shape != (263,)
                        or data["calendar_mean"].shape != (168, 263)
                    ):
                        raise unavailable(f"statistics:{version}")
                    mean, calendar = data["zone_mean"].copy(), data["calendar_mean"].copy()
                mean.flags.writeable = calendar.flags.writeable = False
                self.statistics[version] = Fitted(
                    mean, calendar, CUTOFF[version] - pd.Timedelta(hours=1)
                )
            return self.statistics[version]

    def close(self):
        self.cache.clear()
        self.statistics.clear()
