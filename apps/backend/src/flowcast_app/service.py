"""Application lifecycle and readiness snapshot."""

from flowcast_app.catalog import Catalog
from flowcast_app.data import Artifacts, Observations
from flowcast_app.decision_service import Decisions
from flowcast_app.errors import AppError
from flowcast_app.evidence import EvidenceRepository
from flowcast_app.forecast import Forecasts
from flowcast_app.operations.state import Workspace
from flowcast_app.registry import Registry
from flowcast_app.resources import Resources


class Services:
    def __init__(self, settings):
        self.settings = settings
        self.catalog = Catalog(settings)
        self.operations_workspace = Workspace(settings.workspace)
        self.resources = Resources(settings)
        self.registry = Registry(self.catalog)
        self.capabilities = self.catalog.statuses()
        self.observations = self.forecasts = None
        try:
            self.observations = Observations(self.catalog, self.resources)
            self.forecasts = Forecasts(self.catalog, self.registry, self.observations)
            self.registry.get(settings.default_version, "ML03-h01")
            self.registry.fitted(settings.default_version)
        except (AppError, OSError, ValueError, KeyError):
            self.capabilities.append(
                {"id": "runtime_compatibility", "status": "invalid", "reason": "artifact_invalid"}
            )
        self.artifacts = Artifacts(self.catalog, self.resources)
        self.evidence = EvidenceRepository(self.catalog, self.artifacts)
        self.decisions = Decisions(self)

    def readiness(self):
        required = {
            "observations-2025",
            "observations-q1-2026",
            "freeze",
            "statistics:" + self.settings.default_version,
            self.settings.default_version + "-ML03-h01",
            "runtime_compatibility",
        }
        capabilities = [
            {**entry, "required_for_default": entry["id"] in required}
            for entry in self.capabilities
        ]
        present = {entry["id"] for entry in capabilities}
        for key in required - present - {"runtime_compatibility"}:
            capabilities.append(
                {
                    "id": key,
                    "required_for_default": True,
                    "status": "missing",
                    "reason": "artifact_missing",
                }
            )
        ready = all(
            entry["status"] == "ready" for entry in capabilities if entry["required_for_default"]
        )
        return {
            "status": "ready" if ready else "not_ready",
            "default_profile": self.settings.default_version,
            "capabilities": capabilities,
        }

    def close(self):
        self.registry.close()
        self.operations_workspace.close()
