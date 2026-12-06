"""Additive bounded simulation HTTP contracts, separate from accepted Phase05."""

from typing import Annotated, Literal

from pydantic import Field, StrictBool, StrictInt, model_validator

from flowcast_app.contracts import Contract, Version, ZoneQuery
from flowcast_app.data import hour, iso
from flowcast_app.operations.events import Configuration, instant

Identity = Annotated[str, Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_-]+$")]


class RunCreate(Contract):
    creation_id: Identity
    start_utc: str
    end_utc: str
    model_version: Version = "full-2025"
    horizons: list[StrictInt] = [1, 3, 6, 24]
    include_uncertainty: StrictBool = True
    scenario: Literal["none", "duplicates", "delays", "outage", "drops", "invalid"] = "none"
    seed: StrictInt = 6002

    def configuration(self):
        return Configuration(
            instant(iso(hour(self.start_utc))),
            instant(iso(hour(self.end_utc))),
            self.model_version,
            tuple(self.horizons),
            self.include_uncertainty,
            self.seed,
            self.scenario,
        )

    @model_validator(mode="after")
    def valid(self):
        self.configuration()
        return self


class RunCommand(Contract):
    command_id: Identity
    expected_state_revision: StrictInt = Field(ge=0)
    action: Literal["start", "pause", "resume", "step", "stop"]
    speed: StrictInt = 0

    @model_validator(mode="after")
    def pace(self):
        if self.speed not in (0, 1, 60, 3600):
            raise ValueError("Unsupported pace")
        return self


class AlertAction(Contract):
    command_id: Identity
    expected_alert_revision: StrictInt = Field(ge=0)
    note: str = Field(min_length=1, max_length=500)


class Suppression(AlertAction):
    expires_at_simulated_utc: str


class PageQuery(Contract):
    limit: int = Field(default=1000, ge=1, le=5000)
    cursor: str | None = Field(default=None, max_length=4096)


class RunList(Contract):
    limit: int = Field(default=64, ge=1, le=64)
    status: (
        Literal[
            "paused",
            "running",
            "pausing",
            "stopping",
            "stopped",
            "completed",
            "failed",
            "initializing",
        ]
        | None
    ) = None


class PredictionQuery(ZoneQuery):
    origin_start_utc: str
    origin_end_utc: str
    model_ids: str
    horizons: str
    include_uncertainty: bool = False
    limit: int = Field(default=1000, ge=1, le=5000)
    cursor: str | None = Field(default=None, max_length=4096)

    def selected(self):
        models = self.model_ids.split(",")
        raw = self.horizons.split(",")
        if not models or len(set(models)) != len(models) or not set(models) <= {"ML03", "B05"}:
            raise ValueError("Unique supported point models required")
        if not raw or any(x not in ("1", "3", "6", "24") for x in raw) or len(set(raw)) != len(raw):
            raise ValueError("Unique supported horizons required")
        horizons = [int(x) for x in raw]
        if self.include_uncertainty and 1 not in horizons:
            raise ValueError("U01 requires h1")
        return models, horizons


class MetricQuery(PageQuery):
    family: Literal["feature", "prediction", "error", "coverage"]
    sentinel: str = Field(min_length=1, max_length=64)
    model: Literal["ML03", "B05", "U01"]
    horizon: int
    cohort: str = Field(default="all", min_length=1, max_length=128)
    window_end_start_utc: str
    window_end_end_utc: str
    revision: str = Field(default="latest", pattern=r"^(latest|all|[1-9][0-9]{0,17})$")
    scoring: Literal["final_own", "final_common", "native_own", "native_common"] = "final_common"
    aggregation: Literal["pooled", "macro", "per_zone"] = "pooled"


class AlertQuery(PageQuery):
    status: Literal["pending", "open", "resolved"] | None = None
    family: (
        Literal[
            "feature",
            "prediction",
            "error",
            "coverage",
            "delivery",
            "quality",
            "integrity",
            "inference",
            "heartbeat",
            "resource",
        ]
        | None
    ) = None
    after_sequence: int = Field(default=0, ge=0)
    history: bool = True


class OpsMeta(Contract):
    run_id: str | None = None
    state_revision: int | None = None
    simulation_spec_id: str | None = None
    simulated_now_utc: str | None = None
    row_count: int
    provenance_ids: list[str] = []
    warnings: list[dict] = []
    snapshot_id: str | None = None
    next_cursor: str | None = None


class OpsEnvelope[T](Contract):
    schema_version: Literal["phase06-operations-api-v1"] = "phase06-operations-api-v1"
    simulation: Literal[True] = True
    request_id: str
    generated_at_utc: str
    mode: Literal["operational_simulation"] = "operational_simulation"
    data: T
    meta: OpsMeta


class RunDescriptor(Contract):
    run_id: str
    state: str
    reason: str | None
    state_revision: int
    simulated_now_utc: str
    phase: int
    configuration: dict
    provenance: dict
    summary: dict


class ControlContext(Contract):
    control_token: str
    capabilities: list[str]


class LedgerRow(Contract):
    sequence: int
    identity: str
    payload: dict
