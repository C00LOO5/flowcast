"""Frozen experiment configuration; no model-specific file access."""

from dataclasses import dataclass
from pathlib import Path

from flowcast.config import DATA_DIR, PROCESSED_DATA_DIR

MODELS = tuple(f"B{i:02}" for i in range(7))
HORIZONS = (1, 3, 6, 24)
ALPHAS = (0.1, 0.3, 0.5, 0.7, 0.9, 1.0)
PROTOCOL_VERSION = "phase03-v1"


@dataclass(frozen=True)
class ForecastSettings:
    dataset: Path = PROCESSED_DATA_DIR / "phase02-remediation-2025-v1"
    temp_dir: Path = DATA_DIR / "tmp"
    memory_limit: str = "4GB"
    threads: int = 4

    def __post_init__(self):
        if self.threads < 1 or not self.memory_limit.strip():
            raise ValueError("Positive threads and a nonempty memory limit are required")
