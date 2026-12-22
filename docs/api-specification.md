# FlowCast API specification

## Decision API (Phase 07)

The decision endpoints live under `/api/v1/decisions` using schema `phase07-decision-api-v1` and mode `synthetic_capacity_allocation`. This section records the contract rules; the running server's OpenAPI schema (`/docs`) defines the exact request and response schemas. Every response sets `simulation = true` and keeps logical issuance/target timestamps separate from actual computation times. See the [optimization specification](decision-optimization-specification.md), [evaluation specification](decision-evaluation-specification.md), and [Phase 07 protocol](research/038-phase07-prospective-decision-protocol.md).

| Method and path | Input and bounds | Result |
|---|---|---|
| `GET /capabilities` | No body | Supported policies/aliases, `D00`–`D07`, model versions, periods, dependency status, and local control token (`<= 64 KiB`) |
| `POST /compute` | One exact origin, `h1`, known version/scenario, `1–8` unique logical policy IDs across all 263 zones, matching catalog SHA (`body <= 16 KiB`; `H01` excluded) | Single bounded compute returning immutable decision IDs/aliases, allocations, planning `F`/`A`, method/status/runtime, and provenance (no outcome input) |
| `GET /experiments` | Indexed completed publications only (`limit <= 64`) | Descriptors, freeze IDs, completion, and support status |
| `GET /experiments/{id}/results` | Known opaque ID, scenario/policy/time/zone filters, span `<= 744h`, population `<= 50,000` rows before materialization (`page <= 5,000`) | Allocations, retrospective evaluation, masks/reasons, support IDs, and separate logical vs. physical counts |
| `GET /provenance/{id}` | Known opaque decision or publication ID | Source, model, statistics, scenario, algorithm, lock identities, and caveats (`<= 64 KiB`) |

Requests cannot supply arbitrary paths, SQL, external URLs, uploads, custom resource limits, unconstrained decimal parameters, or future outcomes. Extra fields, duplicate policies, coerced Booleans/IDs, wrong horizons/versions, and out-of-scope origins fail before materialization. One compute returns at most `8 × 263 = 2,104` logical allocation rows without duplicating physical alias rows. The 50,000-row cap applies to the whole selected population across pages; oversized reads fail rather than truncate.

Success responses use the standard `request_id` / `generated_at_utc` / `data` / `meta` envelope, encoding exact rationals as integer-string numerators/denominators alongside finite display approximations (or null with a reason). Read endpoints never recompute decisions, and compute never queries future outcomes or launches a research run.

Mutations enforce loopback `Host`/`Origin`, `application/json`, and the per-start control token header. One worker runs at most one heavy operation globally under shared workspace ownership, so decision compute cannot overlap operational replay, inference, or admitted analytical reads. Busy requests return `429` with `Retry-After: 1` immediately, and admission stays held until native work finishes even if the client disconnects.

Error statuses: `422` for invalid schema, scenario, or oversized selection; `409` for model unavailability at issuance, incompatible context, or ownership conflict; `429` when busy; `503` for missing/invalid artifacts or dependencies, resource breaches, timeouts, or unverified solver results; `500` with generic text and a local diagnostic ID for unexpected failures (no stack traces or filesystem paths). Per-policy input failures are reported under `failures` when other requested policies can still finish; nothing is silently replaced with zero or `B05`, and no completed decision is returned or published for a failed policy. Incomplete publications without a verified `manifest.json` are excluded from `/experiments` and rejected with `404 experiment_incomplete`.

## Phase 06 verification record (2026-12-06)

The [initial review](research/034-phase06-independent-review.md) identified issues addressed in the [targeted remediation](research/035-phase06-targeted-remediation.md). The [follow-up verification](research/036-phase06-independent-remediation-verification.md) and [closure report](research/037-phase06-formal-acceptance.md) document the closed findings and integration checks in [PR 7](https://github.com/C00LOO5/flowcast/pull/7), with closing Git and CI IDs in `data/processed/phase06-closure-v1/completion-manifest.json`. The bounded `R02` evaluation reached 355/355 scheduled origins (original run paused at 355/672; `E9` finalized, `E10`–`E15` provisional). Recovery across separate SQLite WAL databases retains power-loss limitations.

## Phase 06 Operations contract

The `/api/v1/operations` endpoints use schema `phase06-operations-api-v1` and mode `operational_simulation`, sharing the same workspace host, state, and headless runner contracts as the CLI (`status`, `pause`, `stop`). See the [application specification](application-specification.md#phase-06-operations-view), [simulation specification](operational-simulation-specification.md), [monitoring specification](operational-monitoring-specification.md), and [ADR 028](architecture-decisions.md#adr-028).

### Envelope, types, and bounds

Success responses return `request_id`, `generated_at_utc` (actual wall time), `data`, and `meta` (`run_id` when scoped, `state_revision`, `simulation_spec_id`, `simulated_now_utc`, `row_count`, `provenance_ids`, `warnings`, plus `snapshot_id`/`next_cursor` when paged). Every run response sets `simulation = true`, and scientific values are finite or null with reasons.

Opaque IDs are server-issued URL-safe strings (1–128 chars), never filesystem paths. Request bodies are capped at 16 KiB with strict validation (no extra fields, coerced Booleans, duplicates, unknown query params, arbitrary SQL/paths, or uploads). Notes and reasons accept 1–500 chars; idempotency/command IDs accept 1–128 URL-safe chars.

Only one run may be active, with up to 64 indexed descriptors. Run config selects allowed model profile/version, horizons, optional `U01`, exact issuance/scored bounds, scenario preset, seed, and pacing; the server derives frozen identities, deadlines, and resource limits. The core profile runs `ML03` + `B05` (with `U01` enabled by default) across `h1`, `h3`, `h6`, and `h24`. The API requires explicit start and end bounds capped at 31 days; the headless CLI defaults to 7 days when no end time is supplied.

List limits default to 1,000 (max 5,000; descriptors max 64). Prediction queries enforce the 50,000-row total population cap and 744-hour span cap before materialization (one quantile triple counts as one interval row). Summary/state responses stay `<= 64 KiB`.

Cursors snapshot committed ledger high-water IDs, run revision, query hash, and sort order on the first page (predictions by origin/horizon/model/zone/kind; metrics and alerts by append-only sequence then ID). Tokens are authenticated with a per-start key, hold no SQLite read transaction, expire after 10 wall minutes (max 32 live snapshots per host), and invalidate on restart (`409 cursor_expired`; tampered/mismatched tokens return `422 invalid_cursor`).

### Endpoints

| Method and path | Request | Result |
|---|---|---|
| `GET /control-context` | No body; validated same-origin/`Host` | `no-store` per-start control token and local capabilities (`<= 4 KiB`) |
| `POST /runs` | `creation_id` + strict config | `201` paused descriptor (or original result on identical retry); never starts execution |
| `GET /runs` | Bounded status filter and limit | Retained descriptors without filesystem paths |
| `GET /runs/{id}` | Optional `detail=summary` (default) | State/reason/revision, clock/phase, IDs, limits, heartbeat/resources, counts, latest monitor state |
| `POST /runs/{id}/commands` | `command_id`, `expected_state_revision`, `action` (`start`/`pause`/`resume`/`step`/`stop`), optional pace | `202` durable command record (pending/applied); identical ID+body returns original result |
| `GET /runs/{id}/predictions` | `origin_start`/`end`, `model_ids`, `horizons`, `zone_id` or `all_zones`, `include_uncertainty`, `limit`/`cursor` | Immutable points/triples including unavailable/failed rows and snapshot provenance |
| `GET /runs/{id}/metrics` | Family/sentinel, `window_end` bounds, horizon/model/cohort/scoring/aggregation, `revision` (`latest` or exact ID), `limit`/`cursor` | Support, numerators/denominators, reference/threshold IDs, provisional/final revisions, and reasons |
| `GET /runs/{id}/alerts` | Optional status/family, sequence bounds, `limit`/`cursor` | Episodes, transitions, linked evidence, ack, suppression, resolution, and recurrence |
| `POST /runs/{id}/alerts/{alert}/acknowledgements` | `command_id`, `expected_alert_revision`, `note` | Durable acknowledgement without resolving the condition |
| `POST /runs/{id}/alerts/{alert}/suppressions` | `command_id`, `expected_alert_revision`, `reason`, `expires_at_simulated_utc` | Bounded suppression (`<= 7d`), immutable history, no deletion of alert evidence |

Command and creation retries check payload hash before expected revision: identical retry returns the original result, mismatched body or stale revision returns `409 state_conflict`, and a second active run returns `409 active_run_conflict`. Preflight/integrity/resource failures return `503`, busy heavy capacity returns `429` (`Retry-After: 1`), bad selections return `422`, unknown IDs return `404`, bad `Host`/`Origin`/token returns `403 control_forbidden`, oversized bodies return `413`, and unexpected errors return `500` without paths or traces. No HTTP endpoint deletes, repairs, or restores databases.

### Local controls and responsiveness

The server binds only to `127.0.0.1`/`::1`, accepts only configured loopback `Host` names/ports, rejects forwarded-host overrides, and enables no permissive CORS. All writes require `application/json`, allowed `Host`, matching `Origin` when present (rejecting `null` and mismatches), and `X-FlowCast-Control`. The bootstrap endpoint returns the token in memory with `no-store` (never log it or put it in URLs or `localStorage`). Metadata and short SQLite summary reads stay responsive outside heavy admission while inference runs.

## Core API specification

Core endpoints use schema version `phase05-api-v1` (2026-12-03). Compiled UI routes and bounded `/assets/{filename}` sit outside the product schema; unknown routes and assets return `404` in the standard error envelope, and `405` keeps its `Allow` header. See the [application specification](application-specification.md) for UI/model rules and [ADR 022](architecture-decisions.md#adr-022) for bounds. Breaking changes require a new `/api/vN` major version; clients should tolerate additive fields.

### 1. Common types and conventions

Responses are UTF-8 `application/json` (geometry returns `application/geo+json`). Unknown request fields/parameters, duplicate list entries, and coerced values (`true` or `1.5` as integers) are rejected.

| Type | Definition |
|---|---|
| `UtcHour` | RFC 3339 with `Z` or `+00:00`, exact whole hour, normalized to `Z` |
| `UtcInstant` | RFC 3339 UTC instant (fractional seconds allowed for compute/publication times) |
| `ZoneId` | Integer `1–263`, preserving original TLC IDs |
| `ZoneSelection` | Exactly `{"zone_id": n}` or `{"all": true}` |
| `PointModelId` | `B00`–`B06`, `ML01`, `ML02`, `ML03` (`U01` is a separate uncertainty option) |
| `ModelVersion` | `original-2025-jan-aug` or `full-2025` |
| `EvidenceId` | `validation-2025`, `A-2025`, or `B-2026` (version implied by evidence) |
| `Horizon` | Integer `1`, `3`, `6`, or `24` elapsed UTC hours |
| `Digest` | 64 lowercase hex SHA-256 characters |
| `NullableNumber` | Finite JSON number or `null` (`NaN`/`Infinity` forbidden) |
| `PredictionStatus` | `native`, `fallback`, `unavailable`, or `failed` |
| `AvailabilityReason` | Stable code or `null`, e.g. `dst_ambiguous`, `source_coverage_unavailable`, `outside_observation_period`, `not_queried`, `missing_retained_key`, `artifact_missing`, `artifact_invalid`, `undefined_denominator` |

Ranges are half-open `[start, end)`. Observations filter by interval start; replay filters by **origin**, targeting `[origin + h, origin + h + 1h)`. Units are recorded pickups per zone-hour (integers for observations, unrounded reals for predictions/quantiles/errors/pinball/width; ratios for WAPE/coverage/crossing; dimensionless MASE). Positive signed error means `prediction - actual`.

Standard success envelope: `schema_version` (`"phase05-api-v1"`), `request_id`, `mode` (`metadata`, `observations`, `retained_replay`, `validation_diagnostics`, `computed_inference`, `evaluation`, or `provenance`), `generated_at_utc`, `data`, and `meta` (`row_count`, unique `provenance_ids`, `warnings`, plus endpoint-specific fields). Inference responses never query future actuals; the UI fetches actuals separately and joins on `(zone_id, target_start_utc)`.

### 2. Endpoints

| Method and path | Parameters / body | Successful data |
|---|---|---|
| `GET /health/live` | None | `{status: "live"}` and request ID (no data/model work) |
| `GET /health/ready` | None | Readiness object (`200`/`503`) |
| `GET /api/v1/catalog` | None (rejects any query param with `422`) | Capabilities, periods, limits, versions, model/horizon matrix, defaults, evidence IDs, catalog SHA |
| `GET /api/v1/zones` | Optional `borough`, `search` (1–100 chars) | `<= 263` metadata rows |
| `GET /api/v1/zones/geometry` | Optional exact known `geometry_version` | Verified GeoJSON `FeatureCollection`, `ETag`, and attribution |
| `GET /api/v1/observations` | Required `start_utc`, `end_utc`; `zone_id` or `all_zones=true`; `aggregation=hour\|day\|month` | Observation or aggregate rows |
| `GET /api/v1/replay` | Required `evidence_id`, `origin_start_utc`, `origin_end_utc`, `model_ids`, `horizons`; `zone_id` or `all_zones=true`; `include_uncertainty=false` | Retained point/uncertainty rows and `schedule_gaps` |
| `POST /api/v1/forecasts` | `ForecastRequest` | Computed point/uncertainty rows (no scientific publication written) |
| `GET /api/v1/evaluations` | Required `evidence_id`, `horizon_hours`, `model_id`, `scoring_mode`, `aggregation`; optional `zone_id`, `group`, `metric` | Accepted summary rows, support, and provenance |
| `GET /api/v1/provenance/{id}` | Opaque catalog-issued ID (`<= 128` chars) | Curated identity, scope, dependency, and caveat record |

`model_ids` (1–3 unique) and `horizons` (1–4 unique) are single comma-separated parameters. `borough` matches exact catalog values including literal `N/A`; `search` does case-insensitive substring matching on name or ID. Unknown enum values return `422`, missing catalog entries or unrecorded dimensions return `404`, and unavailable capabilities return `503`.

#### Health and catalog

`/health/ready` returns `{request_id, status, default_profile, capabilities}` (with `status` as `ready` or `not_ready`, and each capability marked `ready`, `missing`, `invalid`, `initializing`, or `disabled`). Default readiness needs `full-2025` observations, `ML03` `h1`, `B05`, and reference lookup; `503` returns the same readiness body so callers can see every capability. Busy inference never flips readiness to `not_ready`.

Catalog model versions include nullable `fit_start_utc`, `fit_end_utc`, `selection_available_at_utc`, and `provenance_id`. Each evidence record includes nullable `evaluation_dimensions` discovered from verified metric artifacts under bounded read admission (no absolute server paths).

#### Zones and geometry

Zone rows return `{zone_id, zone_name, borough, service_zone, geometry_available}`, keeping literal `N/A` and Newark ID `1` while rejecting `264` and `265`. Geometry returns a WGS84 GeoJSON `FeatureCollection` (`id = zone_id`, properties `zone_id`, `zone_name`, `borough`) plus top-level `geometry_version`, `source_sha256`, `derived_sha256`, `attribution`, and `provenance_id`. `ETag`/`If-None-Match` supports `304`. Missing geometry returns `503`; unknown requested version returns `404`.

#### Observations and aggregation

Hourly rows contain `zone_id`, `interval_start_utc`, `interval_end_utc`, offset-labeled `timestamp_local`, `timezone` (`"America/New_York"`), nullable `pickup_count`, `target_available`, `source_coverage_available`, `dst_ambiguous`, `availability_reason` (DST takes precedence over coverage), `policy` (`"baseline"`), and `provenance_id`. Endpoints outside catalog bounds return `409 observation_range_unavailable`.

Daily and monthly aggregations use `America/New_York` midnight boundaries (max 366 days and 50,000 rows), returning `expected_hours` (23/25 on DST days), `available_hours`, `missing_hours`, `available_pickup_sum` (partial subtotal, null if zero available hours), `pickup_count` (complete sum only, else null with `incomplete_bucket`), `target_available`, `availability_reason`, `policy`, and provenance IDs.

#### Replay

`evidence_id` fixes the model version and schedule (`validation-2025` returns `mode = "validation_diagnostics"` plus warning `selection_evidence_not_deployment_replay`). Origin spans are capped at 31 elapsed days. Mixed-horizon requests succeed when at least one horizon falls inside its eligible retained range; UI upper bounds use the latest eligible end, and `meta.schedule_gaps` lists exact boundary exclusions (`boundary_excluded`/`missing_retained_key`) without fabricating rows. Fields absent from older retained artifacts stay null with `metadata_unavailable_reason = "not_recorded_in_source"`.

#### Computed inference (`POST /api/v1/forecasts`)

Request fields: `origin_utc`, `model_version`, `model_ids` (1–3 unique point models), `horizons` (1–4 unique), `zones` (`ZoneSelection`), and optional `include_uncertainty` (default `false`; requires `1` in `horizons`). Preflight checks the row budget (`zones × (point_models × horizons + h1_interval_triples)`) before loading models or context. No `issued_at` input is accepted.

Temporal gates reject early origins with `409 model_unavailable_at_origin` (earliest: `2025-11-01T03:00:00Z` for `original-2025-jan-aug`, `2026-01-01T04:00:00Z` for `full-2025`), post-context origins with `409 origin_outside_history`, and missing grid positions with `409 insufficient_context` (null counts inside present rows remain valid).

`PredictionRow` includes `zone_id`, `origin_utc`, `logical_issued_at_utc`, `horizon_hours`, `target_start_utc`, `target_end_utc`, `model_id`, `model_version`, `model_identity_id`, nullable `model_bundle_sha256`, `raw_prediction`, `native_prediction`, `prediction`, `native_prediction_available`, `prediction_available`, `prediction_status`, `native_unavailable_reason`, `failure_code`, `clipped`, `constraint_version`, `fallback_used`, `fallback_id`, `history_timestamp_utc`, `history_age_hours`, `raw_failure_reason`, `metadata_unavailable_reason`, `target_available` (`null`), `target_availability_reason` (`"not_queried"`), and `provenance_id`. An unavailable or failed prediction remains a keyed row with `prediction = null`, `prediction_available = false`, and an explicit status (`unavailable` or `failed`), never zero. When any returned point row is unavailable or failed, the response still returns `200` and adds a `prediction_failures` warning in `meta.warnings` (row-level details stay on `data.points`; contract or artifact failures return `503`).

`UncertaintyRow` (separate from `PredictionRow`, `h1` only) returns `zone_id`, origin/issuance/target, `model_id = "U01"`, version, three alpha-ordered estimator identities/digests, `quantiles` (`alphas: [0.1, 0.5, 0.9]`, `raw`, `constrained`, `final`), per-quantile availability, `interval_available`, nullable `lower`/`upper`, `nominal_coverage: 0.8`, `calibration: "none"`, raw crossing flag/magnitude, `failure_code`, and `provenance_id`. When a triple fails (`interval_available = false`), `quantiles.final` is `[null, null, null]`, `lower` and `upper` are `null`, and `failure_code` is `"nonfinite_quantile_triple"`, while finite `raw` and `constrained` diagnostics and per-quantile native availability remain preserved.

#### Evaluation and provenance

Point `scoring_mode` accepts `final_common`, `native_common`, `final_own`, or `native_own`; `U01`/`h1` accepts `uncertainty`. `aggregation` accepts `pooled`, `macro`, or `per_zone`, plus stored `activity` and `borough` for `U01`. `group` selects one stored group (rejected on other aggregations), `zone_id` narrows `per_zone`, and `metric` narrows to one accepted metric ID.

Point metrics: `mae`, `rmse`, `wape`, `mase`, `mean_signed_error`. `U01` metrics: `coverage`, `mean_width`, `mean_pinball`, `raw_pinball_q10|q50|q90`, `final_pinball_q10|q50|q90`, `raw_crossing_count`, `raw_crossing_rate`, `raw_crossing_magnitude_mean`, `postprocessed_crossing_count`, and stored `scheduled`, `interval_available`, `available_q10|q50|q90`, and `negative_q10|q50|q90` counts. `MetricRow` adds nullable `population_id` and `population_name` so `available_target_predictions` stays distinct from A/B pooled `all_finite_predictions` (`finite_triples`, `raw_crossing_count_all_finite`, `raw_crossing_rate_all_finite` from `uncertainty-populations.json`). Missing macro cells stay null (`not_recorded_in_source`), preserving `TD-16` supplement provenance without recomputing values.

`GET /api/v1/provenance/{id}` returns static curated records without absolute paths, credentials, or raw trip data (`404` unknown, `503` invalid). Per-request `context_provenance_ids` live inside response `meta`.

### 3. Bounds, counting, and backpressure

Both span (`<= 744` elapsed hours; `<= 366` days for daily/monthly aggregates) and population (`<= 50,000` rows, one interval triple = one row) apply independently before loading full data. Exceeding either returns `422 query_span_exceeded` or `422 query_population_exceeded` instead of truncating. At maximum, `POST /api/v1/forecasts` returns `263 × 3 × 4 = 3,156` point rows plus `263` `h1` intervals (`3,419` rows).

At most two reads or one inference run at a time, never overlapping; busy requests immediately return `429` with `Retry-After: 1`. Metadata and health bypass heavy gates. Client disconnects do not cancel native DuckDB/LightGBM work or release admission early.

### 4. Errors

All ordinary errors return `X-Request-ID` and this envelope (`429` adds `Retry-After`):

```json
{
  "schema_version": "phase05-api-v1",
  "request_id": "example-invalid-origin",
  "error": {
    "code": "model_unavailable_at_origin",
    "message": "The selected model version is unavailable at this logical issuance.",
    "details": {
      "origin_utc": "2025-12-31T23:00:00Z",
      "logical_issued_at_utc": "2026-01-01T00:00:00Z",
      "earliest_origin_utc": "2026-01-01T04:00:00Z",
      "model_version": "full-2025"
    }
  }
}
```

| Status | Meaning and representative codes |
|---|---|
| `200` | Success, including ordinary null counts and explicit unavailable predictions |
| `304` | Validated geometry unchanged (no body) |
| `404` | Unknown resource or unrecorded evidence (`resource_not_found`, `evidence_not_recorded`) |
| `409` | Temporal/data conflict (`model_unavailable_at_origin`, `insufficient_context`, `origin_outside_history`, `observation_range_unavailable`) |
| `422` | Bad shape/type/enum, unknown field, or exceeded limit (`invalid_request`, `unsupported_horizon`, `query_population_exceeded`, `query_span_exceeded`) |
| `429` | Admission busy (`capacity_exceeded`; `Retry-After: 1`) |
| `503` | Missing/invalid capability or resource breach (`capability_unavailable`, `resource_limit_exceeded`) |
| `500` | Unexpected failure (`internal_error`; generic text, local log only) |

### 5. Representative examples (illustrative only)

`POST /api/v1/forecasts` request:

```json
{
  "origin_utc": "2026-01-02T03:00:00Z",
  "model_version": "full-2025",
  "model_ids": ["ML03"],
  "horizons": [1],
  "zones": {"zone_id": 1},
  "include_uncertainty": false
}
```

Illustrative `200` response (values show schema only; `0.0` is not a claimed model output):

```json
{
  "schema_version": "phase05-api-v1",
  "request_id": "example-success",
  "mode": "computed_inference",
  "generated_at_utc": "2026-12-03T12:00:00Z",
  "data": {
    "points": [{
      "zone_id": 1,
      "origin_utc": "2026-01-02T03:00:00Z",
      "logical_issued_at_utc": "2026-01-02T04:00:00Z",
      "horizon_hours": 1,
      "target_start_utc": "2026-01-02T04:00:00Z",
      "target_end_utc": "2026-01-02T05:00:00Z",
      "model_id": "ML03",
      "model_version": "full-2025",
      "model_identity_id": "full-2025-ML03-h01",
      "model_bundle_sha256": "49443aac5868c865c212151a58ce8186993b41b875a7bde2af08aea79f6b7a88",
      "raw_prediction": 0.0,
      "native_prediction": 0.0,
      "prediction": 0.0,
      "native_prediction_available": true,
      "prediction_available": true,
      "prediction_status": "native",
      "native_unavailable_reason": null,
      "failure_code": null,
      "clipped": false,
      "constraint_version": "phase04-nonnegative-v1",
      "fallback_used": false,
      "fallback_id": null,
      "history_timestamp_utc": null,
      "history_age_hours": null,
      "raw_failure_reason": null,
      "metadata_unavailable_reason": null,
      "target_available": null,
      "target_availability_reason": "not_queried",
      "provenance_id": "full-2025-ML03-h01"
    }],
    "uncertainty": []
  },
  "meta": {
    "row_count": 1,
    "provenance_ids": ["full-2025-ML03-h01", "observations-2025", "observations-q1-2026"],
    "context_provenance_ids": ["observations-2025", "observations-q1-2026"],
    "warnings": [],
    "origin_utc": "2026-01-02T03:00:00Z",
    "logical_issued_at_utc": "2026-01-02T04:00:00Z",
    "computation_started_at_utc": "2026-12-03T12:00:00Z",
    "computation_completed_at_utc": "2026-12-03T12:00:00Z",
    "history_start_utc": "2025-12-05T04:00:00Z",
    "history_end_utc": "2026-01-02T04:00:00Z",
    "observation_source_max_utc": "2026-01-02T03:00:00Z",
    "unknown_category_counts": {},
    "requested_zones": [1],
    "returned_zones": [1],
    "assumption": "Retrospective timely completed-hour observations; not live TLC data."
  }
}
```

Unavailable DST observation (`GET /api/v1/observations?start_utc=2025-11-02T05:00:00Z&end_utc=2025-11-02T06:00:00Z&zone_id=1`):

```json
{
  "schema_version": "phase05-api-v1",
  "request_id": "example-missing",
  "mode": "observations",
  "generated_at_utc": "2026-12-03T12:00:00Z",
  "data": [{
    "zone_id": 1,
    "interval_start_utc": "2025-11-02T05:00:00Z",
    "interval_end_utc": "2025-11-02T06:00:00Z",
    "timestamp_local": "2025-11-02T01:00:00-04:00",
    "timezone": "America/New_York",
    "pickup_count": null,
    "target_available": false,
    "source_coverage_available": true,
    "dst_ambiguous": true,
    "availability_reason": "dst_ambiguous",
    "policy": "baseline",
    "provenance_id": "observations-2025"
  }],
  "meta": {"row_count": 1, "provenance_ids": ["observations-2025"], "warnings": []}
}
```

Unsupported horizon (`422`):

```json
{
  "schema_version": "phase05-api-v1",
  "request_id": "example-horizon",
  "error": {
    "code": "unsupported_horizon",
    "message": "Choose supported elapsed UTC horizons.",
    "details": {"horizons": [2], "allowed_horizons": [1, 3, 6, 24]}
  }
}
```

Missing optional geometry (`503`):

```json
{
  "schema_version": "phase05-api-v1",
  "request_id": "example-geometry",
  "error": {
    "code": "capability_unavailable",
    "message": "Validated geographical boundaries are unavailable.",
    "details": {"capability_id": "geometry", "reason": "artifact_missing"}
  }
}
```

## Decision integration notes

The `/api/v1/decisions` namespace supports lossless completed `v1` and `v2` publications only; incomplete runs and arbitrary paths are rejected. Compute validates requests before acquiring shared workspace ownership, excludes active nonterminal operational runs, and holds ownership through native work even after client cancellation. Full TypeScript and JSON schemas are exported directly from OpenAPI (`scripts/export_application_contracts.py`). See [integration report 041](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/041-phase07-checkpoint-c-integration.md).
