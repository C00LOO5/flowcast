# FlowCast application specification

## Decision Allocation view (Phase 07)

**Decision Allocation — Simulation** lives at `/decisions`. It reuses the same local assets, keyboard-accessible controls, runtime response checks, and stale-request guards as the other four views.

The view displays **SYNTHETIC CAPACITY ALLOCATION** at all times. One capacity unit can serve at most one recorded pickup proxy in its assigned hour. Capacity does not represent a taxi, driver, fleet, or vehicle-hour. Each hour renews independently from a fixed historical reference, with no vehicle movement or carry-over state. Outputs make no claim about real trips, unmet demand, wait times, revenue, or causal savings, and the UI omits vehicle icons and routes.

Operators can inspect a completed experiment or submit one historical origin, model version/source, supported `D00`–`D07` scenario, and policy set. The screen keeps target interval, logical issuance, actual computation time, and provenance distinct. Opening the view or browsing metadata never launches an experiment or inference. Selecting `U01` policies (`q50`, `q90`, or the `q10` sensitivity) explains their uncalibrated marginal semantics and complete-triple requirement.

Panels show reference vs. recommended capacity and zone differences, a map linked to an accessible table, planning `F` alongside actual adjustment and cost, feasibility, exact vs. reference solver statuses and runtimes, common-support comparisons, and retrospective served/unserved/unused proxies. Future outcomes never enter compute inputs or results; they come solely from completed evaluation files. Missing values stay distinct from observed zeros, and empty, failed, resource-stopped, or pending states remain explicit. `P04` and `P06` share one physical result and are labeled as aliases rather than separate empirical wins.

Marginal quantile intervals are never summed across zones into a citywide band, and maps never imply demographic fairness. Newark Airport and the official polygons keep their attribution, with no external tiles, fonts, or routing services. Denominators appear alongside every rate, and zero-request or zero-capacity metrics stay undefined with a reason.

Compute requests stay single-flight with explicit submission and generation checks: switching views or inputs discards stale UI results without claiming to abort native work. HTTP 409, 429, and 503 responses surface clear recovery hints without retrying automatically or kicking off research jobs. There are no training, delete, reset, or replay-continuation controls. Browser and unit tests cover desktop and narrow widths, keyboard focus, legends and table fallbacks, error states, alias accounting, offline assets, and regressions across the first four views.

See the [decision optimization specification](decision-optimization-specification.md), [evaluation specification](decision-evaluation-specification.md), [API specification](api-specification.md), [Phase 07 plan](plans/phase-07.md), and [verification record](research/052-phase07-formal-acceptance.md).

## Phase 06 verification record (2026-12-06)

The [initial review](research/034-phase06-independent-review.md) flagged issues that were fixed in the [targeted remediation](research/035-phase06-targeted-remediation.md). The [follow-up verification](research/036-phase06-independent-remediation-verification.md) and [closure report](research/037-phase06-formal-acceptance.md) document the closed findings, retained evidence, and integration checks in [PR 7](https://github.com/C00LOO5/flowcast/pull/7). Closing Git and CI IDs live in `data/processed/phase06-closure-v1/completion-manifest.json`.

The accepted evaluation covers the bounded `R02` run. The original run remains paused at 355 of 672 origins, with `E9` finalized and `E10`–`E15` provisional. The remaining 317 origins, full-prefix drain, and original seven-day matrix stay deferred.

## Phase 06 Operations view

**Operations — Simulation** lives at `/operations` under the server's explicit route allowlist. Loading the view never starts a replay, and newly created runs start paused. See [integration verification](research/027-phase06-monitoring-and-operational-integration-verification.md) and [operational experiments](research/028-phase06-operational-experiments.md) for the recorded checks.

The banner reads **SIMULATED HISTORICAL OPERATION** in every state, including paused, failed, loading, and narrow layouts. The screen separates source period, virtual clock, actual wall execution times, logical issuance, target interval, reference activation, run/scenario/model IDs, requested vs. achieved pace, and state/reason. It is never labeled as live TLC ingestion or real-time historical issuance, and durable operational runs stay separate from retained replay and ad-hoc computed inference.

Controls cover bounded run selection/creation, start, pause, resume, step, and stop, displaying current phase and last committed boundary (no delete, reset, training, or model-swap actions). The primary profile runs `full-2025` `ML03/F04` + `B05` across all 263 zones for `h1`, `h3`, `h6`, and `h24`, with `U01` `h1` enabled by default. The server derives issuance and gates; clients cannot upload bundles, pick paths, or skip eligibility checks. Changing scientific settings creates a new run instead of mutating an existing one.

Panels report delivery, late, overdue, and rejected counts plus coverage; job/prediction failures and backlog; rolling MAE with `B05` paired support and separate own-support diagnostics; feature and prediction JS drift; `U01` coverage, width, pinball, and crossings; the durable alert timeline; zone/cohort drill-downs; and provenance. The UI keeps source-unavailable, missing delivery, effective missing feature, observed zero, pending outcome, insufficient support, inactive reference, provisional revision, and finalized window distinct. It never interpolates missing counts or sums zone intervals into citywide bounds. Acknowledgements do not resolve alerts, and suppressions require a reason and expiry without hiding evidence.

Status polling runs one bounded summary request at a time: every 2 wall seconds while running, every 10 s while paused or stopped, stopping when hidden, unmounted, completed, or failed (until manually refreshed). Poll cadence is not simulated arrival latency. Transient errors stay visible and keep retrying at the last accepted cadence (10 s before the first success). Manual refresh shares the same request owner and timer; hidden or unmounted views abort in-flight reads and re-schedule once visible. Nontransient 4xx and 429 responses wait for manual action rather than looping. Responses are validated against request generation, run ID, and revision before updating UI state. Rolling MAE selects the latest published revision per window identity, ordered by window end, preserving null gaps and stable model colors. Detail reads are explicitly paged, and controls disable while pending while keeping command IDs for retries. There are no SSE feeds or WebSockets.

Loopback `Host`/`Origin` checks and a same-origin per-start control token guard mutations (stored in memory only, never in URLs, `localStorage`, or logs). This is local single-user protection, not user authentication. The headless runner shares the same workspace lock and state rather than acting as a second concurrent host.

Normative contracts live in the [simulation specification](operational-simulation-specification.md), [monitoring specification](operational-monitoring-specification.md), [Operations API](api-specification.md#phase-06-operations-contract), [Phase 06 plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-06.md), and ADRs [024](architecture-decisions.md#adr-024)–[028](architecture-decisions.md#adr-028).

## Core application specification

Version 1.2, 2026-12-03. For the initial release record, see the [Phase 05 closure](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/025-phase05-formal-acceptance.md), [Phase 05 plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-05.md), [API specification](api-specification.md), and ADRs [020](architecture-decisions.md#adr-020)–[023](architecture-decisions.md#adr-023).

## 1. Scope and deployment

FlowCast runs as a local loopback dashboard backed by the frozen forecasting engine. The target is unreconciled recorded Yellow Taxi pickups per zone-hour for mapped IDs `1–263`, including Newark Airport; latent demand and live TLC feeds are outside scope. Forecasting is a retrospective simulation under the timely completed-hour assumption.

Default point model is `ML03` LightGBM Poisson/`F04`, with `B05` as default comparator. The scientific fit ledger is closed at **55/55**. The app reads retained artifacts and computes transient causal features on demand; startup and HTTP requests never train, tune, calibrate, download, preprocess raw data, or write scientific publications.

The backend uses FastAPI, Pydantic, Uvicorn, DuckDB, and Parquet. The frontend uses React, TypeScript, Vite, MapLibre GL JS, and Apache ECharts, served from the same loopback process. External redistribution of retained artifacts requires separate approval.

## 2. Core views

| View | Controls and behavior | Required states |
|---|---|---|
| Explore | Historical pickup map; UTC hour/date and New York offset labels; zone search, borough filter, selected-zone hourly series; daily and monthly exploration; keyboard-accessible zone table | Loading, observed zero, unavailable observation, out-of-range request, empty filter, missing capability, request error |
| Forecast and Replay | Explicit retained vs. computed modes; eligible origin, model version, horizon; `ML03`/`B05` defaults; advanced model comparisons; map of point forecasts and zone series; separate retrospective actual query; optional `h1` `U01` | Pending submit, loading, retained result, computed result, absent retained key, missing context, failed prediction, unavailable interval, stale result |
| Evidence and Provenance | Accepted validation, A, and B metrics; pooled, per-zone, and macro views; native/final and common/own support; uncertainty coverage, width, pinball, and crossings; artifact identities and caveats | Undefined metric with reason and counts, missing optional evidence, integrity failure, diagnostic-period badge |

Navigation uses a shared header and a provenance drawer instead of deeply nested pages. Zone, version, horizon, and selected UTC time live in typed React reducers, with validated non-sensitive selections mirrored to the URL (never filesystem paths). Filtering by borough changes which zones appear on screen, not the all-zone `F04` feature population. Less-used models sit inside comparison controls rather than crowding the main toolbar.

Editing inputs in computed mode marks the previous result stale and waits for explicit submission. Requests abort on input change and are checked against generation and selection keys before updating state. Retained playback steps through real retained origin keys and stops at boundaries without synthesizing missing hours. Missing hours and intervals are never interpolated. Legends pair color with labels or patterns so zero stays distinguishable from unavailable, paired with readable units and an accessible table view. All controls have labels, keyboard support, and visible focus.

## 3. Time, target, and inference integrity

Origin `o` labels observed interval `[o, o + 1h)`, logical issuance is `o + 1h`, and horizon `h` in `{1, 3, 6, 24}` targets `[o + h, o + h + 1h)` in elapsed UTC hours (`h1` starts right at issuance). Actual compute timestamps are recorded separately and never presented as historical issuance.

UTC RFC 3339 timestamps are authoritative; local displays use `America/New_York` with explicit offsets. Repeated autumn DST local labels map to distinct UTC keys whose accepted targets stay unavailable (combined local autumn counts are never split across them). Spring has no fabricated local `02:00`. Missing coverage and ambiguous hours stay null, never zero.

Issuance is always derived server-side, and any client-supplied issuance field is rejected. Original selected-model serving requires issuance `>= 2025-11-01T04:00:00Z`; `full-2025` serving requires issuance `>= 2026-01-01T05:00:00Z`. The same gate applies to their statistical comparators. Validation diagnostics are a separate retained-evidence mode, not a shortcut around serving gates.

Inference sees observations only through `o`. Future actuals and their flags are fetched separately by the UI and never enter features or model selection. ML context uses the exact 672-position UTC grid `[o - 671h, o]` (bounded at dataset start where allowed). Null counts inside present grid rows are fine; absent required grid rows reject inference. Single-zone `F04` responses still read all 263 zones for city and borough aggregates before slicing the response.

Compute calls `ml_inference.inference_features`, `predict`, and `predict_quantiles` with frozen transforms — no fitting or updating from request data. Finite raw ML outputs clip nonnegative without rounding (`native` = constrained before fallback; `final = native`). Nonfinite outputs stay explicit failures with **no ML fallback**.

`U01` runs three independent `h1` estimators (`q0.1`, `q0.5`, `q0.9`), keeping raw, clipped, and ascending rearranged values plus crossing flags and complete-triple availability. One failed member marks the interval unavailable. Nominal 80% does not imply calibrated coverage, the interval need not contain `ML03`'s point forecast, and zone intervals cannot be summed into citywide uncertainty.

Accepted native/final and common/own support, undefined denominators, and distinct A/B MASE scales stay intact. Validation drove model selection; Experiment A used exposed 2025 data; Experiment B used Q1 2026, reserved before acquisition and scoring based on the author's reported lack of prior examination of the data and forecasting outcomes (not independently verified).

## 4. Model versions and data coverage

| Product version | Fit targets (half-open UTC) | Logical selected availability | Earliest serving origin |
|---|---|---|---|
| `original-2025-jan-aug` | `[2025-01-01T05:00:00Z, 2025-09-01T04:00:00Z)` | `2025-11-01T04:00:00Z` | `2025-11-01T03:00:00Z` |
| `full-2025` | `[2025-01-01T05:00:00Z, 2026-01-01T05:00:00Z)` | `2026-01-01T05:00:00Z` | `2026-01-01T04:00:00Z` |

| Models | Horizons | Original and `full-2025` artifacts | Context behavior |
|---|---|---|---|
| `B00` / `B01` / `B05` | 1 / 3 / 6 / 24 | Saved A/B summaries (`B00` deterministic) | Zero, frozen zone mean, or frozen target-local weekday/hour mean; accepted fallback |
| `B02` | 1 / 3 / 6 / 24 | Same fitting/version contract | Latest available observation back to dataset start (no 672h cutoff); records source timestamp and age |
| `B03` / `B04` | 1 / 3 / 6 / 24 | Same fitting/version contract | Exact `target - 24h` / `168h` observation; falls back instead of using nearest neighbor |
| `B06` | 1 / 3 / 6 / 24 | Saved summaries, `alpha = 1.0` | Seeded from first available training observation; causal updates only; never seeded from evaluation |
| `ML01` Ridge | 1 / 3 / 6 / 24 | 4 bundles/version (`alpha = 10000`, `F04`) | Shared origin-bounded ML context and fitted sparse transform |
| `ML02` L1 | 1 / 3 / 6 / 24 | 4 bundles/version (`T3`/749, `F04`) | Shared ML context and fitted category maps |
| `ML03` Poisson | 1 / 3 / 6 / 24 | 4 bundles/version (`T3`/1000, `F04`) | Default; shared ML context and fitted category maps |
| `U01` | 1 only | 3 bundles/version (`T3`/749, `F04`) | Separate quantile triple on `h1` features |

Observations span `[2025-01-01T05:00:00Z, 2026-04-01T04:00:00Z)` (12 canonical 2025 months plus Q1 2026 baseline partitions). Last origin with retained historical context is `2026-04-01T03:00:00Z`. Computed targets past that date may still return with actuals marked unavailable.

| Retained evidence ID | Target period (half-open UTC) | Version and use |
|---|---|---|
| `validation-2025` | `[2025-09-01T04:00:00Z, 2025-11-01T04:00:00Z)` | Original models, research diagnostics only |
| `A-2025` | `[2025-11-01T04:00:00Z, 2026-01-01T05:00:00Z)` | Original models, exposed historical comparison |
| `B-2026` | `[2026-01-01T05:00:00Z, 2026-04-01T04:00:00Z)` | `full-2025` models, accepted temporal evaluation |

Each horizon's retained schedule starts at `period_start + (h - 1)h` (origin `period_start - 1h`) and ends before `period_end`, excluding the first 0, 2, 5, and 23 target hours (0, 526, 1,315, and 6,049 zone keys per model). Validation and Experiment A keep separate schedules without inventing rows across their seam.

## 5. Application components

| Component | Contract and reuse |
|---|---|
| Configuration | Immutable validated paths, expected digests, loopback host, and query/read/inference/cache/spill limits (env overrides move locations only, never model identities) |
| Artifact catalog | Server-controlled explicit paths, expected hashes, and capability dependency graph (no recursive globbing across policies or audits) |
| Observation repository | Parameterized DuckDB/Parquet reads reusing `InputScope`, `load_ml_panel`, `Panel`, and bounded-history validation |
| Replay repository | Reads retained prediction, reference, and evaluation rows without recomputing; keeps schedule gaps and statuses |
| Registry and lifecycle | Verifies completion markers, inventories, digests, dependencies, source identity, schemas, and fitting scope; immutable models in a bounded lazy cache |
| Forecast service | Validates request/eligibility, loads sealed origin-bounded context, builds shared features, runs horizons sequentially, attaches provenance, slices zones last |
| Statistical adapter | Loads saved `Fitted` arrays without calling `fit()`; runs fresh request-isolated `BaselineState` replay through origin |
| Quantile adapter | Validates matching version, `F04`, `h1`, and exact three alphas; calls `predict_quantiles` |
| Evaluation access | Reads accepted summaries, support, and supplements without rerunning scoring |
| Provenance access | Curated opaque IDs, hashes, source/dependency identities, and caveats (no arbitrary filesystem browsing) |
| HTTP layer | Pydantic contracts, normalized errors, request IDs, and serialization (no forecasting math) |
| Health, logging, and resources | Capability-aware readiness, lightweight liveness, bounded concurrency, and structured logs |

The backend calls library functions directly rather than spawning CLI subprocesses, while keeping `forecast`, `ml-validate`, `ml-predict`, and other CLI commands intact. It avoids `data.load_panel` (which targets legacy annual 2025 paths) and never invokes Stage C publication or fitting orchestration to serve predictions.

### Full-2025 adapter and statistical isolation

The `full-2025` adapter reads `refitted-models-v1`, verifies its index, frozen-ledger hashes, and original freeze anchor, and checks that all 12 point and 3 quantile keys are present. Relative model paths must stay inside the configured Stage C root (no absolute paths, escapes, or symlinks). Checks cover bundle manifest digest, per-key config, transform digest, ordered `F04` contract, horizon/objective/quantile, full-2025 exclusive cutoff, canonical 2025 manifest (all 12 months, no Q1 data in fit), and optional Ridge engine identity, reusing `load_model`. Original models reuse `load_freeze` and `frozen_model` unchanged.

Statistics load from `references/A-statistics-v1/statistics.npz` and `statistics-B-v1/statistics.npz` after validating distinct manifest layouts, digests, zone order, shapes, `alpha`, and cutoffs. Stateful `B02` and `B06` replay from dataset start on a fresh `BaselineState` per request so mutable state never leaks between origins or requests.

## 6. Dependency isolation and exact-byte checkout policy

```text
uv.lock                         # accepted scientific lock, preserved
pyproject.toml                  # accepted scientific project
src/flowcast/                   # accepted scientific components
apps/backend/pyproject.toml     # separate uv project; not enrolled in root workspace
apps/backend/uv.lock            # separate application lock
apps/backend/src/flowcast_app/  # HTTP and application adapters
apps/backend/tests/
apps/backend/runtime-catalog.json
apps/frontend/package.json
apps/frontend/package-lock.json
apps/frontend/src/{api,state,views,components,styles}/
apps/frontend/tests/
docs/{application-specification,api-specification}.md
data/processed/                 # ignored immutable scientific publications
data/reference/                 # ignored original and derived geometry with provenance
data/tmp/phase05/               # ignored isolated temp workspace
```

`apps/backend/pyproject.toml` depends on `flowcast` as an editable path dependency (`../..`) via `[tool.uv.sources]` alongside FastAPI, Pydantic, Uvicorn, and dev tools (see the [uv path/editable docs](https://docs.astral.sh/uv/concepts/projects/dependencies/)). Scientific packages and transitives are pinned to the exact root-lock versions on Python 3.12 (`numpy 2.5.5`, `scipy 1.18.1`, `scikit-learn 1.9.1`, `lightgbm 4.7.0`, `duckdb 2.0.1`, `pandas 3.1.1`, `pyarrow 26.0.1`).

The editable install keeps `flowcast.config.PROJECT_ROOT` anchored at this checkout, preserving root `uv.lock` and source checks; wheel-only installs inside `site-packages` aren't supported.

During onboarding, `load_freeze()` rejected a CRLF-converted `uv.lock` (`TD-17`, distinct from `TD-13`'s source checks). Expected SHA-256 is `7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555` (531,279 bytes, matching committed Git bytes and LF-normalized bytes). The broken CRLF working copy was 534,125 bytes with 2,846 CRLF pairs (SHA-256 `3a48e3f88890e937e5385217027dde3e6cca4270502d338f066b085422e54392`). The `.gitattributes` rule `/uv.lock -text` stops Git from rewriting line endings on that file (see the [gitattributes specification](https://git-scm.com/docs/gitattributes)).

## 7. Runtime catalog and local artifact import

The tracked catalog uses `phase05-runtime-catalog-v1`, listing each entry's opaque ID, role, root alias, bounded relative path, expected SHA-256, schema version, dependencies, capability membership, scope, and provenance links. Moving the workspace root never overrides expected hashes, and the app never auto-picks the newest directory.

Root anchors recorded on 2026-12-03 (children bind through their manifests and registries):

| Entry | Path under `data/processed/` unless noted | SHA-256 |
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
| Lookup (`data/raw/`) | `taxi_zone_lookup.csv` | `1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed` |

The catalog enumerates original and refitted bundles, A/B statistics, quantile triples, validation predictions, Phase 03 statistical baseline rows where full statuses require them, and the validation uncertainty supplement. Default readiness requires `full-2025` observations, reference lookup, `ML03` `h1`, and `B05`. Because strict freeze validation walks all 15 original model manifests and selection dependencies even when one model is requested, missing shared prerequisites disable every dependent capability.

Local import (`python -m flowcast_app import --source-workspace ...`):

1. Inspect catalog requirements against the local source copy (no network fetch, no training fallback).
2. Keep destinations inside the configured workspace; reject escaping paths, symlinks, overwrites of existing publications, and incomplete manifests.
3. Verify and reuse existing valid files in place; otherwise copy required roots preserving bytes and original relative structure.
4. Check root anchors, child inventories/digests, schemas, reference identity, and runtime compatibility without rewriting absolute paths inside historical manifests.
5. Report per-capability status and missing or invalid artifact IDs. Corruption never passes as an empty dataset, and request handlers never repair artifacts.

For `TD-16`, the app reads the six missing validation macro raw/final pinball fields from the checked supplement `summary.json` (`f4216a3ef311df5fbda77566ef45a6a63246c443edfd566d14668b13569cc8f1`), keeping source and supplement provenance separate without altering the original metrics file.

## 8. Resources, readiness, and measurement

One Uvicorn worker runs CPU-only, allowing at most one heavy inference or two concurrent read jobs. Inference waits for active reads to drain, and new reads wait while inference holds the gate. Health and catalog metadata bypass heavy admission. Contention returns HTTP 429 (`Retry-After: 1`) immediately with no background queue. Disconnecting a client doesn't release admission until the underlying native call finishes.

Each admitted operation opens one managed DuckDB connection (`memory_limit=1GB`, 2 SQL threads, isolated spill under `data/tmp/phase05/<operation-id>/`, 1 GiB active-spill ceiling), closed on both success and failure. The LRU bundle cache holds up to eight loaded bundles (a `U01` triple counts as three), evicting only unpinned entries and warming `full-2025` `ML03` `h1` and `B05` at startup. Capabilities snapshot at startup; replacing artifacts requires a restart.

Structured logs record request ID, operation, status/code, duration, row count, model/data IDs, cache hits/misses, and resource breaches without features, trip data, user paths, or external telemetry. Unhandled errors return a generic 500 response with no stack trace or filesystem path.

Engineering targets during benchmarking were p95 `<= 1 s` for warm queries/replay, p95 `<= 3 s` for warm all-zone single-origin `h1` inference, `<= 30 s` cold readiness, and `< 4 GiB` peak RSS (30 sequential requests per workload after 3 excluded warmups, plus 5 cold starts and concurrency/health checks). Actual measurements and deviations live in [verification report 021](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/021-phase05-backend-verification.md). On disk, the original and refitted 15-bundle sets occupy 68,833,489 and 68,880,722 bytes, and baseline UTC partitions occupy 2,063,249 bytes (2025) and 512,727 bytes (Q1 2026) — compressed storage sizes, not RAM footprints.

## 9. Geography and offline frontend

Zone boundaries come from TLC's official `taxi_zones.zip` (listed on the [TLC data page](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), archive URL `https://s3.amazonaws.com/nyc-tlc/misc/taxi_zones.zip`; see also the [NYC Open Data record](https://data.cityofnewyork.us/Transportation/NYC-Taxi-Zones/8meu-9t5y)). Source bytes, SHA-256, retrieval time, attribution, and [NYC terms of use](https://www.nyc.gov/main/terms-of-use) stay recorded in the local manifest; FlowCast's MIT license does not cover upstream TLC data, and external redistribution needs separate approval.

[convert_application_geography.py](../scripts/convert_application_geography.py) runs inside the separate `tools/geography/` environment (`pyshp`, `pyproj`, `shapely`), so serving needs no GIS packages. It reads the archive's `.prj`, reprojects unsimplified Polygon/MultiPolygon rings (with holes) to WGS84/CRS84 lon/lat, and validates `LocationID` `1–263` (including Newark ID `1`) against `taxi_zone_lookup.csv`, rejecting missing, duplicate, or invalid geometries. Original and derived files live under ignored `data/reference/` and are served locally with ETag/version and a blank-background MapLibre style — no external tiles, fonts, sprites, or API keys.

The frontend uses React, TypeScript (`strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`), Vite, Vitest, Playwright, native `fetch`, CSS variables, and thin MapLibre/ECharts wrappers pinned to Node 24 (`apps/frontend/.node-version`; see [Node releases](https://nodejs.org/en/about/previous-releases), [Vite](https://vite.dev/guide/), and [Vitest](https://vitest.dev/guide/)). API adapters validate responses at runtime rather than trusting casts alone.

## 10. Local operator steps and verification notes

For step-by-step commands, see the [backend operator guide](../apps/backend/README.md). Measurements and offline browser results live in [backend verification 021](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/021-phase05-backend-verification.md) and [frontend verification 022](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/022-phase05-frontend-integration-verification.md):

1. Clone the repository and confirm exact root `uv.lock` bytes, Python 3.12, and Node 24.
2. Run `uv sync --project apps/backend --locked` (keeping the scientific environment separate).
3. Import a local artifact copy and run `flowcast_app verify` to check digests and default model compatibility.
4. Run `npm --prefix apps/frontend ci` and `npm --prefix apps/frontend run build`.
5. Run `python -m flowcast_app serve` bound to `127.0.0.1` with one worker and no reload (Node isn't needed at serve time).
6. Use Vite's dev proxy to loopback only during local UI development; production serving is same-origin.
7. Stop with Ctrl+C or SIGTERM so admission closes, active bounded work drains, and DuckDB connections close cleanly.

Troubleshooting should distinguish missing capabilities (503), bad digests, CRLF lock conversion (`TD-17`), version mismatches, reference-override mismatches, bad origin/context (409), oversized queries (422), contention (429), missing `dist/`, and occupied ports — never suggest retraining, editing sealed manifests, or disabling hash checks.

The [Phase 05 independent review](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/023-phase05-independent-review.md) and [remediation report](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/024-phase05-targeted-remediation.md) verified crossing populations, model-specific supports, population bounds, catalog discovery, and mixed-horizon replay (storing pooled all-finite and available-target crossing populations for A and B without inferring validation or grouped all-finite stats).

For Decision Allocation (`/decisions`), the lazy route opens by reading only capability and completed-experiment metadata. Explicit compute runs single-origin comparisons (up to eight logical / seven physical policies) with duplicate prevention, cancellation, and stale-response guards, keeping planning outputs separate from retrospective outcome totals and marking `H01` noncausal and read-only. Chromium checks at all four required viewports are recorded in [integration report 041](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/041-phase07-checkpoint-c-integration.md).
