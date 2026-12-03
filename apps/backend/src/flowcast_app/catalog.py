"""Explicit pinned artifact graph and verification-only local onboarding."""

import json
import shutil
from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field

from flowcast.preprocessing.storage import file_digest
from flowcast_app.config import safe_path
from flowcast_app.errors import AppError, unavailable


class Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    root: str
    path: str
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    role: str
    dependencies: list[str] = []
    metadata: dict = {}


class Catalog:
    def __init__(self, settings):
        self.settings = settings
        raw = json.loads(settings.catalog_path.read_text(encoding="utf-8"))
        if raw["version"] != "phase05-runtime-catalog-v1":
            raise ValueError("Unsupported runtime catalog")
        self.entries = {k: Entry.model_validate(v) for k, v in raw["entries"].items()}
        self.capabilities = raw["capabilities"]
        self.identity = file_digest(settings.catalog_path)
        self.verified = {}
        for key in self.entries:
            self.path(key)
            self._walk(key, set())
        for dependencies in self.capabilities.values():
            if not set(dependencies) <= self.entries.keys():
                raise ValueError("Unknown capability dependency")

    def _walk(self, key, ancestors):
        if key in ancestors or key not in self.entries:
            raise ValueError("Invalid catalog dependency graph")
        for child in self.entries[key].dependencies:
            self._walk(child, ancestors | {key})

    def path(self, key):
        item = self.entries[key]
        root = safe_path(self.settings.workspace, self.settings.roots[item.root])
        return safe_path(root, item.path)

    def verify(self, key):
        if key not in self.entries:
            raise unavailable(key, "artifact_missing")
        item, path = self.entries[key], self.path(key)
        for dependency in item.dependencies:
            self.verify(dependency)
        try:
            stat = path.stat()
            signature = (stat.st_size, stat.st_mtime_ns)
            if self.verified.get(key) != signature:
                if file_digest(path) != item.sha256:
                    raise ValueError("Artifact identity mismatch")
                self.verified[key] = signature
        except (OSError, ValueError) as exc:
            raise unavailable(
                key, "artifact_missing" if not path.exists() else "artifact_invalid"
            ) from exc
        return path

    def require(self, capability):
        if capability not in self.capabilities:
            raise AppError(404, "resource_not_found", "Unknown capability.")
        for key in self.capabilities[capability]:
            self.verify(key)

    def statuses(self):
        result = []
        for key in self.capabilities:
            try:
                self.require(key)
                status, reason = "ready", None
            except AppError as exc:
                reason = exc.details["reason"]
                status = "missing" if reason == "artifact_missing" else "invalid"
            result.append({"id": key, "status": status, "reason": reason})
        return result

    def provenance(self, key):
        if key not in self.entries:
            raise AppError(404, "resource_not_found", "Unknown provenance identity.")
        self.verify(key)
        entry = self.entries[key]
        metadata = dict(entry.metadata)
        for field in ("fit_start", "fit_end", "selection_available_at_utc"):
            if field in metadata:
                metadata[field] = (
                    datetime.fromisoformat(metadata[field])
                    .astimezone(UTC)
                    .isoformat()
                    .replace("+00:00", "Z")
                )
        return {
            "id": key,
            "role": entry.role,
            "sha256": entry.sha256,
            "parent_ids": entry.dependencies,
            **metadata,
        }

    def import_local(self, source_workspace):
        """Copy only verified catalog children, never replace an existing file."""
        sources = {}
        for key, entry in self.entries.items():
            source = safe_path(
                safe_path(source_workspace, self.settings.roots[entry.root]), entry.path
            )
            if not source.exists():
                continue
            if file_digest(source) != entry.sha256:
                raise unavailable(key)
            destination = self.path(key)
            if destination.exists() and file_digest(destination) != entry.sha256:
                raise unavailable(key)
            sources[key] = source
        copied = []
        # Completion markers are copied last; source records remain immutable.
        for key in sorted(sources, key=lambda k: self.entries[k].path.endswith("manifest.json")):
            source = sources[key]
            destination = self.path(key)
            if destination.exists():
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            with source.open("rb") as src, destination.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            if file_digest(destination) != self.entries[key].sha256:
                raise unavailable(key)
            copied.append(key)
        return {"copied": copied, "capabilities": self.statuses()}
