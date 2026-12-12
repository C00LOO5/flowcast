# FlowCast application specification

## Phase 07 decision allocation view

**Decision Allocation — Simulation** is available at `/decisions`. It shares the
local assets, accessible interaction patterns, runtime validation, and stale-request
protection used by the other four views.

Persistent explanation: **SYNTHETIC CAPACITY ALLOCATION**. One unit can serve at most one
historical pickup proxy in its assigned hour. Capacity is not a taxi, driver, measured fleet
or vehicle-hour. Hourly capacity renews from a fixed historical reference. There is no
vehicle movement or inter-hour state. Results do not establish real trips, actual unmet
demand, waiting-time, revenue or causal benefits. No vehicle icons or movement routes.

Controls: select a completed experiment or explicitly submit a single historical origin,
forecast version/source, supported D00-D07 scenario and policy. Show target interval,
logical issuance, actual computation and provenance. Loading/navigating/selecting metadata
never starts an experiment or inference. Quantile policy selection explains U01 q50/q90
and the q10 sensitivity, uncalibrated marginal semantics and complete-triple availability.

Panels: reference/recommended capacity and zone differences; map with accessible linked
table; planning F and actual adjustment/cost; feasibility, exact-algorithm versus reference
solver statuses and runtime; common-support policy comparison and retrospective served/
unserved/unused proxies. Future outcomes are absent from compute input/results and shown
only through separate completed evaluation retrieval. Missing is distinct from observed
zero; empty/failed/resource-stopped and pending outcome states stay explicit. P04/P06 share
one physical result and are labelled aliases, not separate empirical algorithm wins.

Never sum marginal quantile intervals into calibrated citywide uncertainty. No demographic
fairness inference from maps. Preserve Newark/accepted polygons and attribution; no external
tiles/fonts/routing/map service. Geographical shapes communicate allocation, not road access.
Display denominators and undefined zero-request/zero-capacity metrics with reasons.

Reuse bounded single active request/queue behavior, explicit submission and generation checks.
Cancel/discard stale UI responses without claiming native cancellation. Handle409/429/503
with actionable bounded state; do not retry compute or launch research automatically.
No training, delete/reset, operational replay continuation or long-experiment controls.
Desktop/narrow layouts, keyboard/focus, legends/table alternatives, errors, alias accounting,
offline assets and existing four-view regressions are required browser and unit checks.

The [decision specification](decision-optimization-specification.md),
[evaluation contract](decision-evaluation-specification.md), [API](api-specification.md)
and [plan](plans/phase-07.md) define the semantics and bounds. The
[formal acceptance report](research/052-phase07-formal-acceptance.md) records
the application verification.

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


## Checkpoint C implementation — 2026-12-04

The authorized fourth `/operations` view is implemented additively. Run creation is paused;
loading the view never starts a replay. Persistent simulation identification, source/model/
scenario identities, actual/virtual time, controls, resources, jobs, delivery diagnostics,
explicit monitoring drill-down, prediction ledger and alert acknowledgement use actual
operational evidence. Warm-up/unknown/pending are distinct from healthy/zero/finalized.
Existing three views and visual identity are preserved. Report027 records verification;
report028 records conditional experiments. Earlier design/B status below is historical.

## Checkpoint B implementation status — 2026-12-04

M06.1 is accepted; B implements the shared operational host, headless runner and local
metadata/control clients. Accepted Explore, Forecast and Replay, and Evidence and
Provenance views are unchanged. Operations frontend work remains future M06.8 scope.

## Phase 06 Operations view — M06.1 design

**2026-12-04:** This M06.1 design records the owner's architecture/documentation authority on
development/phase-06. The Phase05 text below retains its accepted historical scope;
its earlier prohibitions/pending closure statements do not revoke this new authority.
No new view, endpoint, runner or dependency is implemented by this addition.

Add Operations — Simulation at `/operations`, preserving Explore, Forecast and Replay,
and Evidence and Provenance. Extend the explicit native route allowlist during M06.8;
do not introduce a catch-all. Use existing React/ECharts/MapLibre, runtime schemas,
stale-request protection, tables and provenance. No separate dashboard or frontend redesign.

The view always displays **SIMULATED HISTORICAL OPERATION**, including paused, failed,
loading and narrow layouts. Show source period, virtual clock, actual execution times,
logical issuance, target interval, reference activation, run/scenario/model identities,
requested/achieved pace and run state/reason. Never label this live TLC ingestion or
actual historical forecast issuance. Keep existing retained replay/computed inference
distinct from durable operational runs.

Provide bounded run selection/creation, start/pause/resume/step/stop controls, current
phase and last committed boundary. No delete/reset/training/model-swap controls. Primary
profile is full-2025 ML03/F04+B05, all zones, h1/3/6/24, with optional independent U01
h1 (enabled in the primary monitoring control). Server derives issuance/gates; clients
cannot upload bundles, choose paths or bypass eligibility. A changed scientific/run
configuration creates a new run rather than mutating old evidence.

Panels: delivery/late/overdue/rejected counts and coverage; job/prediction failures and
backlog; rolling MAE with B05 paired support and separate own-support diagnostics;
feature/prediction JS, U01 coverage/width/pinball/crossing; durable alert timeline;
zone/cohort drill-down and provenance. Distinguish source-unavailable, missing delivery,
effective missing feature, observed zero, pending outcome, insufficient support,
not-active reference, provisional revision and finalized window. Do not interpolate
missing counts or sum zone intervals into citywide uncertainty. Acknowledgement does
not resolve a condition; suppression needs reason and expiry and never hides evidence.

Poll one bounded summary request at a time every 2 wall seconds while running, 10s
while paused/stopped, stopping in a hidden/unmounted view and on terminal completed/failed
states unless manually refreshed. Browser poll cadence is not simulated arrival latency.
Transient status/network failures remain visible and retain one bounded poll at the last
accepted2s/10s cadence (10s before any successful status). Manual refresh shares that
request/timer owner and restores normal scheduling after success. No concurrent requests
for the selected run or accumulating timers. Hidden/unmounted views cancel/invalidate
in-flight work; visible recovery schedules fresh work after an aborted pending read settles.
Terminal states stay stopped unless manually refreshed. Nontransient4xx/backpressure,
including429, require explicit manual recovery rather than automatic retry.
Abort obsolete requests and check generation/run/revision before applying responses.
Rolling MAE selects the latest published revision per window identity, then orders each
model series by monitoring window end. Preserve null gaps, support/finality and stable
model labels/colors. API cursor/publication order is unchanged.
Detail reads are explicit/paged, not every poll. Controls disable while pending, retain
command IDs for retries and refresh after revision conflict without auto-reissuing actions.
No automatic 429 retries, SSE or WebSockets. Small status reads bypass heavy inference
admission; native work cannot be cancelled by closing the view.

Loopback Host/Origin checks and a same-origin per-start control token protect mutations,
without claiming user authentication. Frontend bootstrap supplies the token in memory;
no URL/localStorage/logging. The headless runner shares workspace ownership and state;
it is not a second concurrent host. Existing scientific lock/cache/versions stay fixed.

Normative definitions: [simulation](operational-simulation-specification.md),
[monitoring](operational-monitoring-specification.md),
[Operations API](api-specification.md#phase-06-operations-contract--m061-design),
[Phase06 plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-06.md), ADRs
[024](architecture-decisions.md#adr-024)–
[028](architecture-decisions.md#adr-028).

## Accepted Phase 05 specification

**Version:** 1.2, formal acceptance,2026-12-03. **Status:** M05.1–M05.10 accepted.
The product merge/main CI and retention checks are complete; the closure-record PR and
final-main CI complete the administrative record. See [acceptance025](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/025-phase05-formal-acceptance.md).
Earlier prospective instructions retain their historical milestone context; scientific
and application contracts are unchanged.

This document owns product behavior, scientific serving and artifact lifecycle.
The [API specification](api-specification.md) owns HTTP contracts; the
[Phase 05 plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-05.md) owns sequencing and acceptance. ADRs
[020](architecture-decisions.md#adr-020),
[021](architecture-decisions.md#adr-021),
[022](architecture-decisions.md#adr-022) and
[023](architecture-decisions.md#adr-023) record decisions.

## 1. Product and authority

Build a local historical analytical application around the accepted forecasting engine.
The target remains unreconciled recorded fulfilled Yellow Taxi pickups per zone-hour
across mapped IDs 1–263, including Newark Airport. Neither latent passenger demand nor
live operational observations are measured. TLC monthly reporting does not establish
hourly observation timeliness. All forecasting is retrospective simulation under the
accepted timely-completed-observation assumption.

Default point model: ML03 LightGBM Poisson/F04. Default comparator: B05. Preserve all
accepted model choices, transformations, data, source identities and publications.
The experimental ledger remains **55/55 completed**. No request or startup path may
fit, train, tune, calibrate, download, preprocess, generate feature publications or
regenerate scientific publications. Computing transient causal features is permitted
only during later authorized inference implementation.

Approved: FastAPI/Pydantic/Uvicorn, React/TypeScript/Vite, MapLibre GL JS, Apache ECharts,
DuckDB/Parquet, existing FlowCast inference, pytest/Ruff, Vitest and targeted browser
tests. One native loopback backend process serves API and compiled frontend in deployment.
No Redis, external database, task service, microservices, authentication infrastructure,
paid API or cloud service. Containers are deferred. Streaming/MLOps are Phase 06;
decision optimization is Phase 07. External artifact redistribution is unauthorized.

## 2. Three product views

| View | Controls and behavior | Required states |
|---|---|---|
| Explore | Historical observation map; UTC hour/date and New York offset labels; zone search, borough filter, selected-zone hourly series; daily/monthly exploration; keyboard-accessible zone list/table | Loading, observed zero, unavailable observation, out-of-range request, empty filter, missing capability, request error |
| Forecast and Replay | Explicit retained/computed modes; eligible origin, model version, horizon; ML03/B05 defaults; advanced comparison controls; geographical point forecasts and selected-zone series; separate retrospective actual query; optional h1 U01 | Pending submission, loading, retained result, newly computed result, absent retained key, missing context, failed prediction, unavailable interval, stale result |
| Evidence and Provenance | Accepted validation/A/B metrics; pooled/per-zone/macro and native/final/common/own support; uncertainty coverage/width/pinball/crossing; model/data/artifact identities and scientific qualifications | Undefined metric with reason/counts, missing optional evidence, integrity failure, diagnostic-period badge |

Use shared navigation and a provenance drawer, not many nested pages. Zone, version,
horizon and selected UTC time are coordinated through typed React state/reducers.
URL state may retain validated non-sensitive selections; no local filesystem paths.
Borough filtering changes displayed zones, never the all-zone F04 feature population.
Other models live in comparison/advanced controls rather than the default toolbar.

Changing computed-mode controls marks previous results stale and requires explicit
submission. Abort obsolete fetches and compare request generation/selection keys before
committing results; abort alone is insufficient. Retained playback traverses actual
retained origin keys and stops at boundaries. It does not generate forecasts silently.
Do not interpolate missing hours or intervals. Legends distinguish zero from unavailable;
use labels/patterns as well as color, readable units and an accessible table alternative.
All controls have labels, keyboard operation and visible focus. Show loading inline
without resetting valid selections; retain previous results only with a stale badge.

## 3. Time, target and inference integrity

An origin `o` labels observed interval `[o,o+1h)`. Logical issuance is exactly `o+1h`.
Horizon `h` in `{1,3,6,24}` targets `[o+h,o+h+1h)`, in elapsed UTC hours; h1 starts
at issuance. Actual computation time is separately recorded and is never represented
as historical issuance. Historical model publication in December 2026 does not prove
physical deployment at a simulated earlier date.

UTC RFC 3339 timestamps are authoritative. Local display uses `America/New_York` and
explicit offsets, not the host timezone. Repeated autumn local labels have distinct UTC
keys; their accepted UTC observations remain unavailable. Do not divide a combined local
autumn count between them. The initial Explore view uses UTC modelling observations;
combined local analytical autumn counts are not silently substituted. Spring has no
fabricated local 02:00. Missing coverage/ambiguous targets remain null, not zero.

Derive issuance on the server. A user-supplied issuance field is rejected, not honored:
later timestamps cannot bypass origin restrictions. Original selected-model replay and
computed serving require issuance >= `2025-11-01T04:00:00Z`; full-2025 serving requires
issuance >= `2026-01-01T05:00:00Z`. This selected-version gate applies consistently to
the corresponding statistical comparators. Validation diagnostics are a separately
labelled retained-evidence mode, not a bypass for deployment-style inference.

Inference receives observations only through origin. Future actuals and their target
flags are queried separately by the UI and never enter feature generation or model
selection. Validate origin eligibility before loading context. ML history is the exact
672-position UTC grid `[o-671h,o]`, bounded at accepted fitting/dataset start only as
the existing inference interface allows. Unavailable values within present grid rows
are supported inputs; absent required grid positions reject inference. Do not demand
672 available counts or compress missing rows. F04 single-zone responses still use
all 263 zones for city/borough aggregates before selecting returned rows.

Call `ml_inference.inference_features` and `predict`/`predict_quantiles`; retain ordered
feature contracts and frozen estimator transforms. No parameters/categories/imputation
statistics may learn from requests. ML raw finite outputs are constrained nonnegative,
without rounding; native means constrained output before fallback, final equals native.
Nonfinite outputs are explicit failures; **no ML fallback**. Preserve raw/clipping fields.
Statistical native/final/fallback semantics remain those in the accepted specification.

U01 has independent h1 q0.1/q0.5/q0.9 estimators. Preserve raw, nonnegative constrained
and ascending rearranged quantiles, crossing diagnostics and complete-triple availability.
A failed member makes the interval unavailable. Nominal 80% is not calibrated coverage.
The interval is not derived from ML03, need not contain its point forecast and cannot
be summed across zones to obtain joint/citywide uncertainty. Do not construct Poisson
intervals from a distribution assumption. Show U01 identity beside any overlay.

Preserve accepted native/final and common/own support, undefined denominators and
sample/zone counts. A/B MASE use distinct training scales. No retrospective ranking
changes ML03/F04/B05. Validation is selection evidence; A is exposed historical comparison;
B was owner-confirmed unexamined before the frozen experiment and is now inspected
evidence. Dashboard use does not create another untouched test set.

## 4. Model versions and actual data coverage

| Product version | Fit targets, half-open UTC | Logical selected availability | Earliest serving origin |
|---|---|---|---|
| `original-2025-jan-aug` | `[2025-01-01T05:00:00Z,2025-09-01T04:00:00Z)` | `2025-11-01T04:00:00Z` | `2025-11-01T03:00:00Z` |
| `full-2025` | `[2025-01-01T05:00:00Z,2026-01-01T05:00:00Z)` | `2026-01-01T05:00:00Z` | `2026-01-01T04:00:00Z` |

| Models | Horizons | Original and full-2025 fitted artifacts | Context behavior |
|---|---|---|---|
| B00/B01/B05 | 1/3/6/24 | Saved A/B summaries; B00 deterministic | Zero / frozen zone mean / frozen target-local weekday-hour mean; accepted fallback |
| B02 | 1/3/6/24 | Same fitting/version contract | Latest available observation back to dataset start; no 672h staleness cutoff; report source timestamp/age |
| B03/B04 | 1/3/6/24 | Same fitting/version contract | Exact target−24h/168h observation; fallback, never nearest seasonal substitute |
| B06 | 1/3/6/24 | Saved summaries, alpha 1.0 | Seed from first available training observation; sequential causal updates; never initialize a previously uninitialized zone from evaluation |
| ML01 Ridge | 1/3/6/24 | Four bundles per version, alpha 10000/F04 | Shared origin-bounded ML context and fitted sparse transform |
| ML02 L1 | 1/3/6/24 | Four bundles per version, T3/749/F04 | Shared ML context and fitted category maps |
| ML03 Poisson | 1/3/6/24 | Four bundles per version, T3/1000/F04 | Default; shared ML context and fitted category maps |
| U01 | 1 only | Three bundles per version, T3/749/F04 | Separate quantile triple on h1 features |

Observation availability is `[2025-01-01T05:00:00Z,2026-04-01T04:00:00Z)` from
12 canonical 2025 plus three Q1-2026 baseline source-month partitions. Last origin
with retained historical context is `2026-04-01T03:00:00Z`. Computed targets beyond
observation coverage may be returned with actuals unavailable; they are outside accepted
evaluation support. Older original models may be computed on later retained origins
but this is explicitly an additional computed use, not retained A/B benchmark evidence.

| Retained evidence ID | Target period, half-open UTC | Version and use |
|---|---|---|
| `validation-2025` | `[2025-09-01T04:00:00Z,2025-11-01T04:00:00Z)` | Original models, research diagnostics only |
| `A-2025` | `[2025-11-01T04:00:00Z,2026-01-01T05:00:00Z)` | Original models, exposed historical comparison |
| `B-2026` | `[2026-01-01T05:00:00Z,2026-04-01T04:00:00Z)` | Full-2025 models, accepted temporal generalization |

Each horizon's retained schedule starts at target-period start + `(h-1)h`, origin
period-start−1h, and ends before target-period end. First 0/2/5/23 target hours exclude
0/526/1315/6049 zone keys per model. The two A/validation periods are separate schedules;
do not fill their boundary gaps by calling them retained predictions. No precomputed
selected-model deployment replay exists for January–August 2025. Development/ablation
artifacts remain reproducibility inputs, not extra default product model versions.

## 5. Bounded application components

| Component | Contract and reuse |
|---|---|
| Configuration | Immutable validated paths, expected artifact identities, loopback host, query/read/inference/cache/spill limits; environment overrides for deployment locations only, not model identity |
| Artifact catalog | Server-controlled explicit paths and expected hashes; capability dependency graph; never recursive discovery across policies/audits |
| Observation repository | Parameterized projected/filtered Parquet reads; baseline schema, complete UTC keys, masks and original reference; reuse `InputScope`, `load_ml_panel`, `Panel` and bounded-history validation |
| Replay repository | Read accepted prediction/reference/evaluation rows; normalize versioned schemas without recomputation; preserve scheduled gaps/status |
| Registry/lifecycle | Validate completion, inventory, digests, dependencies, source identity, schema and fitting contract; immutable loaded models; bounded lazy cache |
| Forecast service | Validate request/eligibility; obtain sealed origin-bounded context; build shared features; predict sequential horizons; attach provenance; filter response zones last |
| Statistical adapter | Load saved `Fitted` arrays; reuse calendar/fallback helpers and `BaselineState`; request-isolated replay through origin, never startup/request fitting |
| Quantile adapter | Validate same version/F04/h1/scope and exact three alphas; reuse `predict_quantiles`; no custom interval estimator |
| Evaluation access | Read accepted summaries/support and supplementary evidence; no benchmark/scoring publication execution |
| Provenance access | Curated opaque IDs and hashes, scientific source/dependency identities and limitations; no arbitrary filesystem browsing |
| HTTP layer | Pydantic contracts, normalized errors, request IDs, serialization; no forecasting math |
| Health/logging/resources | Capability-aware readiness, responsive liveness, bounded work and structured logs |

Prefer library calls to CLI subprocesses. Preserve `forecast`, `ml-validate`, `ml-predict`
and all other CLI behavior. Existing `data.load_panel` is annual-2025/legacy-path scoped;
the application uses versioned input scopes and explicit reference override rather than
changing it. Do not call Stage C publication/evaluation orchestration to obtain forecasts:
some functions reserve directories, build caches or fit summaries.

### Full-2025 adapter and statistical isolation

The full-2025 adapter must read the expected `refitted-models-v1` completion publication,
verify its index/frozen-ledger hashes and the original freeze anchor, and require exactly
the 12 point/three quantile keys. Resolve each relative model path within the configured
Stage C root; reject absolute/escaping paths and unapproved links. Require bundle
manifest digest, frozen per-key configuration, transform digest, ordered F04 contract,
horizon/objective/quantile and versions. Require training role and full-2025 exclusive
cutoff, correct start, canonical 2025 manifest and exactly its 12 months; no Q1 fitting
scope. Verify the extra Ridge training-engine identity where recorded. Reuse existing
`load_model` and all its checks. Attach logical selection availability explicitly and
never use a direct load to bypass selected-version validation. Original selected models
use `load_freeze`/`frozen_model` unchanged. Source snapshots remain evidence, not a
mechanism for substituting unchecked execution code.

Load A statistics from `references/A-statistics-v1/statistics.npz` and B statistics from
`statistics-B-v1/statistics.npz`, validating their distinct manifest layouts, digests,
zone order, shapes, alpha and fitting cutoff. Reconstruct `Fitted` without `fit()`.
B05 can use existing pure calendar/fallback helpers. For stateful B02/B06 use a fresh
`BaselineState` replay from dataset start through origin, including training initialization
and unavailable hours. Never share mutable advancing state between origins/requests or
truncate B02 to ML context. First implementation may replay the bounded retained history;
checkpoints/derived indexes require measured justification and targeted equivalence tests.

## 6. Dependency isolation and exact-byte checkout policy

Implemented layout (M05.1 descriptions below preserve historical evidence):

```text
uv.lock                         # accepted scientific lock, preserved
pyproject.toml                  # accepted scientific project
src/flowcast/                   # accepted scientific components
apps/backend/pyproject.toml     # separate uv project; no root workspace enrollment
apps/backend/uv.lock            # separate application resolution
apps/backend/src/flowcast_app/  # HTTP and application adapters
apps/backend/tests/
apps/backend/runtime-catalog.json
apps/frontend/package.json
apps/frontend/package-lock.json
apps/frontend/src/{api,state,views,components,styles}/
apps/frontend/tests/
docs/{application-specification,api-specification}.md
data/processed/                 # ignored immutable scientific publications
data/reference/                # future ignored original/derived geometry with provenance
data/tmp/phase05/               # ignored isolated transient work
```

The backend uv project declares FlowCast as a local editable path dependency `../..`
through its own `[tool.uv.sources]`, plus FastAPI/Pydantic/Uvicorn and test dependencies.
It is a standalone project, not a root uv workspace that rewrites the scientific lock.
The [uv path/editable dependency contract](https://docs.astral.sh/uv/concepts/projects/dependencies/)
is the intended arrangement; verify it with the installed uv version before resolving.
Pin all scientific packages/transitives to accepted lock versions; at minimum bundle
checks require NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1, LightGBM 4.7.0 and inference
checks require DuckDB 2.0.1, pandas 3.1.1 and PyArrow 26.0.1. Python is 3.12. Preserve
remaining scientific lock versions too; do not silently upgrade/downgrade to solve conflicts.

Later resolution gates: compare original lock bytes before/after; inspect app lock diff;
check Python 3.12 Windows/Ubuntu released wheels, exact versions and native imports;
run loaded Ridge/tree/quantile synthetic inference and existing identity checks. An
unsatisfied resolver/binary dependency is an owner escalation, not permission to change
accepted packages. No API dependencies are installed in the original environment now.

Editable dependency keeps `flowcast.config.PROJECT_ROOT` at this checkout (source-derived
parents), preserving root `uv.lock` and source verification. Resolve application data
roots from configuration relative to that checkout, never process CWD. Supply explicit
reference overrides matching the original digest; record original/resolved paths. A
wheel-only install relocating `PROJECT_ROOT` into site-packages is not a supported
Phase 05 deployment. Spaces in paths and Windows/Ubuntu relocation require tests.

Onboarding reproduced `load_freeze()` rejecting the current clean checkout. Expected
root-lock SHA-256: `7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555`.
Current CRLF working bytes: `3a48e3f88890e937e5385217027dde3e6cca4270502d338f066b085422e54392`.
Committed Git bytes and LF-normalized working bytes match the expected hash. The
working file is 534125 bytes with 2846 CRLF pairs; committed bytes are 531279 bytes.
This is TD-17, separate from TD-13's versioned scientific source checks.

M05.2 should add only the exact root path rule `/uv.lock -text` to `.gitattributes`:
disable checkout conversion for that frozen byte artifact, without global source
normalization, consistent with the [Git attribute specification](https://git-scm.com/docs/gitattributes).
Do not run broad renormalization. After preserving/checking existing
working bytes, materialize the accepted Git blob exactly, with no `uv lock` regeneration.
Verify committed bytes, working bytes and freeze dependency hash all agree. Exercise
fresh Windows checkouts with `core.autocrlf=true` and Ubuntu checkouts with conversion
disabled; assert identical raw lock hashes, actual `load_freeze` success and unchanged
source-identity-v1 exact/portable outcomes. Existing source fingerprints, original
manifests, root lock Git blob and strict loader must remain unchanged. No source/lock
normalization fallback is added to `load_freeze`. This rule and byte correction are
**specified only**, not applied in M05.1.

## 7. Runtime catalog and local artifact import contract

Implement tracked `phase05-runtime-catalog-v1` in M05.2, not in this documentation
milestone. Each entry has opaque ID, scientific role, root alias, bounded relative path,
expected manifest/file SHA-256, schema version, dependency IDs, required capabilities,
optional-capability membership, period/zone/policy/model-version scope and terms/provenance
references. Configured root relocation cannot override expected identity. Never auto-select
the newest directory. Product model IDs are aliases; hashes remain authoritative.

The following anchors were measured read-only on 2026-12-03; children are bound through
their immutable manifests/registries, not inferred from directory names:

| Entry | Path below `data/processed/` unless stated | SHA-256 of named file |
|---|---|---|
| Observations 2025 | `phase02-remediation-2025-v1/manifest.json` | `d5c874baf6e344afce3bd28114d3aff2cadc23161918d40d88f6b85ec26c0525` |
| Observations Q1 | `phase04-baseline-2026-q1-v1/manifest.json` | `898eb3841e55dc84a52b62462fb35ee196e5b8036ac785321c22434b85e9b684` |
| Selected freeze | `phase04-stage-b-v1/experiment-freeze-v1/configuration.json` | `2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217` |
| Freeze completion | `phase04-stage-b-v1/experiment-freeze-v1/manifest.json` | `157210d9de421a89d2bb4616a67b4610f4a21d34bdf06efc94a42205d7a607c4` |
| Refitted index | `phase04-stage-c-v1/refitted-models-v1/models.json` | `900730ede3d244b2c59d45100952548feab0a0698d8fcbb44763bfd80199e5a7` |
| Index completion | `phase04-stage-c-v1/refitted-models-v1/manifest.json` | `af61dfdaa86c099112a9aa426261d12ee5ef24468efd20c67d15572f4ae389b7` |
| A replay/evaluation | `phase04-stage-c-v1/historical-comparison-v1/manifest.json` | `bef51d8bb7b5513859013930e97f0cc601fe2b2645f3cb3bbe655a4a21382036` |
| B replay/evaluation | `phase04-stage-c-v1/generalization-v1/manifest.json` | `6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674` |
| Validation supplement | `phase04-validation-uncertainty-supplement-v1/manifest.json` | `9bfe238ee9b3f63bf55ec62d4bfb4e7e0cb29c6b448ae552381be6e7ee2e6728` |
| Lookup (under `data/raw/`) | `taxi_zone_lookup.csv` | `1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed` |

Catalog implementation must explicitly enumerate original bundle paths/digests from the
freeze, all 15 refitted bundles from the index, A/B statistics and quantile membership.
Validation uses Stage B `fits/*/execution/predictions.parquet` for selected keys (ML02 h1
is the retained F04 ablation), `references/A-h*/`, final-validation and uncertainty-validation
publications. Preserve freeze-required selection evidence and statistical manifest children;
a minimal pack cannot omit transitive validation dependencies. A statistical replay uses
retained Phase 03 baseline rows where required for full statuses, anchored at its accepted
test manifest; B references retain native/final/fallback-code columns. Schema adapters must
not invent row-level fields absent from a retained artifact: return null with a reason or
use separately verified matching evidence. Bind metrics/support, raw/final quantile rows,
intervals and the supplementary validation summary through their original manifests.

Capability graph: `observations` requires reference and relevant baseline partitions;
`inference:version:model:horizon` additionally requires freeze/index, selected bundle,
all-zone context and compatibility; `statistical:version` requires saved statistics and
history; `uncertainty:version` requires the complete triple; `replay:evidence` and
`evaluations:evidence` require their own checked artifacts; `geometry` requires validated
geographical publication. Default readiness requires configured observations, reference,
selected ML03 h1 and B05 for the configured default version (`full-2025`). Other
configured capabilities can be optional, but all model matrix entries must be supported
when installed. Product release acceptance includes all three views and geometry.

Optional capability does not mean all of its metadata can be omitted: existing strict
freeze validation traverses all15 original model manifests and selection/statistics
dependencies, even when only one estimator is requested. The catalog must express those
transitive prerequisites. Missing a shared prerequisite disables all dependent capabilities;
optional estimator payloads may be absent only where the existing reader permits this.

Local import procedure, to implement later:

1. Inspect catalog requirements and source directories supplied locally by the owner.
   No network fetch, training fallback or external redistribution.
2. Resolve destination roots within configured workspace; reject escaping paths and
   links, unexpected replacement of accepted publications, and incomplete manifests.
   Validate source identities before copying; never overwrite existing content.
3. If publications already exist, verify/reuse in place. Otherwise copy required roots
   with original relative structure into new ignored destinations, preserving bytes and
   original manifests. Report partial/incomplete imports; do not mark them ready.
4. Verify expected anchors and required transitive child inventories/digests, schemas,
   scope, reference identity and runtime compatibility. Record local verification results
   separately from immutable publications. Do not rewrite absolute paths in old manifests.
5. Emit capability status and actionable missing/invalid artifact IDs. Mandatory failures
   make the affected capability unavailable and `/health/ready` fail when in the default
   profile. Optional absences are explicit; corruption is never reported as a successful
   empty dataset. No request-serving path repairs artifacts.

Large publications/bundles remain ignored. A fresh clone installs software but cannot
obtain accepted fitted models from source alone under the exhausted experimental budget.
Raw preprocessing reproducibility instructions are not permission to reconstruct training.
Initial import may preserve whole Stage B/C roots (~2.18 GB measured logical bytes),
rather than optimizing a minimal archive. No new archive is created or transferred now.

TD-16: consume the checked supplementary `summary.json` for the six missing validation
macro raw/final pinball fields, retaining source artifact and supplement provenance.
The summary hash is `f4216a3ef311df5fbda77566ef45a6a63246c443edfd566d14668b13569cc8f1`.
Do not overwrite original metrics, replace null by zero, recompute a benchmark or correct
the deferred reporting implementation. Missing supplement makes those fields explicitly
unavailable; other valid uncertainty evidence can remain accessible.

## 8. Resources, readiness and measurement

One Uvicorn worker, CPU only, one active heavy inference and at most two concurrent
read jobs. Shared admission gate: inference starts only when data-read jobs have drained;
new reads are rejected while inference owns the heavy gate, preventing nested DuckDB/model
pressure. Health/catalog status uses small in-memory metadata and bypasses heavy admission.
No unbounded waiting queue: reject capacity immediately with 429 and Retry-After 1 second.
Use a bounded worker-thread execution path for blocking work; do not run it on the event
loop. A disconnected request does not release admission until native work actually ends.
Do not claim thread cancellation kills LightGBM or DuckDB. Native hard-timeout isolation
is deferred unless measured failures demonstrate need.

Use one managed DuckDB connection per admitted operation, initial `memory_limit=1GB`
and two SQL threads, isolated `data/tmp/phase05/<operation-id>/` spill. Connections close
on success/failure; ordinary owned temporary cleanup follows the managed lifecycle.
Stale pre-existing directories are not automatically deleted. Initial configurable shared
active-spill ceiling: 1 GiB. Check headroom before work and monitor during it; stop/report
best-effort at breach, disclose sampling overshoot. DuckDB's limit is not a process cap.
Keep accepted model thread settings; execute horizons and U01 estimators sequentially.

Initial cache: at most eight loaded bundles (a U01 triple counts three), LRU eviction
only when unpinned; no in-use eviction. Warm default full-2025 ML03 h1 and B05. An
operation needing more bundles streams sequentially. Start with no persistent result
cache and no full-year feature cube. Cache byte/RSS growth is measured before optimization.
Snapshot capability identities at startup; artifact replacement requires explicit restart
and validation, not live model swapping. Liveness is process responsiveness; readiness
requires default dependencies validated and default resources initialized. Report optional
capabilities separately, without rehashing all artifacts on every health request.

Log bounded structured request ID, operation, status/code, duration, rows, model/data IDs,
cache hit/miss and resource breaches. Do not log full features, results, raw trips or user
filesystem paths. No external telemetry. Unknown exceptions produce a generic 500 response
and local diagnostic log. No stack trace/path in API errors.

The 16 GB machine is owner-supplied context. Measured onboarding storage: original/refitted
15-bundle sets 68,833,489/68,880,722 bytes; baseline UTC partitions 2025/Q1 2,063,249/512,727
bytes. These are compressed disk sizes, not RAM. A 672×263 float64 values array plus
three bool masks occupies 1,944,096 bytes before index/frame/features/copies. All-zone
history, Arrow/pandas conversions and native booster memory are additional. Runtime
latency/RSS measurements are now recorded in
[verification021](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/021-phase05-backend-verification.md); compressed disk sizes
remain distinct from measured memory.

Provisional engineering targets: warm query/replay p95 <=1s; warm primary all-zone
single-origin h1 inference p95 <=3s; cold default readiness <=30s; representative process
peak RSS <4 GiB. These are not scientific acceptance gates or unmeasured guarantees.
M05.5 reports deviations and proportionate remedies; material resource infeasibility
requires an owner decision, not hidden scope cuts or model changes.

Later benchmark protocol: record checkout, catalog hashes, machine/OS/CPU/RAM, package
versions, concurrency, threads, row groups, workload and actual timings. Use 30 sequential
requests per warm population after three excluded warmups: 24h all-zone observation map;
31-day single-zone observations; 24h all-zone single-model h1 replay; h1 all-zone ML03
inference; h1+U01; four-horizon ML03/B05 comparison; and an original-version case.
Use declared representative A/B origins, including autumn and March DST/cross-year context.
Additional two-read and capacity-rejection checks verify admission and responsive health.
Cold: five fresh-process default starts/model loads; distinguish OS-page-cache warm from
true disk-cold (not controlled without separate authorization). Report all samples,
nearest-rank p95, median/max, success/failure and timeout counts, including failed samples
separately rather than excluding them silently. Sample actual worker RSS/spill every 50ms
plus native process peak where available; record method and missed-transient limitation.
No scientific training/evaluation publication is rerun. Bounded inference parity checks
against retained rows use existing 1e-6 absolute/relative round-trip tolerance.

## 9. Geography and offline deployment

No boundary geometry is retained as of onboarding. Later acquire official TLC taxi-zone
boundaries linked from the [TLC data page](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
The TLC user guide documents the archive URL
`https://s3.amazonaws.com/nyc-tlc/misc/taxi_zones.zip`; resolve the current official link
and record redirects/exact retrieval URL at authorized acquisition, rather than assuming
the current page label identifies its actual format. The official
[NYC Open Data entry](https://data.cityofnewyork.us/Transportation/NYC-Taxi-Zones/8meu-9t5y)
is additional metadata, not permission to silently use a different geometry snapshot.

Record original bytes/SHA-256, URL, UTC retrieval time, metadata/version, applicable terms
and attribution before conversion. Project MIT licensing does not license this dataset;
preserve dataset terms and [NYC terms](https://www.nyc.gov/main/terms-of-use). Rights for
redistribution remain unverified and no external redistribution is authorized.

Proposed conversion tool is an isolated one-off GeoPandas/pyogrio/pyproj environment with
Shapely validation, subject to later dependency approval; no GIS dependency is required
in request serving. Inspect delivered `.prj`/CRS metadata, never assume an EPSG number.
Transform to GeoJSON WGS84 longitude/latitude coordinates (CRS84 axis order). Preserve
Polygon/MultiPolygon parts and holes. Reconcile attributes by integer LocationID against
retained lookup IDs 1–263, require Newark ID1 and reject unknown IDs. If multiple features
share an ID, document and validate a union by ID preserving all parts; do not drop parts
or repair invalid geometries silently. Missing/unexpected/invalid geometry blocks geometry
readiness pending resolution; non-map capabilities can still be explicit.

Start without simplification. If measured browser performance warrants it, preserve the
original and specify metric projected CRS, tolerance, topology-preserving algorithm,
software versions and area/boundary checks in a new derived manifest. Never invent shapes.
Record derived GeoJSON hash, counts, bounds, transformation and any simplification details.
Add explicit ignore rules for the proposed `data/reference/` assets during authorized
M05.3 implementation; the current ignore file does not yet cover that proposed directory.
Serve locally cached geometry with attribution, stable feature IDs and version/ETag.
Use a local blank-background style and zone outlines/fills. No paid token, mandatory tile
request, external font/sprite or street basemap. Test with network disabled.

Frontend uses native fetch, small typed adapters, React state/reducers, ordinary CSS and
CSS variables. Pin a supported **Node 24 LTS** patch in later implementation and record
it; observed local Node26 is not the release verification baseline. Choose released Vite,
React, TypeScript, MapLibre, ECharts and Vitest versions compatible with that Node baseline,
commit package-lock and use `npm ci`; no floating latest in reproducibility instructions.
Node24 is an LTS line in the [official release table](https://nodejs.org/en/about/previous-releases);
using it is a reproducibility choice, not a claim that the observed Node26 line lacks LTS.
Current [Vite](https://vite.dev/guide/) and [Vitest](https://vitest.dev/guide/) minimums
permit Node24 numerically; exact package/version interoperability is unverified until
approved resolution. Strict TypeScript includes `strict`, `noUncheckedIndexedAccess`,
`exactOptionalPropertyTypes` and no-emit type checking. Selective ECharts imports and thin
MapLibre/chart lifecycle components avoid duplicate wrappers/global state/UI kits.

API client: typed DTOs matched to OpenAPI, checked status/error envelope, timeout/abort
handling, finite/null validation for chart adapters and request-generation protection.
Do not blindly trust a TypeScript cast as runtime validation. Vitest covers client error
handling, stale-response rejection, temporal controls, missing-zero chart/map transforms,
interval identity and loading/empty states. Targeted real-browser tests cover keyboard
navigation, map/list/chart linking, explicit submit, offline assets and displayed provenance;
avoid full-library snapshots or implementation-mirroring tests. Browser tooling choice
(e.g. Playwright) and exact versions are checkpoint C implementation choices.

## 10. Local operator procedure and implemented frontend integration

The backend install/import/verify/start/stop procedures now exist in the
[operator guide](../apps/backend/README.md), with local Windows evidence in
[verification021](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/021-phase05-backend-verification.md). Native Ubuntu/hosted
checks remain pending. M05.9 implements the complete procedure below, with
[verification022](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/022-phase05-frontend-integration-verification.md) recording
actual local browser/offline/resource evidence:

1. Clone the accepted checkout; verify exact root-lock bytes, Python3.12 and pinned Node24.
2. Import local owner-provided artifacts using the catalog procedure; report optional gaps.
3. `uv sync --project apps/backend --locked`; validate package versions, reference relocation
   and default model compatibility. The original scientific environment remains separate.
4. `npm --prefix apps/frontend ci`, then `npm --prefix apps/frontend run build`.
5. Start from any CWD with explicit project/config paths using `python -m flowcast_app serve`;
   bind `127.0.0.1`, one worker, no reload in deployment. Backend serves compiled frontend,
   `/api/v1` and health on one origin; Node is not needed to serve the built assets.
6. Development alone uses Vite plus FastAPI and `/api`/`/health` development proxy to loopback.
   Restrict any CORS to known local development origins; deployment is same-origin.
7. Stop with Ctrl+C/SIGTERM: stop admission, drain active bounded work, close connections and
   release models/resources. Report incomplete work; never publish partial scientific output.

Troubleshooting must distinguish missing import/capability (503), wrong artifact/digest,
lock CRLF rejection (TD-17), incompatible versions, reference relocation mismatch, bad
origin/context (409), oversized query (422), busy service (429), missing built frontend
and occupied port. Do not suggest retraining, editing original manifests or disabling
identity checks. Native deployment is the acceptance path; no Docker/cloud setup now.


## M05.10 bounded remediation state

Independent verdict accepted by owner: Accept with targeted remediation (M1/L1–L4).
Application/API changes are confined to crossing-population presentation, model-specific
own support, configured preflight population limits, verified catalog discovery and mixed
retained-horizon eligibility/gaps. Evidence displays both retained A/B pooled crossing
populations with distinct supports/sources; it does not fabricate validation or grouped
all-finite statistics. Earlier model/scientific/temporal/availability contracts remain.
See reports023/024. M05.10 remains pending hosted CI and formal acceptance; no closure,
merge, cleanup or Phase06 authorization follows from a local pass.


## Phase 07 Checkpoint C implemented fifth view

Decision Allocation — Simulation is an additive lazy route `/decisions`. Opening it
only reads capabilities/completed experiment metadata. Explicit compute supports
source, epoch, scenario and policy selection, optional eight-logical/seven-physical
comparison, duplicate prevention, cancellation and stale-response suppression.
Planning exact evidence/feasibility/adjustment/runtime/provenance remains separate
from retained retrospective service coverage, utility, actual denominators and support.
H01 is read-only noncausal; q10/q50/q90 are uncalibrated marginal planning inputs.
Accepted offline geometry displays reference/recommended capacity differences and a
linked all-zone table. Units are not taxis; recorded pickups are not latent demand.
Four existing views remain. Fifth navigation wraps at narrow widths without CSS zoom.
Actual Chromium evidence at all four required sizes and verification findings are in
[integration report041](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/041-phase07-checkpoint-c-integration.md).
