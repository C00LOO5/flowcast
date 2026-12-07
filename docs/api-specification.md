# FlowCast API specification

## Phase 07 Checkpoint A - planned additive decision contracts

**2026-12-06:** M07.1 specification only; the endpoints below are **not implemented**.
Owner authorized documentation/local commits, not API/runtime/solver work. Existing
Phase05/06 endpoints and their accepted schemas remain implemented and unchanged.

Proposed namespace `/api/v1/decisions`, schema `phase07-decision-api-v1`, mode
`synthetic_capacity_allocation`. Every response identifies simulation=true and distinguishes
logical issuance/target from actual computation. See the
[optimization specification](decision-optimization-specification.md),
[evaluation specification](decision-evaluation-specification.md) and
[protocol](research/038-phase07-prospective-decision-protocol.md).

| Method/path | Planned input and bound | Planned result |
|---|---|---|
| GET `/capabilities` | No body | Supported policies/aliases, D00-D07, model versions, periods and dependency capability; <=64KiB |
| POST `/compute` | One exact origin, h1, known version/scenario, <=8 unique logical policy IDs; all263 zones; optional U01 required by chosen policies; body<=16KiB | One explicit bounded computation, immutable logical decision IDs/alias references, allocations, planning F/A, method/status/runtime/provenance; no outcome input |
| GET `/experiments` | Server-indexed completed publications only, limit<=64 | Bounded descriptors/freeze identities and completion/support status |
| GET `/experiments/{id}/results` | Known opaque ID, scenario/policy/time/zone filters, selected span<=744 elapsed hours and population<=50,000 rows before materialization | Allocations/retrospective evaluation, masks/reasons/support IDs, distinct logical/physical counts |
| GET `/provenance/{id}` | Known opaque decision/publication ID | Versioned source/model/statistics/scenario/algorithm/lock identities, limitations; <=64KiB |

No arbitrary paths, SQL, external URLs, uploads, custom resource-limit overrides or future
outcomes in compute input. Accept canonical scenario IDs rather than unconstrained decimal
parameters. Reject extra/unknown fields, duplicate policies, coerced Booleans/IDs, wrong
horizon/version and out-of-scope origins before materialization. At most8*263=2,104 logical
allocation rows for one compute; physical alias rows are not duplicated in work/storage.
The existing50,000 total-selected-population bound cannot be bypassed by pagination.
Overlarge reads fail rather than truncate; clients narrow/split explicitly.

Success follows existing request_id/generated_at_utc/data/meta conventions, finite/null
display values with reasons, exact rational objective representation as documented strings,
input/decision/provenance IDs, algorithm version, aliases, warnings and method status.
Read endpoints never recompute decisions. Compute returns no retrospective outcomes;
those are retrieved separately from completed evaluations. Opening the view or retrieving
metadata never starts a research experiment. Single-epoch compute may use accepted retained
forecasts or explicit frozen inference, with source mode visible and causal contracts
unchanged. No long experiment/start/resume endpoint is proposed.

Reuse loopback Host/Origin checks, application/json and per-host-start control token for
POST; no permissive cross-origin writes, arbitrary paths or token logging/storage in URLs.
One worker, one heavy operation globally, shared admission/workspace ownership; decision
compute cannot overlap operational replay, inference or admitted analytical reads. Reject
busy work immediately429/Retry-After1; offload native blocking work. Hold admission until
native work ends despite client cancellation. Health/status remain responsive.

Errors use the existing bounded envelope:422 invalid schema/scenario/oversized selection;
409 model unavailable at issuance, incompatible context or operational ownership conflict;
429 busy admission;503 missing/invalid artifact or dependency, resource breach, timeout or
unverified solver result;500 unexpected internal failure with generic client text and local
diagnostic ID. Per-policy unavailable inputs/failures are explicit statuses in a compute
result when other requested policies can finish; none is silently replaced by zero/B05.
No completed decision is published for a failed policy. A reference numeric near-optimum
is not labelled exact/canonical. No stack traces or filesystem paths in API errors.

Later M07.7 must extend actual OpenAPI export, frontend runtime schemas and native route
allowlist, with tests for bounds, aliases, causality, errors, ownership and responsive health.
No accepted operational database, Phase06 runner, lock or scientific inference is modified
by this planned contract. Later endpoint implementation requires Checkpoint C approval.

## Phase 06 acceptance and closure record — 2026-12-06

The owner accepts independent verdict **A — Accept**, all six resolved findings and
M06.1–M06.10 technical evidence. Primary [PR7](https://github.com/C00LOO5/flowcast/pull/7)
merged regularly at `b2ba1c484ab2eaa0f9111a5623efcb14cf14ba09`. Exact PR run47645254213
and merged-main run47645934624 passed both platforms and the required frontend, OpenAPI,
lock and Linux browser gates. The 90% combined coverage gate is unchanged.

Controlled retention verification removed only 83 approved cache/empty paths,1,171,132
logical bytes; 106 other roots, all Git internals and all accepted evidence stay.
Protected332, B71, C318 with historical-source provenance, review133, remediation154,
focused44, all13 case databases and R02 prefixes131/308/332 verify. Ledger remains55/55.
Original R02 stays parked355/355 bounded and355/672 original,840285 predictions/1420 hashes
at C16 phase3; E9 final, E10–E15 provisional. Original317 origins/full-prefix drain and
original seven-day requirements remain deferred. No accepted experiment was resumed.
TD22 is mitigated for this workload; TD23's underlying memory pressure remains unresolved.
Separate-WAL power-loss and historical neutral-observation audit limitations remain.

Final administrative closure is attested by the write-once
`data/processed/phase06-closure-v1/completion-manifest.json` **only after** the small
closure-record PR and its final-main CI pass. Exact closing PR/head/merge/run identities
belong to that seal; this source record does not substitute for those checks. No Phase07
work is authorized; await the owner's next decision after closure.

[Independent acceptance036](research/036-phase06-independent-remediation-verification.md); [formal acceptance037](research/037-phase06-formal-acceptance.md).

Earlier dated checkpoints below retain their historical scope.

## Current status - M06.10 targeted remediation, not formal acceptance

The owner accepted the independent verdict C (reject pending material correction).
H1 and M1-M4 are under the authorized targeted-remediation gate; Phase06 is not formally
accepted. Revised M06.9 execution remains complete under protocol030: R02 is parked at
355/672 original origins (355/355 bounded),840285 records,1420 hashes, C16/phase3.
E9 is finalized; E10-E15 remain provisional. All13 revised cases completed; original
317 origins/full-prefix drain and original seven-day requirements remain deferred.
No R02 resume, experiment rerun or methodology/threshold/reference change is authorized.
TD22's accepted lossless refinement/envelope remains; TD23 is residual shared-headroom
debt, mitigated for the executed scope, not permanently resolved. See
[review034](research/034-phase06-independent-review.md) and
[remediation035](research/035-phase06-targeted-remediation.md).


## Checkpoint C additive operational implementation — 2026-12-04

Implemented namespace `/api/v1/operations`, schema `phase06-operations-api-v1`, mode
`operational_simulation`, simulation=true. GET control-context supplies an in-memory local
token. GET/POST runs list/create paused simulations; GET runs/{run} reads bounded summary;
POST runs/{run}/commands accepts idempotent command_id, expected_state_revision, action
and bounded speed. Reads remain available while the managed worker performs inference.
Predictions, metrics and alerts are bounded GET subresources; alerts support acknowledge
and suppress actions. OpenAPI is authoritative for strict fields/enums and maxima.

Prediction reads require bounded exact-hour origin span and bounded model/horizon/zone
population. Metric reads support family/sentinel/model/horizon/cohort/window and explicit
revision/scoring/aggregation selectors. Alert reads distinguish episode snapshots and
transition history. Pagination tokens authenticate query/run/high-water/revision, expire
after10 minutes, hold no read transaction, and have32 active snapshot capacity per host.
Restart invalidates tokens. Metadata readers are independently bounded by existing read
concurrency. Command conflicts return409; capacity429; resource admission503.

Control writes require exact configured loopback Host/Origin, JSON and X-FlowCast-Control;
16KiB body ceiling, forwarded-host rejection and no-store responses apply. Local token is
not authentication for remote deployment. No arbitrary paths/SQL/model upload or unbounded
inference. See generated frontend contracts and ADR028; earlier proposed text is historical.

## Checkpoint B implementation status — 2026-12-04

M06.1 is accepted. B implements shared host ownership and internal operational state/
runner contracts, plus trusted local headless status/pause/stop clients. Planned
Operations HTTP resources below remain design contracts for C. Actual OpenAPI export
is unchanged and verified; no new HTTP wire schema is exposed by B.

## Phase 06 Operations contract — M06.1 design

**2026-12-04:** Additive design only, pending Checkpoint A acceptance. The existing
ten phase05 endpoints/envelopes below remain unchanged and implemented; the following
endpoints do not exist yet. `/operations` becomes an explicit UI deployment route only
in M06.8. See [application](application-specification.md#phase-06-operations-view--m061-design),
[simulation](operational-simulation-specification.md) and
[monitoring](operational-monitoring-specification.md) contracts.

### Envelope, types and bounds

Namespace `/api/v1/operations`, schema_version `phase06-operations-api-v1`, mode
`operational_simulation`. Success: request_id, generated_at_utc (actual wall time),
data and meta with run_id (when scoped), state_revision, simulation_spec_id,
simulated_now_utc, row_count, provenance_ids, warnings, snapshot_id/next_cursor when
paged. Scientific values finite/null with explicit reasons. UTC instants and exact
hour origins/targets use accepted API types. Every run response includes simulation=true.
Error envelope uses the new schema identifier and existing request_id/error structure.

Opaque IDs are server-issued URL-safe strings, 1–128 characters, validated against the
workspace index; never filesystem paths. Strict JSON request models reject extra fields,
Boolean-to-integer/coerced IDs, duplicate models/horizons, unsupported versions and unknown
query parameters. Request body <=16 KiB, note/reason 1–500 characters, no arbitrary SQL,
paths, bundle/file uploads, external URLs or unbounded inference. Idempotency/command
IDs 1–128 URL-safe characters. Only the server chooses storage/artifact paths.

One active run, max64 indexed descriptors. Run configuration specifies allowed model
profile/version, horizons, optional U01, exact issuance/scored bounds, scenario preset,
seed and pacing; server derives frozen model/source/reference identities, deadlines and
limits from protocol, not client overrides. Core profile permits only ML03+B05 and U01;
default horizons all four, U01=true for primary control preset. Generic default run
length seven days, max31 days; the optional 31-day experiment still needs separate owner
approval. Duration/fault controls do not authorize any experiment outside the plan.

List limit default1000/max5000; descriptor listing max64. Point/uncertainty tabular queries
retain the 50000 total selected-population bound and <=744h selected span, both checked
before materialization. A quantile triple counts one interval row. Explicit model/horizon/
zone selection and origin bounds are required for prediction reads; metrics/alerts have
bounded window/filter keys. No silent truncation/automatic aggregation. Small summary/state
responses are <=64 KiB; return bounded counts/latest summaries, not complete histories.

Cursor snapshot freezes committed ledger high-water IDs, run revision, query hash and
sort order at first page. Sort predictions by origin, horizon, model identity, zone,
output kind; metric/alert histories by append-only sequence then ID. New writes do not
change this snapshot. Cursor is an opaque authenticated token using a per-host-start
key, bound to run/query/upper-bound, expires after 10 wall minutes, max32 live snapshots
per host. It must not pin a SQLite read transaction between requests. Expired/restarted
cursor=409 cursor_expired, mismatched/tampered=422 invalid_cursor; caller starts again.
Total selected population cannot be bypassed by paging. Clock/state in a page labels
its snapshot; current live state is retrieved separately.

### Endpoints

| Method and suffix | Request | Result |
|---|---|---|
| GET `/control-context` | No body; validated same-origin/Host | no-store per-start control token and allowed local capabilities, <=4 KiB; not a run-state read |
| POST `/runs` | creation_id + strict configuration | 201 paused descriptor after validated initialization, or stored creation result on identical retry; never starts execution |
| GET `/runs` | bounded status filter/limit | retained descriptors, no file paths |
| GET `/runs/{id}` | optional detail=`summary` (default) | state/reason/revision, clock/phase, source/model/reference IDs, limits, heartbeat/resources, counts and latest monitor state |
| POST `/runs/{id}/commands` | command_id, expected_state_revision, action=start/pause/resume/step/stop; optional allowed pace | 202 durable accepted control/result, with pending/applied state; same ID/body returns same logical result |
| GET `/runs/{id}/predictions` | origin_start/end, model_ids, horizons, zone_id or all_zones, include_uncertainty, limit/cursor | immutable points/triples including unavailable/failed rows and original snapshot/provenance |
| GET `/runs/{id}/metrics` | family/sentinel, window_end bounds, horizon/model/cohort/scoring/aggregation, revision=`latest` or exact ID, limit/cursor | support/numerators/denominators/reference/threshold IDs, provisional/final revisions and reasons |
| GET `/runs/{id}/alerts` | optional status/family, sequence bounds, limit/cursor | episodes/transitions, exact evidence, ack/suppression/resolution/recurrence |
| POST `/runs/{id}/alerts/{alert}/acknowledgements` | command_id, expected_alert_revision, note | durable acknowledgement; condition not resolved |
| POST `/runs/{id}/alerts/{alert}/suppressions` | command_id, expected_alert_revision, reason, expires_at_simulated_utc | suppression <=7d, immutable command history; no deletion of alert/evidence |

Run creation IDs follow command deduplication semantics: identical ID/body returns original
run; changed body=409. Bounded initialization is synchronous/off-event-loop with admission;
failure exposes a disabled reservation/result rather than an executable partial run.
Command payload hash is checked before expected revision for retries; new stale revision
or invalid transition=409 state_conflict. Competing active run=409 active_run_conflict.
Readiness/integrity/resource preflight=503; heavy capacity=429 with Retry-After1; malformed/
oversized selection=422; unknown entity=404; wrong Host/Origin/token=403 control_forbidden;
oversized body=413; unexpected error=500 without paths/trace. Acknowledgement/suppression
use equivalent idempotency/revision rules. No endpoint deletes/repairs/restores databases;
backup/restore are explicit local operator commands at safe boundaries.

### Local controls and responsiveness

Host binds only 127.0.0.1/::1; allow only exact configured loopback Host names/ports,
reject forwarded-host overrides. No permissive CORS. All mutations require application/json,
allowed Host and per-start unguessable control token header. Reject any explicit Origin
not equal to configured UI origin, including null. No-Origin clients still require token
and Host. Do not use wildcard Access-Control-Allow-Origin, URL tokens or untrusted
cross-origin credential paths. A same-origin bootstrap endpoint returns the in-memory
token with no-store and the same Host/Origin policy; never write it to logs/localStorage.
Read routes expose no arbitrary local paths or credential data. These are local request
protections, not authorization for remote deployment or multiuser access.

Token/bootstrap metadata is bounded and outside heavy admission. Short SQLite summary
reads and control receipt stay responsive while inference runs outside write transactions.
No control promises hard native cancellation. Polling, staleness and visibility behavior
follow the application specification. New operations must extend generated OpenAPI/types/
runtime validators together, without changing accepted phase05 modes or field meanings.

## Accepted Phase 05 API specification

**Version:** `phase05-api-v1`, 2026-12-03, M05.1. **Status:** Accepted at checkpoint A;
ten endpoints implemented locally in M05.4. This document defines their contract, while
checkpoint B verification records actual acceptance evidence.
Checkpoint C uses these same ten product endpoints. Compiled UI routes `/`, `/explore`,
`/forecast`, `/evidence` and bounded `/assets/{filename}` are deployment routes outside
the product API/OpenAPI schema. Unknown routes/assets return404 in the same error envelope;
405 retains the Allow header. No broad SPA fallback intercepts API errors or arbitrary files.
The [application specification](application-specification.md) owns model/artifact,
scientific and UI behavior. [ADR022](decisions/022-api-bounds-and-local-resources.md)
records bounds/resources. `/api/v1` versions product HTTP behavior independently from
existing scientific schema versions. Breaking field/meaning changes require a new API
major version; additive fields require clients to tolerate unknown response fields.

## 1. Common types and conventions

UTF-8 JSON, `application/json`, except successful geometry (`application/geo+json`).
OpenAPI must be generated from later Pydantic contracts and checked against this spec.
Reject unknown request fields/parameters, duplicates where uniqueness is required and
coercions such as `true` or `1.5` to an integer ID/horizon. No arbitrary SQL, paths,
bundle uploads, download operations or unbounded inference. Server file locations
never come from request parameters.

| Type | Definition |
|---|---|
| `UtcHour` | RFC3339 with `Z` or `+00:00`, exact whole hour, normalized response `Z`; reject naive/nonzero-offset/non-hour inference origins |
| `UtcInstant` | RFC3339 UTC instant, fractional seconds allowed for actual computation/publication times |
| `ZoneId` | Integer1–263; preserve original lookup IDs |
| `ZoneSelection` | Exactly `{"zone_id": n}` or `{"all": true}`; neither/mixed/false invalid |
| `PointModelId` | `B00`–`B06`, `ML01`, `ML02`, `ML03`; U01 is separate uncertainty option |
| `ModelVersion` | `original-2025-jan-aug` or `full-2025` |
| `EvidenceId` | `validation-2025`, `A-2025`, `B-2026`; version fixed by evidence |
| `Horizon` | Integer1,3,6,24 elapsed UTC hours |
| `Digest` | 64 lowercase hexadecimal SHA-256 characters |
| `NullableNumber` | Finite JSON number or null; NaN/Infinity forbidden |
| `PredictionStatus` | `native`, `fallback`, `unavailable`, `failed` |
| `AvailabilityReason` | Stable code or null; examples `dst_ambiguous`, `source_coverage_unavailable`, `outside_observation_period`, `not_queried`, `missing_retained_key`, `artifact_missing`, `artifact_invalid`, `undefined_denominator` |

All range bounds are half-open `[start,end)`. Hourly observation ranges filter interval
start; replay ranges filter **origin**, not target. The target interval is always
`[origin+h,origin+h+1h)`. Units: observations integer recorded pickups; predictions and
quantiles real recorded pickups per zone-hour, no rounding; error/pinball/width in those
units; WAPE/coverage/crossing are ratios, MASE dimensionless. Positive signed error is
prediction−actual. Local labels include numeric offset and timezone name separately.

Common JSON success envelope (geometry has its own form):

| Field | Type/meaning |
|---|---|
| `schema_version` | Literal `phase05-api-v1` |
| `request_id` | Opaque nonempty correlation string |
| `mode` | `metadata`, `observations`, `retained_replay`, `validation_diagnostics`, `computed_inference`, `evaluation`, `provenance` |
| `generated_at_utc` | Actual current response/computation instant, never simulated issuance |
| `data` | Endpoint-specific object/row array |
| `meta` | `row_count` integer>=0, `provenance_ids` unique strings, `warnings` code/message objects; optional endpoint-specific bounds/counts |

Every nullable scientific value has its relevant availability flag/reason. Do not equate
unknown target availability (not yet queried) with false. Observation metadata always
describes observations; prediction metadata describes model output. Inference responses
do not query future actuals. UI joins a separate observation response by exact zone/target
UTC key for retrospective comparison and retains its separate provenance.

## 2. Endpoints

| Method/path | Parameters/body | Successful data |
|---|---|---|
| GET `/health/live` | None | `{status: "live"}` and request ID; no data/model work |
| GET `/health/ready` | None | Readiness object described below;200/503 |
| GET `/api/v1/catalog` | None | Capabilities, periods, limits, versions, supported model/horizon matrix, default selections, evidence IDs and catalog identity |
| GET `/api/v1/zones` | Optional `borough`, `search` (1–100 characters) | <=263 metadata rows; no paging needed |
| GET `/api/v1/zones/geometry` | Optional exact known `geometry_version` | Verified FeatureCollection, ETag and attribution |
| GET `/api/v1/observations` | Required `start_utc`, `end_utc`; exactly `zone_id` or `all_zones=true`; `aggregation=hour` default, `day` or `month` | Observation or aggregate rows |
| GET `/api/v1/replay` | Required `evidence_id`, `origin_start_utc`, `origin_end_utc`, `model_ids`, `horizons`; exactly `zone_id` or `all_zones=true`; `include_uncertainty=false` | Retained point rows, optional uncertainty rows, explicit schedule gaps |
| POST `/api/v1/forecasts` | ForecastRequest below | Newly computed point/uncertainty rows; no scientific publication written |
| GET `/api/v1/evaluations` | Required `evidence_id`, `horizon_hours`, `model_id`, `scoring_mode`, `aggregation`; optional `zone_id`, `group`, `metric` | Accepted summary rows plus support/provenance |
| GET `/api/v1/provenance/{id}` | Opaque catalog-issued ID, max128 characters | Curated identity/scope/dependency/qualification record |

List query parameters `model_ids` and `horizons` are single comma-separated parameters
with unique values, not repeated parameters. Model IDs count B models as point models.
`model_ids` length1–3; horizons length1–4. Observation timezone/baseline policy is fixed,
not an arbitrary request setting. Borough values are exact catalog values (including
literal `N/A`); search is case-insensitive substring over zone name/ID, no regex/SQL.
Unknown borough/model/evidence/version values are422. Known missing catalog entries
or resources are404; known but unavailable capabilities are503.

### Health and catalog

`/health/live` returns200 while lightweight process handling works. `/health/ready`
returns `{request_id,status,default_profile,capabilities}` where `status` is `ready` or
`not_ready`. Each capability has `{id,required_for_default,status,reason}` with status
`ready`, `missing`, `invalid`, `initializing` or `disabled`. Default profile is
full-2025 observations + ML03 h1 + B05 + reference. Missing/invalid default dependencies
give503. Optional missing geometry/evidence/other models remain explicitly listed and
do not alone fail default health; final product acceptance still requires full features.
Readiness503 uses this object rather than the ordinary error envelope, so callers can
inspect all capabilities. Busy inference does not make an otherwise ready service unready.

Catalog includes original/current scientific schema versions, exact observation bounds,
retained horizon-specific origin ranges, diagnostic versus deployment-style evidence,
model bundle IDs/digests, fitting/selection cutoffs, reference identity, geometry status,
runtime compatibility status, defaults, active request limits and qualified capability
descriptions. Do not expose server absolute paths. Catalog metadata can describe missing
optional artifacts without loading them on every request.

### Zones and geometry

Zone row: `{zone_id:int, zone_name:string, borough:string, service_zone:string,
geometry_available:bool}`. Preserve lookup `N/A` literally. Zone1 Newark remains present;
264/265 are rejected. No coordinates are fabricated from names.

Geometry is GeoJSON FeatureCollection with stable integer feature `id=zone_id`, Polygon
or MultiPolygon coordinates WGS84 lon/lat and properties `zone_id`, `zone_name`, `borough`.
Foreign top-level members `geometry_version`, `source_sha256`, `derived_sha256`, `attribution`
and `provenance_id` identify it. ETag is derived identity; If-None-Match can return304
without body after validated startup. The canonical derived hash refers to retained
asset bytes, not a hash of the response with self-referential metadata. Geometry is one
fixed <=263-feature asset, not governed by the tabular50000-row budget. Missing validated
geometry gives503; unknown requested geometry version404.

### Observations and aggregation

Hourly row fields, all required:

| Fields | Type/meaning |
|---|---|
| `zone_id`, `interval_start_utc`, `interval_end_utc` | ZoneId, UtcHour, UtcHour; end=start+1h |
| `timestamp_local`, `timezone` | Offset-labelled RFC3339 local start, literal `America/New_York` |
| `pickup_count` | Nonnegative integer or null |
| `target_available`, `source_coverage_available`, `dst_ambiguous` | Boolean accepted masks |
| `availability_reason` | Null for available, else explicit reason (DST takes precedence over coverage) |
| `policy`, `provenance_id` | Literal `baseline`, opaque verified source entry |

Require hourly endpoints on exact hours. `start<end`, within the catalog observation
bounds; outside bounds gives409 `observation_range_unavailable`, never fabricated zero
rows. A separate exact target query outside coverage also gives409; frontend represents
actual as unavailable with that reason. Within range, unavailable rows return200/null.
Empty `/zones` filters return200/empty; an admitted observation grid is not silently empty.

`aggregation=day|month` uses New York local-calendar buckets, returning UTC start/end,
local bucket label, zone_id, `expected_hours`, `available_hours`, `missing_hours`,
`available_pickup_sum`, `pickup_count`, `target_available`, `availability_reason`,
`policy`, and provenance IDs. Require start/end at local midnight/day or month boundaries
converted to UTC and within observations. Complete bucket sum is `pickup_count` only if
all expected UTC hours are available; otherwise null/false `incomplete_bucket`.
`available_pickup_sum` is explicitly a partial subtotal (null if no available hours),
never relabelled as a complete bucket. Hour counts follow DST (23/25-hour days); do not
double-count combined local autumn observations. Aggregate requests span at most366
elapsed days and50000 output rows, so longer catalog coverage may require split requests.
There is no hourly downsampling disguised as raw observation retrieval.

### Replay

`evidence_id` determines product version and target schedule; an incompatible user version
parameter is not accepted. A/B responses use `retained_replay`; validation responses use
`validation_diagnostics` plus `selection_evidence_not_deployment_replay` warning.
Range endpoints are UtcHour and at most31 elapsed days. Query may overlap known schedule
boundaries but must be within its catalog enclosing origin period. Return retained keys
only, sorted origin/horizon/model/zone, plus explicit contiguous `schedule_gaps` with
model/horizon, origin bounds and `boundary_excluded`/`missing_retained_key` reason. Do not
compute replacements. No matching retained rows gives200 with an empty points array and
the reason/range in meta; unavailable capability instead gives503. An integrity-inconsistent
missing required artifact invalidates the capability, not a normal missing key.

Response data is `{points: PredictionRow[], uncertainty: UncertaintyRow[]}`. Preserve
artifact statuses and nullable metadata; retain per-row artifact provenance. Some retained
schemas omit history-age or raw statistical metadata. Return null and
`metadata_unavailable_reason="not_recorded_in_source"` rather than claim reconstructed
fields are original recorded evidence. Use verified matching Phase03/reference rows when
available; do not reconstruct predictions in this endpoint. Future actuals remain a
separate observation query, even if an evaluation artifact stores them alongside predictions.

### Computed inference

ForecastRequest (all listed fields required except uncertainty):

| Field | Type/validation |
|---|---|
| `origin_utc` | UtcHour; exactly one historical origin |
| `model_version` | ModelVersion; no ambiguous latest alias |
| `model_ids` | Unique PointModelId array,1–3 entries |
| `horizons` | Unique Horizon array,1–4 entries |
| `zones` | ZoneSelection |
| `include_uncertainty` | Boolean default false; requires horizon1 in request |

No `issued_at` input. Derive logical issuance origin+1h and enforce version boundaries
before loading context. Original earliest origin is `2025-11-01T03:00:00Z`, full-year
earliest `2026-01-01T04:00:00Z`. Earlier origins give409
`model_unavailable_at_origin`. Origins after retained historical context give409
`origin_outside_history`. Absent required exact grid positions give409
`insufficient_context`; present unavailable count values do not. Unknown model/horizon,
U01 as a point model, or uncertainty without h1 gives422. All requested capabilities
must be ready before starting; no silent model/horizon omission.

Response `mode=computed_inference`, data contains points/uncertainty arrays and meta
records origin, logical issuance, actual computation start/end, history bounds/source
cutoff, unknown-category counts, registry/provenance IDs, requested/returned zones and
the retrospective assumption. This operation creates no immutable scientific publication.
Request-local result caching is not assumed; any later cache must preserve computed mode
and exact inputs/model/version identity.

PredictionRow required fields:

| Fields | Types/meaning |
|---|---|
| `zone_id`, `origin_utc`, `logical_issued_at_utc` | ZoneId, UtcHour, origin+1h |
| `horizon_hours`, `target_start_utc`, `target_end_utc` | Horizon, origin+h, target+1h |
| `model_id`, `model_version`, `model_identity_id` | PointModelId, ModelVersion, opaque immutable bundle/statistical identity |
| `model_bundle_sha256` | Digest for ML, null for statistics (identity record binds summaries/source/config instead) |
| `raw_prediction`, `native_prediction`, `prediction` | NullableNumber; statistical raw may be null if not separately recorded |
| `native_prediction_available`, `prediction_available` | Boolean, agree with finite nonnegative native/final output |
| `prediction_status`, `native_unavailable_reason`, `failure_code` | PredictionStatus and nullable stable reason codes |
| `clipped`, `constraint_version` | Boolean or null when source does not record; version string or null with metadata reason |
| `fallback_used`, `fallback_id` | Boolean; null or B05/B01; ML false/null always |
| `history_timestamp_utc`, `history_age_hours` | Nullable UtcHour/nonnegative integer for relevant native statistical source; no arbitrary B02 staleness limit |
| `raw_failure_reason`, `metadata_unavailable_reason` | Nullable reason codes; nonfinite raw values serialize null with reason |
| `target_available`, `target_availability_reason` | Null and `not_queried` in prediction API; actuals joined separately |
| `provenance_id` | Opaque reference to manifest/feature/transform/freeze/data identity |

A legitimate unavailable/failed prediction remains a keyed row with null final value and
explicit status, not zero. Partial row failures give200 plus `prediction_failures` warning
and counts; unexpected application exceptions give500. Contract/artifact failures disable
affected capability and give503, rather than masquerading as missing native history.

UncertaintyRow contains zone/origin/logical issuance/target interval and horizon1,
model_id U01, version, exactly three estimator identity IDs/digests in alpha order,
`quantiles` object with `alphas:[0.1,0.5,0.9]`, nullable-number arrays `raw`, `constrained`,
`final` each length3, and per-quantile native availability. Also require `interval_available`,
nullable `lower`/`upper`, `nominal_coverage:0.8`, `calibration:"none"`, nullable raw crossing
flag/magnitude, failure code and provenance ID. All final quantiles/bounds are null when
the triple fails; raw/constrained finite diagnostics can remain. Valid final values are
ascending and nonnegative. They are separate from all PredictionRows, never Poisson
interval fields. No uncertainty rows exist at h3/h6/h24.

### Evaluation and provenance

Evaluation `scoring_mode` is `final_common`, `native_common`, `final_own`, `native_own`
for point models; `uncertainty` for U01/h1. `aggregation` is `pooled`, `macro`, `per_zone`;
U01 additionally supports stored `activity` and `borough` diagnostics. `group` optionally
selects one exact catalog-listed stored group for these two aggregations (max100 characters),
otherwise all groups are returned. Reject `group` for other aggregations; activity groups
are training-defined separately for A/B, never recomputed from evaluation activity.
`zone_id` is allowed/required only for a single-zone per_zone request; omitting it with
per_zone returns all defined/undefined263 rows per selected metric. `metric` optionally
selects one accepted metric; absent returns the bounded set for that family. Unknown
combinations give422; unsupported stored evidence dimensions404 with reason, never a
new benchmark. All output remains <=50000 rows.

MetricRow fields: evidence ID, version, model ID, horizon, scoring mode, aggregation,
nullable zone ID/group, metric, nullable finite value, units, undefined reason, sample_count,
zone_count, excluded_zone_count, support_id, nullable numerator/denominator if retained,
training_scale_id (MASE A versus B), provenance_id and nullable supplement_provenance_id.
Return source/supplement fields without synthesizing absent numerator evidence. Coverage,
width, raw/final pinball, crossing and availability diagnostics remain separate metrics
with their actual support/population. Preserve validation supplement provenance and
undefined nulls; no recalculation or zero substitution for TD16.

Point metric IDs: `mae`, `rmse`, `wape`, `mase`, `mean_signed_error`. U01 metric IDs
include `coverage`, `mean_width`, `mean_pinball`, `raw_pinball_q10`, `raw_pinball_q50`,
`raw_pinball_q90`, `final_pinball_q10`, `final_pinball_q50`, `final_pinball_q90`,
`raw_crossing_count`, `raw_crossing_rate`, `raw_crossing_magnitude_mean`,
`postprocessed_crossing_count`, and recorded `scheduled`, `interval_available`,
`available_q10|q50|q90`, `negative_q10|q50|q90` counts. Catalog lists actual retained
dimensions; absent macro diagnostic cells remain null with `not_recorded_in_source`,
not manufactured zero values. All-finite-triple versus available-target crossing
populations have distinct support IDs and denominators from retained population evidence.

Provenance record fields: id, role, schema version, named manifest/artifact SHA-256,
model family/configuration/feature/transform IDs where applicable, fit start/end,
selection availability, observation cutoff/scope/policy, source/reference/dependency
identities and verification outcomes, original publication time, parent IDs, terms and
scientific qualifications. Curate source-relative scientific identifiers; do not expose
arbitrary original absolute paths, credentials, raw trips or unrestricted file content.
Unknown provenance ID404. Known invalid entry503.
Provenance IDs resolve static validated catalog records. Per-request origin, consumed
context IDs/bounds and computation time live in response meta; no ephemeral provenance
database or permanent request-result storage is required. Computed meta must include
`context_provenance_ids` covering every consumed historical partition identity.

## 3. Bounds, counting and backpressure

Both span and row limits apply independently. Hourly query span <=744 elapsed hours;
returned tabular population <=50000, including unavailable rows and all point/uncertainty
rows (one complete quantile triple counts one uncertainty row). Forecast response at
maximum:263×3×4=3156 points plus263 h1 intervals=3419 rows. No batch origins.

For observation queries, rows=UTC hours×zones. Example:31 days×263=195672 fails row
limit although its span is valid;190 hours×263=49970 passes,191×263=50233 fails.
Replay counts origin/zone/model/horizon scheduled rows plus uncertainty; preflight may
use a conservative upper bound and offer narrower bounds. Count before loading full
data. If output would exceed the limit, return422 `query_population_exceeded` with
requested/conservative row count, limit and narrowing/aggregation advice. Do not silently
truncate, auto-aggregate, page through an unbounded query, or return partial200. A request
exceeding744 hours returns422 `query_span_exceeded` even when its row count is small.
Aggregate queries also obey366-day span and50000-row limit.

At most two admitted reads or one inference, never overlapping heavy reads/inference;
reject busy admission immediately429/Retry-After1. Metadata/health bypass heavy gates.
Queued client retries use bounded backoff; the server does not promise a job ID or
background queue. The request keeps admission until native work ends even on disconnect.
Later implementation must document configurable timeout reporting without claiming
threads can forcibly cancel native calls. Managed connections,1GB initial DuckDB limit,
isolated spill/cache and measured resource behavior follow the application specification.

## 4. Errors

All ordinary errors use this envelope and X-Request-ID; 429 additionally Retry-After.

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
| 200 | Success, including ordinary missing observation values and explicit keyed prediction unavailability |
| 304 | Validated geometry unchanged, no body |
| 404 | Unknown entity/known valid ID without matching retained evidence: `resource_not_found`, `evidence_not_recorded` |
| 409 | Input is well formed but conflicts with temporal/data contract: `model_unavailable_at_origin`, `insufficient_context`, `origin_outside_history`, `observation_range_unavailable` |
| 422 | Invalid shape/enum/type, unsupported horizon, row/span limits, unknown fields or non-hour origin: `invalid_request`, `unsupported_horizon`, `query_population_exceeded`, `query_span_exceeded` |
| 429 | Capacity already occupied: `capacity_exceeded`; Retry-After1 |
| 503 | Missing/invalid/uninitialized required capability: `capability_unavailable`; transient measured resource breach: `resource_limit_exceeded`; identify opaque IDs/limits, no server paths |
| 500 | Unexpected internal error: `internal_error`; local diagnostic log, no stack trace to client |

`details` is a bounded typed object with parameter names, permitted values, earliest/latest
bounds, limits or capability IDs as appropriate. Do not return arbitrary exception text.
FastAPI's default validation response must be adapted to this consistent envelope later.

## 5. Representative examples (illustrative, not measured forecasts)

Successful computed request, POST `/api/v1/forecasts`:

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

Example200 response; numerical values demonstrate schema only. The bundle hash names
the retained model, not a claim that the illustrated zero was computed from it.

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

Ordinary unavailable observation, GET
`/api/v1/observations?start_utc=2025-11-02T05:00:00Z&end_utc=2025-11-02T06:00:00Z&zone_id=1`:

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

Unsupported horizon: a forecast request with `horizons:[2]` gives422:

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

Missing optional geography gives503 rather than an invented map:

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

The invalid-origin409 example above applies to a full-2025 request at
`2025-12-31T23:00:00Z`. Adding an `issued_at` field instead yields422 unknown-field
validation; it cannot change the gate. A missing count is neither this error nor a model
failure. On-demand predictions with no future actual remain valid predictions.


## M05.10 targeted contract corrections

`GET /api/v1/catalog` rejects every query parameter with422 invalid_request. Its typed
CatalogData/model_versions expose nullable fit_start_utc/fit_end_utc (exclusive) and
selection_available_at_utc, plus provenance_id, from verified accepted model metadata.
Missing/invalid source metadata stays null rather than receiving invented cutoffs.
Each evidence record includes nullable evaluation_dimensions discovered from verified
metric artifacts: point models/horizons/scoring modes/aggregations/metrics, uncertainty
aggregations/metric fields, stored activity/borough groups and provenance IDs.
all_finite_crossing_aggregations lists pooled only where the explicit A/B population
artifact is present; no validation/group/macro sufficient statistics are inferred.
Catalog discovery runs under bounded read admission off the event loop.

MetricRow adds nullable population_id/population_name. Existing U01 raw_crossing_count
and raw_crossing_rate retain available-target values and are explicitly labelled
available_target_predictions. Numerator/denominator are the retained crossing count and
sample_count for pooled/per-zone/stored groups; macro cells retain null sufficient
statistics. A/B pooled additionally supports finite_triples,
raw_crossing_count_all_finite and raw_crossing_rate_all_finite read from verified
uncertainty-populations.json, labelled all_finite_predictions. Exact rates are never
recomputed or rounded in the API. Unsupported all-finite dimensions return404
 evidence_not_recorded; unknown metrics remain422. Source hashes are available through
provenance IDs. Count/rate rows identify the crossing numerator and population denominator;
finite_triples reports its retained count as value. Undefined values/reasons stay unchanged.
Crossing supports include U01, population, aggregation and group so coincident B counts
never imply identical populations. Point own supports append model_id; common supports
remain shared across models. No metric values or frozen publications change.

Forecast preflight counts response rows as zones × (point_models × horizons + h1 interval
triples when requested). An interval triple is one UncertaintyRow, not three response rows.
Apply configured row_limit before capability/model/context work; oversized requests return
422 query_population_exceeded with requested_rows and limit. Defaults remain unchanged.

Mixed-horizon replay may be submitted if any requested horizon is eligible within its
retained origin range. UI upper bound uses the latest eligible end, not the earliest.
Single-horizon controls retain that horizon's bound; computed-origin rules are unchanged.
Typed Meta.schedule_gaps records model, horizon, origin interval and reason. A boundary gap
has no fabricated PointRow/value. UI displays gaps explicitly even when other horizons
succeed; the selected issuance marker is independent of the last retained rolling point.


## Phase 07 Checkpoint C implemented decision API

The additive `/api/v1/decisions` namespace uses `phase07-decision-api-v1`,
`simulation=true` and `synthetic_capacity_allocation`. `GET /capabilities` returns
bounded policies/scenarios/retained periods and a local control token. Explicit
`POST /compute` accepts origin UTC, model version, horizon exactly one, D00–D07,
1–8 unique supported policies (including S01), and matching catalog SHA. H01 is
excluded from compute. JSON/token/16KiB body and loopback/same-origin checks apply.
No request exposes reference solver controls or launches research.

`GET /experiments` lists completed server-indexed publications only;
`/experiments/{id}/results` accepts bounded epoch/scenario/policy/zone/support
selection and stable pagination. The entire selection is capped at50,000 rows,
page at5,000, interval at744h, before materialization. Unknown queries fail.
`GET /provenance/{id}` returns recent compute or completed experiment provenance.
Exact quantities use integer-string numerator/denominator plus approximate display.
Retrospective totals/zone outcomes/support/null reasons are a distinct typed contract.

Compute validates before shared ownership and retains ownership inside native work
through cancellation. It excludes active nonterminal operational reservations;
operational start/activation/commands reject decision ownership. Reads use bounded
read admission. Lossless completed v1/v2 publications are supported; arbitrary paths
and incomplete results are unavailable. Full generated schemas are exported from
actual OpenAPI. See [integration report041](research/041-phase07-checkpoint-c-integration.md).
