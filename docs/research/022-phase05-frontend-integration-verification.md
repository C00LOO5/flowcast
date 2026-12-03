# Phase 05 Checkpoint C: frontend and native integration verification

**2026-12-03, Europe/Berlin. Local Windows evidence.** The owner accepted B locally
and authorized sequential M05.6–M05.9. These milestones are locally complete; owner
Checkpoint C review and M05.10 authorization remain pending. No independent review,
hosted CI, public deployment, push/merge or new scientific experimental fits occurred.

## Baseline and milestone record

Started clean on development/phase-05 at
`e9f13aa8ec12d8d3ba693291f1cbb3d1ef72cbe7`. Main/origin-main remain accepted
`69d0bc205f6e36c104905e305be6d16610986124`. Read AGENTS, accepted specifications,
ADRs020–023, [report021](021-phase05-backend-verification.md), debt and retention records;
inspected implementation and captured actual OpenAPI, not just design examples.

| Milestone | Local commit | Verified outcome |
|---|---|---|
|M05.6|`2a6d60b`|Isolated frontend lock/Node24, generated contracts/runtime validation, shell/state,6 Vitest/2 browser tests;375 regression tests,164.65s,92.95% combined coverage|
|M05.7|`e687016`|Official263-zone map, bounded observations/history, UTC/DST/nulls,11 Vitest/3 browser tests and actual visual checks;375 regression tests,178.34s,92.95%|
|M05.8|`f883b69`|Explicit replay/inference, independent U01, separate actuals, evidence/provenance;17 Vitest/5 browser tests;375 regression tests,178.21s,92.95%|
|M05.9|Final handoff commit|Single-origin deployment, controlled static routes, final regression/browser/identity/lock/resource/storage verification|

## Frontend structure and dependency isolation

`apps/frontend/` owns package.json/package-lock.json, .node-version, strict tsconfig,
Vite/Playwright configuration, tests and src:

```text
api/          generated OpenAPI types/schemas; checked native-fetch client
state/        UTC/calendar helpers, latest-request guards, bounded chart adapters
views/        Explore, Forecast, Evidence
components/   MapLibre map, selective ECharts chart, legend, forms/status, provenance dialog
styles/       ordinary CSS and shared design variables
```

React19.3.1/ReactDOM19.3.1, TypeScript7.0.2, Vite8.4.1/plugin-react6.3.1,
MapLibre6.20.0, ECharts6.1.0, Vitest5.1.2, Playwright1.65.2, Prettier3.10.2;
exact versions/transitives in the frontend lock. Prettier is development-only formatting,
not an additional UI framework. No router/global-state/UI kit/duplicate chart dependency.
Node24.23.0/npm11 is the baseline. Host26.6.0 was not replaced; an isolated Node24
runtime under ignored data/tmp/phase05-node24 supplied verification. Chromium159.0.8154.6
(Playwright build1255) is under ignored data/tmp/phase05-browsers.77 packages installed
by final npm ci. Python root/backend/geography locks remain byte-identical to B.

The small maintained scripts/export_application_contracts.py reads actual
create_app().openapi(), exports tracked TypeScript/schema JSON, and supports --check.
Runtime validation checks required fields, arrays/unions/enums and finite/null numeric
types before typed consumers receive data. Untyped catalog metadata has its own explicit
schema. This is a narrow exporter, not a large generated-client framework. Strict TS
includes noUncheckedIndexedAccess/exactOptionalPropertyTypes; drift check passes.

## Product and scientific behavior

The restrained dark atlas uses local system fonts, a map-first Explore, coordinated
zone/hour/version/horizon selection, explicit loading/error/missing states and native
keyboard controls. Search/borough filters change display, never all-zone F04 context.
All263 mapped zones including Newark are accessible by map, zone list/select and tables.
IDs264/265 are never forecast zones. The actual official geometry identity remains
`e04a9fcee14b03e2dd88ee77ab8a7196ef48bfcfd47bce973a01bea2ceec887a`.
No new geographical acquisition, invented boundary, simplification or repair.

Explore queries one UTC hour/all263 zones; selected-zone history is bounded48h or explicit
preceding28 local days/12 local months. Local offsets and23/25-hour boundaries preserve
accepted DST behavior; UTC controls never use host/New York labels as query arithmetic.
Zero is pale, positive counts use fixed shared bins >0–<10/10–<50/50–<100/100–<250/
250–<500/500+, unavailable is gray, filtered zones fade. Forecast maps reuse the same
scale. Incomplete aggregates remain null with observed-hour support/partial subtotals.

Retained replay reads accepted rows; validation is clearly diagnostic. Computed inference
requires submission, one origin, up to three point models/four horizons, one/all zones.
ML03/B05 defaults, advanced models, original/full-year gates and backend authority remain.
UI derives issuance/targets for display only; scientific computation stays in the backend.
Origin, logical issuance, target hour and actual computation time are separate. Shared
selection survives navigation; large result caches do not. Stale results are hidden or
explicitly marked with their original UTC labels, never relabelled as a newer selection.
Abort plus generation identity excludes stale completion. A bounded client sequencer
admits one API request at a time/up to eight pending selections, skipping cancelled queued
work. Server admission stays unchanged;429 has explanatory feedback and no automatic retry.

Charts distinguish up to24 rolling retained origins from sparse direct-horizon scatter
points. Missing/unqueried hours break lines. Actual observations require separate queries
and states distinguish not queried, unavailable, query failure and available zero. No
future actual enters inference. Raw/native/final/clipping/fallback/failure diagnostics and
curated identities are accessible. No ML fallback or modification of fitted parameters.
U01 h1 is separately identified, nominal80%/uncalibrated, with q10/q50/q90 and independent
median. No forced containment of ML03 or summed marginal citywide intervals.

Evidence reads accepted validation/A/B metrics, support/counts/undefined reasons, A/B
MASE scales and all uncertainty aggregations. Six validation macro-pinball values retain
the supplement's identity; original nulls are not zero or rewritten. The32.4828% reference
names Experiment B, January–March2026, h1 MAE, ML03 and preselected B05, with aggregate,
future and significance qualifications. Native dialog provides curated provenance and
dependency links, Escape/Close and focus trapping, without arbitrary workstation paths.
No latent-demand or live-TLC claim; completed-hour timeliness remains retrospective.

## Native deployment and focused integration corrections

One loopback Uvicorn worker serves the compiled build and existing ten product endpoints.
There is **no frontend server/Node runtime requirement after build**. UI routes are only
/, /explore, /forecast and /evidence, plus bounded generated asset names under /assets.
No broad SPA fallback, unrestricted filesystem mount or publication directory exposure.
Links/junctions/traversal are rejected. Index is no-cache; hashed assets immutable.
Missing build is503 frontend_unavailable; backend readiness still describes its existing
43-capability scientific profile. API-only configuration can disable frontend serving.
Source-derived PROJECT_ROOT locates the build independently from relocated artifact roots.
Dev alone uses Vite/FastAPI with a loopback proxy. Containers/cloud/auth/streaming remain
deferred. [Operator commands](../../apps/backend/README.md) cover import/build/start/stop.

Concrete integration corrections: unknown framework404/405 responses previously used a
different envelope; the application now normalizes them and preserves Allow. Product API
semantics/scientific behavior are unchanged. Static routes are excluded from product
OpenAPI; generated contracts still match. Temporary loading previously unmounted Explore
map/chart instances; retained instances now survive loads, with stale-map labels and
cleared/hidden charts. Actual browser element identity checks pass across selection/hour
changes. No accepted forecasting component was refactored.

## Browser and visual verification

Actual Windows11/Chromium159, CPU software WebGL (SwiftShader),1440×1000 and390×844.
Real accepted artifacts, no mocked API in the native smoke. Screenshots are actual browser
output, not mockups; representative desktop/narrow rendered pages were visually inspected.
Final full-page capture resets scroll to avoid sticky/fixed-element positioning artifacts.
Native dialog, zone selection, map rendering, controls, chart/legend readability, loading,
missing states, navigation/back/reload, focus and narrow overflow checks are covered by
actual and targeted synthetic browser checks. Tables have keyboard-focusable scrolling
and a narrow-screen scroll hint; zone lists/selects are map alternatives. This is not a
claim of a full assistive-technology/WCAG/device audit.

Final actual-artifact workflow: initial Explore at2026-03-31T04:00:00Z, zone161; Newark
selection and2025-11-02T05:00:00Z ambiguous-hour nulls; B retained replay at2026-01-02T03Z;
exactly **one** submitted full-2025/all263-zone ML03+B05 request at that origin with
h1/h3/h6/h24 and independent U01, then separate actuals; B metrics, validation macro
supplement and provenance. No scientific benchmark population was regenerated.
All four known UI paths returned HTML; unknown API/asset/data/arbitrary paths returned
404 JSON. Native run spawned no frontend serving process. External HTTP attempts,
WebSockets, page errors and browser-console errors: **zero**. Context routing actively
blocked non-loopback HTTP; this establishes essential runtime behavior, not merely a
loopback-binding assumption. Optional FastAPI developer/docs CDN UI is outside product
runtime and is not loaded by the application.

Evidence root (ignored/local): data/processed/phase05-frontend-verification-v1.

| Representative screenshot | Context |
|---|---|
|m059-final-explore-desktop.png|1440×1000, canonical/Q1 observations, zone161|
|m059-final-forecast-desktop.png|1440×1000, full-2025 ML03/B05 direct points+U01, separate actuals|
|m059-final-retained-replay.png|B accepted retained rolling origins, separate actuals|
|m059-final-evidence-desktop.png|B h1 final-common pooled metrics, frozen ML03/B05|
|m059-final-missing-dst.png|263 unavailable ambiguous-hour observations, Newark selected|
|m059-final-explore-narrow.png|390×844, actual geometry and missing state|
|m059-final-evidence-narrow.png|390×844, validation macro supplement and undefined fields|
|m059-final-provenance.png|Curated validation-supplement identity/dialog|
|m059-layout-forecast-narrow.png|Final targeted390×844 retained h1/U01 spacing, no additional computation|

m059-final-browser.json records UTC capture times, viewport/revision, catalog/geometry
identities, request statuses, computation request and resource snapshots. Screenshots
are working-tree evidence after f883b69; final handoff identifies the unchanged committed
implementation. No screenshot/model/geographical publication was externally distributed.

## Final comprehensive local checks

Standalone scientific327 tests pass/215.95s/**93.00%** combined statement+branch coverage.
Combined scientific/backend380 tests pass/212.37s/**93.05%**, unchanged90% gate. Breakdown
within combined data: scientific3369/3550 statements,950/1090 branches (93.08% combined);
application1093/1152 statements,279/324 branches (**92.95%**). Standalone/control-flow
coverage differences are reported as measured, not normalized to manufacture a metric.
Python tests use unique ignored basetemp/cache/COVERAGE_FILE paths. Five deployment tests
cover static/API separation, missing/disabled builds, MIME/cache behavior and linked paths.
Frontend17 Vitest tests and five mocked Chromium browser tests pass; no invented frontend
coverage percentage/perfect-coverage gate. Reproducible npm ci installs77 packages; strict
typecheck/production build and Prettier checks pass. Ruff lint/211-file formatting pass.
Backend/geography offline locks, OpenAPI export drift, whitespace/docs/examples/links and
scientific identity checks pass (final link check recorded with handoff evidence).

Existing Windows/Ubuntu CI design adds pinned Node, locked frontend install, schema drift,
format/unit/build checks and targeted synthetic Chromium on Ubuntu. Tests require no
ignored publications or live data downloads. Dependency/browser installation is setup;
no hosted run/push was triggered. Actual native Ubuntu remains pending.

Preservation:182 protected files,300 catalog files,43 capabilities and all30 bundles
verify unchanged; scientific src/tests/pyproject/root-lock diff against accepted main is
empty. Root lock SHA-256 remains
`7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555`.
Freeze/generalization/review anchors remain respectively2aec6cb0…/6e6d7afb…/64468266…
(full identities in accepted report021). Backend/geography locks also match B exactly.
Ledger3 StageA calls plus52 completed entries remains55/55; ledger SHA-256
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
TD13/15 behavior preserved, TD14/16 correction deferred, TD17 local Windows evidence
preserved with hosted cross-platform pending. TD20 accepted replay target miss unchanged.

## Integrated resources and limitations

Final native smoke ran without concurrent regression/performance workloads. Same16GB
Windows/Ryzen7 250 machine as report021. Actual worker native peak RSS357687296 bytes
(0.333GiB), sampled peak357400576, seven cached bundles (bound8), one hit/seven misses,
sampled spill0. Windows GetProcessMemoryInfo measures the actual worker, not launcher.
Browser CDP main-renderer JS heap snapshots range20.3–40.85MB; maximum used40846448 bytes
across ten snapshots. This is **not full browser RSS or a true peak**; workers/native/WebGL
memory are excluded. No uncontrolled resource behavior observed; no hard process cap claimed.

Single measured automation round trips (not median/p95 or stable tails): map/chart-ready
state1477.7ms after page navigation, zone filter51.5ms, selected-zone history278.1ms,
hour-query availability436.0ms. Readiness is an application state before a further700ms
visual settle; these are not exact pixel-presentation latencies. Cold multi-horizon+
U01 submission-to-result7605.3ms includes lazy validation/loading, four horizons, HTTP and
automation. It is not the warm single-horizon target. Geometry response body3871983 bytes,
measured transfer3872283 bytes,257.3ms, fetched once per application context. No basemap.
Compiled asset sizes/hashes are in compiled-assets.json; main245.99kB, map1077.64kB,
selective chart542.84kB, local worker556.63kB, CSS85.45kB. Gzip estimates in build output
are not claimed as native wire compression. Large-chunk warning retained as Low TD21.

Reuse accepted B warm measurements (h1 all-zone p951.130s, replay1.018s) with their30-sample
populations/qualifications; they were not rerun or optimized for this frontend checkpoint.
No scientific validation was weakened for latency. Desktop/narrow Chromium verification
does not establish every browser/device, true disk-cold behavior or native Ubuntu results.

## Genuine setbacks and disposition

Sandbox npm DNS failure was retried with authorized network. Initial strict build caught
schema weak-type/CSS ambient declaration errors; MapLibre6 needed named exports. Initial
real map was blank because default worker URL received HTML; explicit local worker asset
fixed it, with failed screenshots/logs retained. A browser native-select exact-label
selector timed out and was corrected to accessible-role selection. Initial evidence JSX
nesting error was fixed. Initial deployment tests had25 passes/three fixture-scope setup
errors; a local synthetic fixture corrected it, then targeted tests passed. The targeted
coverage observation67.05% was not used instead of the full90% gate. Final behavior tests
and scientific evidence pass; no repeated unrestricted audit or optimization loop.

The [retention inventory](../plans/phase-05-storage-retention.md) includes frontend/Node/
browser dependencies, builds, screenshots, synthetic fixtures and preserved evidence.
No retained artifact cleanup occurred. M05.6–M05.9 are ready for owner review and later
M05.10 authorization. Stop at C: no final independent review, hosted run, push/merge,
release, public deployment, Phase06 or new scientific experiments.

Final targeted visual remediation increased forecast chart top spacing to separate the narrow legend/axis label;17 unit tests, strict build and read-only native pointer/narrow/desktop checks passed again. m059-layout-* captures this final spacing. Actual map hover/click selected Midtown Center, then restored Newark; no additional computation. Main resource figures precede this display-only spacing adjustment.

Final storage snapshot2026-12-03T14:42:59Z:7,948,042,220 logical workspace bytes; identified new C roots720,893,273 bytes. Frontend dependencies220,693,895 bytes, current compiled build2,548,597 bytes, browser tooling304,943,006 bytes.52 retained local screenshots9,576,699 bytes include failed/successful evidence.42 exact synthetic/cache candidates162,804,252 bytes require separate owner approval; actual recovered0. Snapshot precedes final documentation/commit, no exact overall start-C growth delta is claimed. Final67-file local Markdown link check and nine JSON examples pass; no broken links.


## Bounded Checkpoint C product refinement — 2026-12-03

Owner technically accepted C and authorized this presentation refinement before M05.10.
Starting checkout was clean development/phase-05 at
0d9315da3f011e15ebfa114b28ff4e21cfb07caa. No new milestone, architecture, dependency,
scientific estimator, artifact, selection or evaluation population was introduced.
M05.10 remains unauthorized. The local refinement commit is recorded in the handoff.

Observed CSS used many8–11px labels. Shared tokens now establish16px root/15px body,
14px controls (minimum42px height),15px desktop navigation,13px secondary/table text
and12px technical labels. Headings/numerical references have stronger hierarchy;
chart axes use12px, chart text/HTML legend13px. Muted text is brighter. Spacing and
padding preserve the navy/mint analytical layout. No CSS zoom, global transform,
forced browser zoom or viewport scaling workaround. Resizing is only for the four
explicitly requested verification viewports. Charts/maps remain bounded/responsive.

A small presentation metadata module labels every B00–B06/ML01–ML03/U01 model with
its immutable ID. Stable ordering starts ML03/B05, then other advanced models;
fixed colors are shared by computed/replay charts, selected-zone results and evidence.
Mint observations, pale dashed retrospective actuals and lavender independent quantiles
remain distinct. Contracts/provenance IDs and underlying values are unchanged.

Forecast comparisons mark selected-origin logical issuance at origin+1 elapsed UTC hour.
Observation intervals completed before it are mint; separately retrieved actuals from
issuance onward are pale/dashed. This is a display partition, not altered inference.
Rolling replay explicitly states that every prediction has its own issuance and that
the marker/split refer to the selected origin only; an observation before that marker
is not implied to have been an input to an earlier rolling prediction. Direct horizons
remain sparse scatter points at exact target-hour keys. Missing hours remain null and
break lines; no interpolation/ML fallback/interval containment or aggregation is added.
The wrapping HTML legend shows complete labels on narrow screens. Exact native/failure/
metadata codes remain in detailed diagnostics; ordinary availability messages use concise
explanations. Absent actual-query rows remain availability unknown, distinct from
unavailable observations, unqueried actuals, undefined metrics, not-recorded fields and zero.
UTC display formatting is clearer; exact API keys/arithmetic and New York offsets remain.

The fixed accepted reference now emphasizes32.48% lower h1 MAE, with ML03=3.25 and
B05=4.81 pickups/zone-hour,567,817 scored zone-hours/263 zones, pooled final all-point-model
common support, Experiment B January–March2026. Display values are rounded; exact accepted
MAEs3.249910/4.813456 and32.4828% are retained in supporting text, taken from report016.
No scientific metric or comparison was recomputed. It explicitly stays fixed while the
selected evidence experiment changes, with existing aggregate/future/significance caveats.

Focused verification:23 Vitest tests pass, strict TypeScript/production build and frontend
Prettier pass; six synthetic Chromium browser tests pass (final6.6s). Added regression
coverage checks all model names/order/colors, fixed reference population, UTC/DST offsets,
issuance boundary including h1 actuals, null gaps, no input mutation, actual availability,
legend semantics, readable unscaled controls at all four sizes, selection independence
and retained diagnostic codes. Ruff lint/211-file formatting, OpenAPI drift and whitespace
checks pass. Unchanged Python/backend regression and performance evidence above is reused:
380 combined tests/93.05% coverage, unchanged90% gate. No backend/scientific tests or
performance populations were rerun for presentation-only changes. No coverage manipulation.

Actual retained-artifact browser runs used native integrated Windows/Chromium159.0.8154.6,
CPU software WebGL. Explore, missing autumn hour/Newark, retained B replay, computed
full-2025 ML03+B05 at2026-01-02T03:00:00Z (all263 zones/four horizons/U01), separate
actuals, B evidence, validation supplement and provenance all passed. Exactly one explicit
computed request occurred per workflow (two bounded smoke workflows total); neither is a
scientific benchmark rerun or fit. External HTTP attempts/WebSockets/console errors/page
errors were zero in both workflows; non-loopback HTTP was actively blocked. No frontend
server was spawned. Map hover/click, persistent map/chart instances, navigation and focus
checks pass. No changes to the accepted300-entry catalog/43 capabilities/30 bundles.

Desktop1920×1080/1440×900/1366×768 and narrow390×844 were captured at100% browser zoom,
devicePixelRatio1, visualViewport.scale1, CSS zoom1, with no document overflow. Evidence
includes viewport captures (actual density), full-page captures and forecast comparison
panel captures. Representative rendered images were visually inspected, including final
narrow computed Forecast, desktop Replay, desktop/narrow Evidence, Explore and DST nulls.
This remains targeted Chromium/keyboard verification, not a complete WCAG/assistive-device
or cross-browser audit. Color-pair sRGB contrast checks: body14.75:1, secondary9.43:1,
chart axes10.04:1, chart legend11.11:1, primary-button text8.99:1; no full WCAG claim.

Evidence is retained locally under data/processed/phase05-frontend-verification-v1:

| Evidence | Purpose |
|---|---|
|c-refinement-browser.json|Initial four-size matrix for all five representative states;60 screenshots|
|c-refinement-final-browser.json|Final wrapping legend, all-size computed/replay captures and complete real-artifact smoke;36 screenshots|
|c-refinement-explore-1440x900-viewport.png|Comfortable desktop Explore at100% zoom|
|c-refinement-explore-1920x1080-viewport.png|Wide desktop density/263-zone map|
|c-refinement-missing-dst-1366x768-viewport.png|Explicit ambiguous-hour unavailability/Newark|
|c-refinement-evidence-1440x900-viewport.png|Fixed accepted result and separate selected evidence controls|
|c-refinement-evidence-390x844-full.png|Narrow evidence/tables/scientific qualifications|
|c-refinement-final-forecast-390x844-comparison.png|Final complete wrapping legend/issuance/direct points/retrospective actuals|
|c-refinement-final-forecast-390x844-full.png|Final narrow computed Forecast full page|
|c-refinement-final-forecast-1366x768-viewport.png|Compact desktop controls and time semantics|
|c-refinement-final-replay-1440x900-comparison.png|Rolling replay, own-issuance qualification, same model colors|
|refinement-unit/build/final-synthetic-browser logs|Focused reproducible verification outcomes|
|refinement-preservation/readiness/contrast/storage JSON|Protected bytes, readiness, text-color pairs, file sizes/hashes|

The first narrow canvas scroll legend truncated long labels; visual inspection prompted the
single targeted wrapping-legend correction, then focused tests/browser captures passed.
An edit-script encoding/substitution error and strict-TS test-union error were corrected
before verification; no corrupted encoding or loosened types remain. The final addition
of conditional exact reason codes in expanded diagnostics was built/tested; successful
real-artifact captures have no such failure codes, so their visible content is unchanged.
No unrestricted redesign/review/optimization cycle was undertaken.

Preservation checks: all182 original protected files hash-match, including accepted
freeze/generalization/independent-review anchors; root lock remains exact
7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555. Python locks and frontend
lock are unchanged, source/scientific/backend tracked diff is empty. Verification-only
readiness reports all43 capabilities ready. Ledger SHA remains293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d,
55/55; no scientific fits, publication changes, downloads, external transfers or deletion.

The existing large-chunk warning/TD21 and accepted replay p95/TD20 remain unchanged in
scope; no optimization was attempted. Hosted CI/native Ubuntu and full browser RSS remain
pending/unmeasured as documented above. M05.10 is ready for owner authorization, not begun.
