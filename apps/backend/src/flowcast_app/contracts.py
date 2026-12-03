"""Versioned Pydantic wire contracts; scientific artifacts retain their own schemas."""

from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    StrictBool,
    StrictInt,
    model_validator,
)

from flowcast_app.data import hour, iso
from flowcast_app.errors import AppError

Version = Literal["original-2025-jan-aug", "full-2025"]
PointModel = Literal["B00", "B01", "B02", "B03", "B04", "B05", "B06", "ML01", "ML02", "ML03"]
Evidence = Literal["validation-2025", "A-2025", "B-2026"]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Zones(Contract):
    zone_id: StrictInt | None = Field(default=None, ge=1, le=263)
    all: StrictBool | None = None

    @model_validator(mode="after")
    def selection(self):
        if (self.zone_id is None) == (self.all is not True) or self.all is False:
            raise ValueError("Exactly one zone or all:true required")
        return self


def selections(models, horizons):
    if not 1 <= len(models) <= 3 or len(set(models)) != len(models):
        raise ValueError("One to three unique point models required")
    if not 1 <= len(horizons) <= 4 or len(set(horizons)) != len(horizons):
        raise ValueError("One to four unique horizons required")
    if not set(horizons) <= {1, 3, 6, 24}:
        raise AppError(
            422,
            "unsupported_horizon",
            "Choose supported elapsed UTC horizons.",
            allowed_horizons=[1, 3, 6, 24],
        )


class ForecastRequest(Contract):
    origin_utc: str
    model_version: Version
    model_ids: list[PointModel]
    horizons: list[StrictInt]
    zones: Zones
    include_uncertainty: StrictBool = False

    @model_validator(mode="after")
    def validate_request(self):
        self.origin_utc = iso(hour(self.origin_utc))
        selections(self.model_ids, self.horizons)
        if self.include_uncertainty and 1 not in self.horizons:
            raise AppError(422, "unsupported_horizon", "U01 uncertainty requires h1.")
        return self


class ZoneQuery(Contract):
    zone_id: int | None = Field(default=None, ge=1, le=263)
    all_zones: bool | None = None

    @model_validator(mode="after")
    def select(self):
        Zones(zone_id=self.zone_id, all=self.all_zones)
        return self


class ObservationQuery(ZoneQuery):
    start_utc: str
    end_utc: str
    aggregation: Literal["hour", "day", "month"] = "hour"


class ReplayQuery(ZoneQuery):
    evidence_id: Evidence
    origin_start_utc: str
    origin_end_utc: str
    model_ids: str
    horizons: str
    include_uncertainty: bool = False

    def parsed(self):
        models = self.model_ids.split(",")
        allowed = set(PointModel.__args__)
        if not set(models) <= allowed or any(not v.isdecimal() for v in self.horizons.split(",")):
            raise AppError(422, "invalid_request", "Unknown model or invalid horizon list.")
        horizons = [int(v) for v in self.horizons.split(",")]
        selections(models, horizons)
        if self.include_uncertainty and 1 not in horizons:
            raise AppError(422, "unsupported_horizon", "U01 uncertainty requires h1.")
        return models, horizons


class EvaluationQuery(Contract):
    evidence_id: Evidence
    horizon_hours: int
    model_id: Literal[
        "B00", "B01", "B02", "B03", "B04", "B05", "B06", "ML01", "ML02", "ML03", "U01"
    ]
    scoring_mode: Literal["final_common", "native_common", "final_own", "native_own", "uncertainty"]
    aggregation: Literal["pooled", "macro", "per_zone", "activity", "borough"]
    zone_id: int | None = Field(default=None, ge=1, le=263)
    group: str | None = Field(default=None, max_length=100)
    metric: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def valid(self):
        if self.horizon_hours not in (1, 3, 6, 24) or (
            self.model_id == "U01" and self.horizon_hours != 1
        ):
            raise AppError(422, "unsupported_horizon", "Unsupported evaluation horizon.")
        if (
            (self.model_id == "U01") != (self.scoring_mode == "uncertainty")
            or (self.zone_id is not None and self.aggregation != "per_zone")
            or (self.group is not None and self.aggregation not in ("activity", "borough"))
            or (self.aggregation in ("activity", "borough") and self.model_id != "U01")
        ):
            raise ValueError("Incompatible evaluation dimensions")
        return self


class PointRow(Contract):
    zone_id: int
    origin_utc: str
    logical_issued_at_utc: str
    horizon_hours: int
    target_start_utc: str
    target_end_utc: str
    model_id: PointModel
    model_version: Version
    model_identity_id: str
    model_bundle_sha256: str | None
    raw_prediction: FiniteFloat | None
    native_prediction: FiniteFloat | None
    prediction: FiniteFloat | None
    native_prediction_available: bool
    prediction_available: bool
    prediction_status: Literal["native", "fallback", "unavailable", "failed"]
    native_unavailable_reason: str | None
    failure_code: str | None
    clipped: bool | None
    constraint_version: str | None
    fallback_used: bool
    fallback_id: str | None
    history_timestamp_utc: str | None
    history_age_hours: int | None
    raw_failure_reason: str | None
    metadata_unavailable_reason: str | None
    target_available: None = None
    target_availability_reason: Literal["not_queried"] = "not_queried"
    provenance_id: str


class Quantiles(Contract):
    alphas: list[float]
    raw: list[FiniteFloat | None]
    constrained: list[FiniteFloat | None]
    final: list[FiniteFloat | None]


class UncertaintyRow(Contract):
    zone_id: int
    origin_utc: str
    logical_issued_at_utc: str
    target_start_utc: str
    target_end_utc: str
    horizon_hours: Literal[1] = 1
    model_id: Literal["U01"] = "U01"
    model_version: Version
    estimator_identity_ids: list[str]
    model_bundle_sha256: list[str]
    quantiles: Quantiles
    native_prediction_available: list[bool]
    interval_available: bool
    lower: FiniteFloat | None
    upper: FiniteFloat | None
    nominal_coverage: Literal[0.8] = 0.8
    calibration: Literal["none"] = "none"
    raw_crossing: bool | None
    raw_crossing_magnitude: FiniteFloat | None
    failure_code: str | None
    provenance_id: str


class ForecastData(Contract):
    points: list[PointRow]
    uncertainty: list[UncertaintyRow]


class ScheduleGap(Contract):
    model_id: PointModel
    horizon_hours: int
    origin_start_utc: str
    origin_end_utc: str
    reason: str


class Meta(Contract):
    model_config = ConfigDict(extra="allow")
    row_count: int
    provenance_ids: list[str]
    warnings: list[dict] = []
    schedule_gaps: list[ScheduleGap] = []


class Envelope[T](Contract):
    schema_version: Literal["phase05-api-v1"] = "phase05-api-v1"
    request_id: str
    generated_at_utc: str
    mode: str
    data: T
    meta: Meta


class ObservationRow(Contract):
    zone_id: int
    interval_start_utc: str
    interval_end_utc: str
    timestamp_local: str
    timezone: Literal["America/New_York"]
    pickup_count: int | None
    target_available: bool
    source_coverage_available: bool
    dst_ambiguous: bool
    availability_reason: str | None
    policy: Literal["baseline"]
    provenance_id: str


class AggregateRow(Contract):
    zone_id: int
    interval_start_utc: str
    interval_end_utc: str
    local_bucket: str
    expected_hours: int
    available_hours: int
    missing_hours: int
    available_pickup_sum: int | None
    pickup_count: int | None
    target_available: bool
    availability_reason: str | None
    policy: Literal["baseline"]
    provenance_ids: list[str]


class ZoneRow(Contract):
    zone_id: int
    zone_name: str
    borough: str
    service_zone: str
    geometry_available: bool


class UtcBounds(Contract):
    start_utc: str
    end_utc: str


class ModelVersionInfo(Contract):
    id: Version
    earliest_origin_utc: str
    fit_start_utc: str | None
    fit_end_utc: str | None
    selection_available_at_utc: str | None
    provenance_id: str | None
    models: dict[str, list[int]]


class EvidenceInfo(Contract):
    model_version: Version
    target_start_utc: str
    target_end_utc: str
    diagnostic: bool
    origin_ranges: dict[str, UtcBounds]
    evaluation_dimensions: dict | None


class CatalogData(Contract):
    catalog_sha256: str
    capabilities: list[dict]
    model_versions: list[ModelVersionInfo]
    evidence: dict[str, EvidenceInfo]
    defaults: dict[str, str]
    observation_bounds: UtcBounds
    model_bundles: dict[str, str]
    scientific_schemas: dict[str, str]
    limits: dict[str, int]
    qualifications: list[str]
    provenance_ids: list[str]


class MetricRow(Contract):
    evidence_id: Evidence
    model_version: Version
    model_id: str
    horizon_hours: int
    scoring_mode: str
    aggregation: str
    zone_id: int | None
    group: str | None
    metric: str
    value: FiniteFloat | None
    units: str
    undefined_reason: str | None
    sample_count: int
    zone_count: int | None
    excluded_zone_count: int | None
    support_id: str
    numerator: FiniteFloat | None
    denominator: FiniteFloat | None
    training_scale_id: str | None
    provenance_id: str
    supplement_provenance_id: str | None
    population_id: str | None = None
    population_name: str | None = None
