"""Workspace-scoped immutable runtime configuration."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from flowcast.config import PROJECT_ROOT


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    workspace: Path = PROJECT_ROOT
    catalog_path: Path = Path(__file__).resolve().parents[2] / "runtime-catalog.json"
    roots: dict[str, str] = {
        "processed": "data/processed",
        "raw": "data/raw",
        "reference": "data/reference",
    }
    temp_relative: str = "data/tmp/phase05"
    memory_limit: str = "1GB"
    sql_threads: int = Field(default=2, ge=1, le=4)
    spill_bytes: int = Field(default=1024**3, ge=1024)
    cache_bundles: int = Field(default=8, ge=3, le=8)
    read_concurrency: int = Field(default=2, ge=1, le=2)
    row_limit: int = Field(default=50000, ge=1, le=50000)
    hourly_hours: int = Field(default=744, ge=1, le=744)
    operation_budget_seconds: float = Field(default=60, gt=0, le=300)
    default_version: Literal["full-2025", "original-2025-jan-aug"] = "full-2025"
    serve_frontend: bool = True
    operations_origins: tuple[str, ...] = ("http://127.0.0.1:8000",)

    @model_validator(mode="after")
    def scoped(self):
        from urllib.parse import urlsplit

        for origin in self.operations_origins:
            parsed = urlsplit(origin)
            if (
                parsed.scheme != "http"
                or parsed.hostname not in ("127.0.0.1", "localhost", "::1")
                or parsed.username
                or parsed.password
                or parsed.path
                or parsed.query
                or parsed.fragment
            ):
                raise ValueError("Exact loopback HTTP origins required")
        if not self.memory_limit.strip():
            raise ValueError("Memory limit required")
        for value in [*self.roots.values(), self.temp_relative]:
            safe_path(self.workspace, value)
        return self


def safe_path(root, relative):
    """Reject traversal and links before following any configured artifact path."""
    root = Path(root).absolute()
    rel = Path(relative)
    if rel.is_absolute() or not rel.parts or any(p in ("..", ".") for p in rel.parts):
        raise ValueError("Invalid relative artifact path")
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink() or current.is_junction():
            raise ValueError("Artifact links are unsupported")
    resolved = current.resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("Artifact path escaped root")
    return resolved
