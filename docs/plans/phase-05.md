# Phase 05: API and dashboard development

## Current formal acceptance status — 2026-12-03

The owner formally accepts Phase05/M05.1–M05.10; M05.10 is complete.
[Formal acceptance025](../research/025-phase05-formal-acceptance.md) records the decision, exact evidence, known limitations
and boundaries. Administrative closure checks are complete after regular PR5 merge, exact-head/main CI
and approved-only cleanup verification; the small closure-record PR and its final-main CI
complete the tracked administrative record.
The development branch/history, scientific identities and55/55 ledger are preserved.
No additional audit, dependency/scientific change or Phase06 work is authorized.
Earlier milestone authority/status entries below are historical records superseded by
this owner decision; they do not restrict the explicitly authorized merge/closure work.


**Date:** 2026-12-03. **Status:** M05.1–M05.10 formally accepted and complete.
Product merge/main CI and retention checks passed. Final closure documentation follows
its PR/main CI gates; exact final identities are in the immutable closure manifest.
Historical milestone details below retain their original execution context.

## Historical authority and fixed baseline

The owner accepted the read-only onboarding report and approved the application stack,
three product views, model/temporal contracts, dependency isolation, offline map direction,
native loopback deployment and initial bounds. Starting state was verified clean `main`
at `69d0bc205f6e36c104905e305be6d16610986124`. Work is on `development/phase-05`.
Current authority additionally permits approved frontend dependencies, browser tooling,
local screenshots, compiled integration and focused application corrections. No push/merge,
M05.10, scientific fits, external redistribution or publication regeneration.

Phase04 is formally accepted/closed. Preserve ML03 Poisson/F04/B05, both fitted versions,
all scientific evidence, TD13/15 behavior and the **55/55 completed** experimental ledger.
TD14 and TD16 implementation remain deferred. No Phase04 benchmark or new audit is needed.
Source of truth: [application specification](../application-specification.md),
[API specification](../api-specification.md), ADRs
[020](../decisions/020-application-architecture-and-dependency-isolation.md),
[021](../decisions/021-artifact-catalog-and-temporal-serving.md),
[022](../decisions/022-api-bounds-and-local-resources.md),
[023](../decisions/023-frontend-geography-and-local-deployment.md).

## Milestones and acceptance

Every milestone below has its own bounded scope. Rows beyond M05.9 describe future
execution blocks requiring owner authorization. Resources and verification in
the common rules apply to every implementation row in addition to row-specific details.

| Milestone | Scope and deliverables | Dependencies | Acceptance and verification | Resource constraints and explicit exclusions |
|---|---|---|---|---|
| M05.1 Architecture and specifications | Product/application/API specifications, four ADRs, phase plan, README/roadmap/log/debt updates, local commit | Accepted onboarding; clean baseline; owner documentation authority | Coherent endpoint/types/examples; model/version/issuance/context and request arithmetic checked; links/ADRs/whitespace; protected identities; documentation-only diff; checkpoint A owner review | Read-only artifact inspection and proportionate prose checks; no backend/frontend/config code, `.gitattributes` edit, catalog implementation, install/download, benchmark/training |
| M05.2 Application services and artifact lifecycle | Standalone backend project/lock; exact-lock policy; tracked catalog/import verification; config, registry/readiness, full-year/statistical adapters | Checkpoint A acceptance and explicit B authority, including package installation/lock and checkout correction scope | Frozen lock committed/working/freeze hashes agree on Windows/Ubuntu; source identity unchanged; compatible imports; mandatory/optional/corrupt capability tests; full15+15 registry/schema/scope/transform rejection; local import no overwrite; no fitting on serving path | One process; lazy cache<=8 bundles; bounded imports/validation; no new model fit, frozen artifact edits, generic framework or automatic data acquisition |
| M05.3 Historical and geographical access | Bounded observation/replay repositories; cross-year context; approved original/derived geometry with provenance | M05.2; separate official geometry acquisition/conversion-tool authority | Exact keys/masks/null/zero/DST and local aggregation tests using DuckDB; 672-grid/all-zone F04 context; bounded path/reference relocation; all IDs1–263 including Newark; no264/265; source/derived hashes and terms; offline asset readback | <=2 reads,1GB DuckDB/operation,1GiB active spill; no raw preprocessing rerun, invented geometry, concurrent downloads, basemap service or unapproved data redistribution |
| M05.4 Forecast-serving API | All approved endpoints/Pydantic contracts; origin eligibility, sequential inference and isolated statistical state; errors/provenance | M05.2–3 | All B00–B06/ML01–ML03 horizons plus U01 h1; single/all-zone requests; original/full-year gates; no issuance bypass; raw/native/final/null/failure semantics; retained versus computed evidence; API examples/OpenAPI agreement | One origin,<=3 point models,<=4 horizons; no fit/publication/startup statistical refit, batch origins or unbounded queries |
| M05.5 API verification and performance | API integration/admission/error tests; bounded retained-row parity; representative latency/RSS/spill report | M05.4 | Meaningful synthetic and actual bounded inference checks; health responsive under heavy work; row/span/backpressure rejection; documented30-sample warm/five-start cold protocol and all failures; owner reviews target deviations | Engineering targets1s/3s/30s/<4GiB provisional, not scientific gates; no scientific benchmark regeneration, model tuning or speculative caching/index work |
| M05.6 Frontend foundation | Pinned Node24/package lock; strict TS/Vite; typed fetch client, shared state/navigation/styles and test setup | Approved API contracts; explicit C authority including frontend installation | Reproducible `npm ci`, typecheck/build/Vitest; typed errors/nulls; stale-response and explicit-submission controls; keyboard loading/error/empty states | Small React/CSS structure; no UI kit/global state framework/second chart library, streaming transport or unnecessary page proliferation |
| M05.7 Interactive geographical dashboard | Explore map/list/table, borough/search/time controls, zone series and legends | M05.3, M05.6 | All mapped IDs accessible; map/list/chart state linking; missing versus zero; readable units; keyboard/list alternatives; local style/assets work offline | Bounded requests; no mandatory external tiles/fonts/sprites, polygon invention or arbitrary spatial queries |
| M05.8 Forecast and evidence visualization | Forecast/replay UI, model/version/horizon controls, U01 overlays, accepted comparison/evidence/provenance views | M05.4, M05.7 | Correct UTC target alignment and offset display; original/full-year restrictions; validation diagnostic badge; support counts/A-B MASE distinction; independent U01 identity/no forced ML03 containment; TD16 supplement; unavailable/stale states | Same query/inference bounds; no recalibration/reselection, citywide summed marginal intervals, latent-demand/live-data claims or arbitrary metric reruns |
| M05.9 End-to-end integration and local deployment | One-origin compiled deployment; dev proxy; local import/build/start/stop/troubleshooting guide; targeted browser flows | M05.5, M05.8 | Native Windows/Ubuntu setup; checkout/artifact relocation; current full builds/checks; offline runtime, keyboard flow, health/startup/missing-artifact failure, graceful shutdown; fresh-clone software plus explicit local artifacts | One loopback process, no reload in deployment; no containers/cloud/auth service; no external artifact transfer or invented clean-clone artifact availability |
| M05.10 Final verification and acceptance | Phase05 completion report, one independent review and targeted remediation, current hosted CI, storage/retention inventory and owner decision | M05.9; separate review/remote authority | No unresolved critical/high or supported-use material medium/mandatory failures; unchanged90% Python gate; frontend type/build/behavior checks; current Windows/Ubuntu CI; measured limitations/debt; owner acceptance | No repeated unrestricted audit cycles; no Phase04 audit/experiments; exact cleanup proposal only, deletion/push/merge/releases require their own owner authority |

## Common verification and resources

Implementation milestones add meaningful network-free synthetic tests and execute real
DuckDB transformations where relevant. Include boundaries, errors, invariants, future/target
perturbation, prefix equivalence, cross-year/DST/missing-zero distinctions, relocation,
schema/digest rejection and request-lifecycle controls. Full pytest with unchanged90%
combined statement/branch coverage, Ruff lint and formatting are required. Use existing
`.venv/Scripts/python.exe`/`.venv/Scripts/ruff.exe` for scientific checks, unique ignored
`data/tmp/` pytest basetemp/cache/coverage paths, and the separately locked app environment
for API integration once authorized. No coverage manipulation or redundant mirrored tests.
The later application-environment full regression must include both scientific and
application tests and measure both `flowcast` and `flowcast_app` with branch coverage
and the90% combined gate (for example explicit `--cov=flowcast --cov=flowcast_app
--cov-branch --cov-fail-under=90`). Root coverage's existing `source=flowcast` must not
silently omit new application code. Preserve the existing standalone scientific check too.
Frontend uses strict typecheck, reproducible production build, focused Vitest and targeted
browser tests; no invented percentage gate displacing meaningful behavior verification.

CPU-first16GB machine; one Uvicorn worker, one active inference or<=2 reads, no unbounded
queue, lightweight health outside heavy gate, sequential horizons, lazy bounded bundles,
managed DuckDB and isolated spill. Both31-day hourly span and50000-row bounds apply;
daily/monthly aggregation is explicit. Exact benchmark populations/methods and provisional
targets live in the application specification. Measure before optimizing. Unexpected
material incompatibility/resource infeasibility pauses dependent expansion for owner
decision, preserving valid completed work and honest negative results.

At phase boundary measure repository/ignored storage and inventory generated outputs.
Report exact candidate paths/bytes, retained evidence, regeneration and estimated net
savings. Preserve raw/reference/canonical/accepted model/evaluation/review/source/lock/
environment/history evidence. No deletion until owner approves an exact list and idle,
containment/link/hash checks pass. No broad cache/Git cleanup is implied.

## Execution checkpoints and exclusions

| Checkpoint | Owner review/authorization boundary |
|---|---|
| A | Accept M05.1 detailed architecture/contracts, then explicitly authorize B, necessary app resolution/install and scoped exact-byte checkout correction; settle geometry/tool acquisition authority |
| B | Autonomous sequential M05.2–M05.5 within accepted scope; present concrete API, artifact checks and measurements; obtain C authorization |
| C | Autonomous M05.6–M05.9 frontend/integration within accepted contracts and approved dependencies; present local application and evidence |
| D | Authorize M05.10 final verification, one independent review, targeted fixes, hosted CI and owner acceptance; push/merge/release remain explicit external decisions |

Resolve routine implementation choices without repeated confirmations within an authorized
block. Escalate major architecture/method changes, substantial unapproved dependencies,
external actions, credentials/raw changes and material scientific ambiguities. No technology
or dependency approval for Phase06/07 is inferred. Stop when accepted criteria pass;
nonblocking improvements become debt rather than an endless audit cycle.

## M05.1 execution record

Verified clean expected main and created `development/phase-05`; initial normal branch
creation failed at the sandbox `.git` write boundary, then the authorized operation succeeded
through escalation. Next available ADR IDs were020–023 and debt ID17. Read-only inspection
confirmed expected immutable anchors and exact lock mismatch. No checkout rule was applied.
Documentation verification/results and final local commit are recorded in the
[development log](../development-log.md). M05.1 completion is distinct from checkpoint A
owner acceptance. Stop after the local completion report; M05.2–M05.5 remain unauthorized.

## Checkpoint B authority and M05.2 local completion, 2026-12-03

The owner accepted M05.1/checkpoint A and authorized sequential M05.2–M05.5, including
app dependencies, scoped lock checkout correction, official geometry/tool acquisition,
local HTTP/inference verification and local milestone commits. Earlier no-implementation
statements are historical. No frontend, training, push/merge or external distribution.

M05.2 implemented the standalone editable backend environment, exact root-lock rule,
pinned runtime catalog, local import/verification, safe paths, capability checks, full-year
registry adapter, bounded lazy cache, saved statistics and managed admission/DuckDB resources.
Selected freeze and all30 bundles load. All40 shared installed lock packages preserve
scientific versions. Local Windows Git fixture checks with autocrlf true/false/input retain
the accepted lock hash; actual Ubuntu/hosted execution remains pending. Root Git blob,
scientific dependency declarations, source checks and original publications are unchanged.

Combined regression:335 passed/125.21s/91.71% combined coverage; final focused lifecycle
checks8 passed/3.70s after import ordering correction. Ruff lint/format passed. Dependency
and preserved-before evidence is under data/processed/phase05-backend-verification-v1.
The catalog pins293 files/42 capabilities at this milestone. No estimator was fitted.
M05.3 proceeds under the existing checkpoint B authority.

## M05.3 historical and geographical access, 2026-12-03

Implemented bounded projected DuckDB reads, exact UTC/mask validation, cross-year origin
context, explicit local-calendar aggregation, and verified retained-artifact/geometry access.
Hourly span and row limits reject before file access. Focused16 tests passed/3.40s.
Real readback includes autumn unavailable counts,25-hour incomplete day, December zone1
monthly712 pickups on744 available hours, and672×263 cross-year history. Full regression
evidence follows in the development log.

Official TLC boundary ZIP acquired2026-12-03T08:32:26Z from
https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip,1022574 bytes,
SHA-256 f6d711917bb4340f8f644d5366c51665489eb2d426dd1a4a55677721ae5adf17.
Requests received403 from the official HTML page; browsing verified its exact archive link,
and the authorized direct archive request succeeded. Original bytes/status/headers retained.
Isolated pyshp3.1.11/pyproj3.8.0/Shapely2.2.0 convert observed EPSG2263 to WGS84 lon/lat,
network grids disabled, stated transform accuracy4m. All263 unique IDs, Newark, source/
derived geometry validity and borough metadata reconcile; no missing/duplicate/unexpected
IDs, no264/265, no repair or simplification. Shapely emitted a deprecation warning for
ops.transform; execution succeeded and the exact conversion outputs remain immutable.
GeoJSON3871682 bytes/SHA-256 e04a9fcee14b03e2dd88ee77ab8a7196ef48bfcfd47bce973a01bea2ceec887a.
Publication manifest236acbf7ee3b23d666ec08c7d779e360e35252486a62bcea406439c539e7d7a2.
Original/source-page/acquisition/attribute/conversion evidence retained under ignored
data/reference/taxi-zones-v1. Applicable NYC terms/attribution recorded; no standalone
redistribution license established and no external redistribution authorized/performed.
Catalog now300 pinned files/43 capabilities. No scientific dependency/source/artifact change.

M05.3 full combined regression:343 passed in118.98s,91.62% combined statement/branch
coverage; Ruff lint and190-file formatting passed. No training or full scientific
evaluation populations were rerun. M05.4 proceeds under checkpoint B authority.

## M05.4 forecast-serving API, 2026-12-03

Implemented all ten approved product endpoints with typed Pydantic contracts, worker-thread
execution, admission/backpressure, request IDs/logging, JSON-safe errors and responsive health.
Forecasts reuse accepted feature/model functions and saved statistical summaries. B02/B06
replay isolated full history, B03/B04 preserve exact seasonal references, F04 single-zone
responses retain all-zone context. Original/full-year gates derive issuance server-side.
U01 h1 is separately identified; no training/fitting/ML fallback or scientific publication.
Retained replay is read-only and validation remains diagnostics; evaluation reads accepted
support/scales and TD16 supplement. Catalog/provenance expose verified identities without
workstation paths. Native frontend implementation remains unauthorized.

Permissioned real HTTP smoke passed all ten endpoints, including geometry304, A/validation
replay, actual uncertainty supplement and computed ML03/B05+U01. First sandbox attempts
stalled in Python Windows event-loop socketpair creation before application startup;
faulthandler located it, own stalled processes were interrupted, permissioned execution
succeeded. Direct lifecycle construction took about5.14s in a diagnostic run, not a
performance-tail benchmark. Synthetic41-test run passed/28.55s, app-only combined87.82%.
First full combined run368 passed/130.52s but89.77% missed the unchanged90% gate.
Added saved-statistics immutable-array/shape/zone and successful/failed lifecycle tests;
a misplaced test block was corrected after lint detection. Targeted five integrity/lifecycle
tests passed/2.69s. Final full regression evidence is recorded separately below.
Starlette warns that its existing httpx test-client path is deprecated; it remains
functional at the locked versions. No package upgrade/bypass was used to hide the warning.

M05.4 final combined regression371 passed/164.37s/92.34% statement+branch coverage;
unchanged90% gate passed, Ruff lint and199-file formatting passed. The prior89.77%
run remains recorded. Catalog generation is byte-idempotent, identity
b3e68de594df97e0f11117e4546de4ac79910bb4279b654abd9ee2f760228608.
M05.4 is locally complete; M05.5 bounded parity/performance verification follows.

## M05.5 final local verification and Checkpoint B completion, 2026-12-03

M05.2–M05.5 completed sequentially under owner authority. Milestone commits:
M05.2 bb30093, M05.3 b5ffab6, M05.4 7d4a4c2; the M05.5 commit identity is supplied
in the handoff. [Verification021](../research/021-phase05-backend-verification.md)
records exact commands, populations, failures, qualifications and results.

Final standalone scientific regression327 passed/171.23s/93.08% combined coverage;
scientific+backend375 passed/234.47s/92.95%, application subset92.52%. Unchanged90%
gate passes. Ruff lint/206-file formatting, offline backend/GIS locks, local links,
JSON examples and protected identities pass. Added Windows/Ubuntu synthetic backend
CI steps without triggering hosted execution. A new CLI test basename collision was
corrected before the successful final run; failed evidence remains retained.

Bounded parity covers63120 point rows and1578 independent interval triples across six
A/B origins, both versions, all263 zones/all models/all point horizons, cross-year/DST
and789 fallback rows. Maximum difference0.0 (statistical exact, ML1e-6 tolerance).
No scientific benchmark population, fitting or accepted publication was regenerated.

Five fresh-process starts median8.459s/max10.560s (OS cache uncontrolled). Thirty warm
requests per population after three excluded warmups: primary h1 all-zone p951.130s,
U01 option2.517s, four-horizon ML03+B052.331s;24h observation0.641s/replay1.018s.
Replay slightly misses provisional1s; TD20 documents response normalization cost and
practical impact. No speculative optimization. Actual peak worker RSS901111808 bytes,
eight cached bundles,323 hits/8 misses, sampled spill0. Health during inference200 in
3.36ms; overlapping read429; two reads200/200 and third429; oversized query422.

All182 protected files,300 catalog files,30 bundles and accepted anchor identities
verified. TD17 locally resolved Windows, Ubuntu/hosted pending; TD13/15 unchanged,
TD14/16 correction deferred; supplement served without changing original null fields.
No training, frontend, push/merge, hosted CI or independent review. Updated
[storage inventory](phase-05-storage-retention.md): no deletion; owner approval required
for27 exact synthetic/cache candidates totalling91661879 bytes. The local
[operator guide](../../apps/backend/README.md) provides install/import/verify/start/stop.

Checkpoint B is ready for owner review. Stop; M05.6–M05.9 requires Checkpoint C authority.

## M05.6 foundation, 2026-12-03

Owner accepted B and authorized C; verified clean expected e9f13aa on development/phase-05.
Installed isolated Node24.23.0 rather than using host26.6.0; exact frontend dependencies
and npm lock under apps/frontend preserve both Python locks. React19.3.1/TypeScript7.0.2/
Vite8.4.1/MapLibre6.20.0/ECharts6.1.0/Vitest5.1.2/Playwright1.65.2 resolve and build.
Small OpenAPI exporter generates tracked TypeScript/schema definitions from actual backend;
runtime validation precedes typed consumption. Three-view shell, controls/tokens, focus,
error states and abort+generation guards implemented. Map/chart features follow M05.7–8.
Six meaningful unit tests and two Chromium159 mocked browser tests pass, desktop1440×1000
and390×844 without overflow. Strict typecheck/build pass. Initial schema weak-type/CSS
declaration errors were corrected. Sandbox npm DNS failed; permissioned resolution worked.
Chromium/Node/tooling remain ignored workspace-local assets. Full regression evidence
is retained under data/processed/phase05-frontend-verification-v1.

M05.6 full regression375 passed/164.65s/92.95% combined statement+branch coverage;
unchanged90% gate, Ruff lint/207-file formatting and OpenAPI export drift check pass.
M05.6 is locally complete; M05.7 proceeds under existing C authority.

## M05.7 geographical Explore, 2026-12-03

M05.6 committed2a6d60b. Explore now serves one-hour all-zone maps, search/borough filters,
all263 keyboard-accessible zones including Newark, selected-zone chart and data tables.
UTC controls submit explicitly; local offset labels and23/25-hour calendar aggregation
retain accepted semantics. Fixed shared color bins distinguish zero/positive/unavailable;
filtered zones fade. History requests bound48h/28 local days/12 local months for one zone.
Geometry is cached once; map/chart instances dispose and resize; extents refit on resize.

First strict MapLibre build needed named imports for6.20. Initial browser run caught
the default worker URL resolving to HTML; explicit local worker asset corrected it.
First synthetic test used an unsuitable exact-label selector for a native select;
accessible-role selection fixed the test. Prettier3.10.2 development-only formatting
keeps hand-maintained TS/JSX/CSS readable. Vite reports large map/chart chunks; imports
are already lazy and selective, warning remains visible without arbitrary threshold changes.

Eleven Vitest and three synthetic Chromium tests pass. Actual-artifact Chromium159
desktop1440×1000 and390×844 rendered views were captured and visually inspected;
responsive map refit fixed cropped extent. Official263-zone map, Newark selection,
ambiguous-hour nulls, chart readability, no horizontal overflow, no console/page errors
or non-loopback requests verified. Evidence: m057-responsive-* in ignored frontend
verification root. Full scientific/backend375 passed/178.34s/92.95%; Ruff lint/208-file
formatting pass. M05.7 complete; M05.8 proceeds. No backend/scientific behavior changed.

## M05.8 forecast/evidence visualization, 2026-12-03

M05.7 committede687016. Implemented retained/computed modes, explicit submission,
catalog eligibility/capabilities, model/version/horizon/single/all-zone controls, advanced
point comparisons, geographical final predictions, raw/native/final/fallback diagnostics,
independent h1 U01 and separate retrospective actual queries. Rolling-origin lines differ
from sparse direct points; absent/unqueried hours create null gaps. Shared selection and
abort/generation guards prevent stale display. Client admission is bounded/sequential.

Evidence supports validation/A/B, metric support/counts/undefined reasons, A/B MASE scales,
all accepted uncertainty dimensions and six supplemented validation pinball values.
Curated provenance uses a native focus-trapped dialog. Optional metadata/evidence failures
remain explicit; no substitute observations, forecasts or geometries. Accepted32.4828%
headline remains experiment/horizon/metric/comparator-qualified. No backend scientific edit.

Strict typecheck/build,17 Vitest and five synthetic Chromium tests pass. Initial JSX
nesting error corrected before successful build. Actual-artifact Chromium159 workflow
passed with ten local screenshots: one retained load, one all-zone ML03/B05 four-horizon
computation plus U01, separate actuals, validation supplement/provenance and narrow evidence.
Observed one compute only; request shape/provenance recorded, no external requests or
console/page errors. Rendered forecast/evidence/narrow views visually inspected. Full-page
sticky capture positioning was corrected in the harness for final M05.9 captures; hidden
skip link and legend colors improved. Native peak RSS352514048 bytes, seven model bundles,
sampled spill0 for this bounded workflow, not another Checkpoint B benchmark population.
Full scientific/backend375 passed/178.21s/92.95%. M05.8 complete; native integration follows.

## M05.9 native integration and local Checkpoint C completion, 2026-12-03

M05.8 committedf883b69. Backend serves compiled frontend/API/health from one loopback
origin/one worker, no Node serving process. Explicit UI routes and bounded generated
assets reject traversal/links and never expose data roots or intercept API errors.
Known view reload/back navigation works. Missing/disabled builds remain explicit;
existing ten API endpoints/300 catalog entries/43 capabilities/30 bundles are preserved.
Framework404/405 normalization and persistent Explore map/chart lifecycles are focused
application-layer integration corrections, not scientific changes.

Final comprehensive checks: scientific327 passed/215.95s/93.00% combined coverage;
scientific+backend380 passed/212.37s/93.05%, app subset92.95%, unchanged90% gate. Reproducible
npm ci77 packages, strict TS/build/Prettier,17 Vitest/five synthetic Chromium tests,
Ruff211-file checks and offline Python lock/schema checks pass. Initial deployment
fixture-scope errors were corrected; failed logs retained. CI design extended for Node,
frontend and synthetic Ubuntu browser checks; no hosted run triggered.

Actual native Chromium159 workflow passes with ten final screenshots, real263-zone map,
Newark/missing DST, one explicit four-horizon ML03/B05+U01 inference, separate actuals,
validation supplement/provenance and narrow views. Additional targeted narrow retained
replay and map hover/click checks use reads only. Zero external HTTP/WebSocket attempts,
console/page errors; map/chart element identity persists across loads. Desktop/narrow
rendered captures visually inspected. Native peak RSS357687296 bytes, seven bundles,
sampled spill0; main-renderer JS heap snapshots up to40846448 bytes (not full browser RSS).
One-sample automation map/chart-ready1.478s, cold multi-horizon+U01 result7.605s; no p95
claim or repeated B benchmark. TD20 accepted unchanged; large lazy chunks tracked TD21.

All182 protected files,300 catalog files,30 bundles and accepted anchors verify unchanged;
three Python locks preserved, scientific tracked diff empty, ledger55/55. Local operator,
application/API specs, ADR evidence, README and retention inventory updated. See
[report022](../research/022-phase05-frontend-integration-verification.md) for exact evidence,
limitations and screenshot contexts. No cleanup, scientific fits, frontend artifact
distribution, public deployment, hosted CI, independent review, push/merge or Phase06.
Stop at C; M05.10 awaits explicit owner authorization.


### Checkpoint C bounded refinement status — 2026-12-03

Owner technically accepted M05.6–M05.9 and authorized one presentation/readability
refinement before M05.10. That refinement is locally implemented and verified; it does
not create another milestone or expand checkpoint D authority. Evidence and remaining
limitations are in the refinement appendix of [report022](../research/022-phase05-frontend-integration-verification.md).
M05.10/final independent review/hosted CI remain pending owner authorization.


## M05.10 targeted remediation and hosted CI

Owner accepted the independent verdict with targeted remediation: M1/L1–L4 are locally
corrected and verified. See [independent review023](../research/023-phase05-independent-review.md)
and [remediation024](../research/024-phase05-targeted-remediation.md).
387 combined tests/92.82% coverage (unchanged90% gate),327 scientific tests,24 frontend tests
and eight browser tests pass. No new fits; ledger55/55, protected182 files unchanged.
Hosted CI on development/phase-05 PR to main and formal owner acceptance remain required.
No merge, closure, cleanup or Phase06 is authorized. TD14/16/20/21 remain deferred;
TD13/15/17 identity checks are preserved. No unrelated debt remediation.


Phase05 is formally accepted and administratively verified closed: PR5 two-parent merge
07e2def, hosted main run47182839435,42 removed/20 retained roots,56,429,500 logical bytes
removed, protected identities/links unchanged and43 capabilities ready. M05.10 is complete;
55/55 ledger and all deferred debt remain unchanged. See [final acceptance record](../research/025-phase05-formal-acceptance.md)
and its immutable local completion manifest for final documentation PR/main CI identities.
Phase06 has not started.
