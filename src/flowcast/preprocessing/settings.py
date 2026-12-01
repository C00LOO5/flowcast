"""Configuration for the preprocessing pipeline."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from flowcast.config import DATA_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR

ReconciliationPolicy = Literal["baseline", "r3"]


@dataclass(frozen=True)
class PreprocessingSettings:
    """Runtime configuration for preprocessing."""

    raw_data_dir: Path = RAW_DATA_DIR
    processed_data_dir: Path = PROCESSED_DATA_DIR
    temp_dir: Path = DATA_DIR / "tmp"

    timezone: str = "America/New_York"
    reconciliation_policy: ReconciliationPolicy = "baseline"

    memory_limit: str = "4GB"
    threads: int = 4

    def __post_init__(self) -> None:
        """Validate configuration values."""
        if self.timezone != "America/New_York":
            raise ValueError("Current source contract requires America/New_York.")
        if self.threads < 1:
            raise ValueError("Thread count must be at least 1.")

        if not self.memory_limit.strip():
            raise ValueError("Memory limit must not be empty.")

        if self.reconciliation_policy not in ("baseline", "r3"):
            raise ValueError(f"Unsupported reconciliation policy: {self.reconciliation_policy}")
