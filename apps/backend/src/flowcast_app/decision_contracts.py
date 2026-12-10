"""Bounded additive decision wire contracts; exact quantities use integer strings."""

from typing import Literal

from pydantic import Field, FiniteFloat, JsonValue, StrictInt, model_validator

from flowcast.decision.contracts import Epoch
from flowcast_app.contracts import Contract, Version
from flowcast_app.data import hour, iso
from flowcast_app.errors import AppError

Policy = Literal["P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "S01"]
ReadPolicy = Policy | Literal["H01"]
Scenario = Literal["D00", "D01", "D02", "D03", "D04", "D05", "D06", "D07"]


class DecisionRequest(Contract):
    origin_utc: str
    model_version: Version
    scenario_id: Scenario = "D00"
    policy_ids: list[Policy] = Field(min_length=1, max_length=8)
    horizon_hours: StrictInt = Field(default=1, ge=1, le=1)
    catalog_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")

    @model_validator(mode="after")
    def valid(self):
        if len(set(self.policy_ids)) != len(self.policy_ids):
            raise ValueError("Unique logical policies required")
        self.origin_utc = iso(hour(self.origin_utc))
        try:
            Epoch(hour(self.origin_utc).to_pydatetime(), self.model_version)
        except ValueError as exc:
            raise AppError(409, "model_unavailable", "Model unavailable at issuance.") from exc
        return self


class ExactQuantity(Contract):
    numerator: str = Field(pattern=r"^-?\d+$")
    denominator: str = Field(pattern=r"^[1-9]\d*$")
    approximate: FiniteFloat


class DecisionVector(Contract):
    decision_id: str
    physical_policy_id: Policy
    logical_policy_ids: list[Policy]
    forecast_source: str
    input_id: str
    allocation: list[StrictInt] = Field(min_length=263, max_length=263)
    planning_objective: ExactQuantity
    planning_served: ExactQuantity
    adjustment: StrictInt
    adjustment_cost: ExactQuantity
    feasible: Literal[True]
    method: Literal["exact_marginal", "static", "constrained_proportional"]
    status: str
    runtime_seconds: FiniteFloat
    quantile_metadata: list[JsonValue]


class DecisionProvenance(Contract):
    id: str
    catalog_sha256: str
    model_version: Version
    scenario_id: Scenario
    reference_id: str
    algorithm: Literal["phase07-exact-marginal-v1"]
    source_mode: Literal["accepted_retained_h1"]
    artifact_sha256: dict[str, str]
    model_sha256: dict[str, str]
    source_commit: str | None
    source_dirty: bool | None
    source_sha256: dict[str, str]
    dependency_lock_sha256: dict[str, str]
    package_versions: dict[str, str]
    limitations: list[str]


class DecisionData(Contract):
    origin_utc: str
    logical_issued_at_utc: str
    target_start_utc: str
    target_end_utc: str
    computed_at_utc: str
    model_version: Version
    scenario_id: Scenario
    capacity: StrictInt
    adjustment_budget: StrictInt
    penalty: ExactQuantity
    zone_ids: list[StrictInt]
    reference_allocation: list[StrictInt]
    decisions: list[DecisionVector]
    failures: dict[str, str]
    aliases: dict[str, str]
    provenance: DecisionProvenance


class DecisionCapabilities(Contract):
    control_token: str
    catalog_sha256: str
    policies: dict[str, str]
    aliases: dict[str, str]
    scenarios: dict[str, list[str]]
    periods: dict[str, list[str]]
    algorithm: str
    reference_solver_in_application: Literal[False]
    qualifications: list[str]


class ExperimentDescriptor(Contract):
    id: str
    manifest_sha256: str
    configuration_sha256: str
    completed: Literal[True]
    physical_decisions: int
    aliases: dict[str, str]
    scenario_id: Scenario
    physical_policy_ids: list[ReadPolicy]
    noncausal: bool
    target_start_utc: str | None
    target_end_utc: str | None
    configuration: JsonValue


class DecisionResultsQuery(Contract):
    start_utc: str
    end_utc: str
    scenario_id: Scenario = "D00"
    policy_id: ReadPolicy = "P06"
    support_mode: Literal["primary", "point_only"] = "primary"
    zone_id: int | None = Field(default=None, ge=1, le=263)
    limit: int = Field(default=1000, ge=1, le=5000)
    offset: int = Field(default=0, ge=0, le=50000)

    @model_validator(mode="after")
    def bounded(self):
        if self.support_mode == "point_only" and self.policy_id in ("P07", "P08", "S01", "H01"):
            raise ValueError("Point-only support excludes quantile policies")
        start, end = hour(self.start_utc), hour(self.end_utc)
        hours = (end - start).total_seconds() / 3600
        if not 0 < hours <= 744 or hours * (1 if self.zone_id else 263) > 50000:
            raise ValueError("Narrow selection to <=744 hours and <=50000 total selected rows")
        self.start_utc, self.end_utc = iso(start), iso(end)
        return self


class RetrospectiveTotals(Contract):
    decision_id: str
    adjustment: StrictInt
    cost: ExactQuantity
    utility: ExactQuantity
    actual_total: StrictInt
    capacity: StrictInt
    served_total: StrictInt
    unserved_total: StrictInt
    unused_total: StrictInt
    coverage_undefined_reason: Literal["zero_requests"] | None


class RetrospectiveZone(Contract):
    served: StrictInt
    unserved: StrictInt
    unused: StrictInt


class RetrospectiveEvaluation(Contract):
    primary_reason: str | None
    point_reason: str | None
    support_id: str | None
    comparison_reason: str | None
    comparison_mode: Literal["primary", "point_only"]
    comparison_support_id: str
    totals: RetrospectiveTotals | None
    zone: RetrospectiveZone | None


class RetrospectiveRow(Contract):
    origin_utc: str
    logical_policy_id: ReadPolicy
    physical_policy_id: ReadPolicy
    zone_id: int
    allocation: int
    decision_id: str
    planning_objective: ExactQuantity
    adjustment: int
    evaluation: RetrospectiveEvaluation


class DecisionResults(Contract):
    experiment_id: str
    scenario_id: Scenario
    total_selected_rows: int
    next_offset: int | None
    rows: list[RetrospectiveRow]


class DecisionMeta(Contract):
    row_count: int
    provenance_ids: list[str] = []
    warnings: list[str] = []


class DecisionEnvelope[T](Contract):
    schema_version: Literal["phase07-decision-api-v1"] = "phase07-decision-api-v1"
    simulation: Literal[True] = True
    mode: Literal["synthetic_capacity_allocation"] = "synthetic_capacity_allocation"
    request_id: str
    generated_at_utc: str
    data: T
    meta: DecisionMeta
