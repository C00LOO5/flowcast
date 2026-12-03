# Phase05 targeted remediation

**Starting revision:** b011d9f994ebfed2ac89dcbac1e8b9b648541680, clean development/phase-05.
**Authority:** owner accepted [independent review023](023-phase05-independent-review.md)
with one Medium/four Low findings; authorized their bounded correction, local gates,
commit/push/PR and hosted Windows/Ubuntu CI. No second audit or scientific experiment.
**Status at submission:** local remediation verified; hosted CI outcomes belong to the
exact PR head/run and completion handoff. Formal owner acceptance/merge/closure remain pending.

## Changes and exact retained results

| Finding | Implemented correction and verification |
|---|---|
|M1|A/B pooled U01 evaluations read both verified retained sources. New population_id/name, numerator/denominator, exact rates, count metrics and distinct support IDs/provenance. Evidence exposes both populations explicitly. Validation/group/macro all-finite statistics remain unsupported404; macro missing sufficient statistics remain null.|
|L1|Point native_own/final_own support IDs append model identity. A h24 B03=378,194 samples and ML03=378,720 have distinct support IDs; original MAEs preserved. Common support remains shared.|
|L2|Forecast preflight counts zones×(models×horizons+optional interval rows), before capability/context/registry work. Synthetic row_limit1 rejects two predictions with422 query_population_exceeded; exact-limit2 succeeds, including point+U01. Defaults unchanged.|
|L3|Catalog rejects unknown parameters422; typed CatalogData/ModelVersionInfo/EvidenceInfo expose verified fit/selection cutoffs, reference provenance and retained evaluation dimensions/groups. Missing discovery stays null. Discovery uses bounded worker-thread read admission. Generated OpenAPI/TS schemas match; native-fetch client consumes the typed contract.|
|L4|Mixed replay uses the latest eligible requested-horizon end, preserving individual bounds. B2026-03-31T12:00Z returns h1/h3/h6 and explicit h24 boundary_excluded gaps for ML03/B05. No fake point/value is added. UI gap notice and typed schedule_gaps persist; marker uses selected issuance rather than last available rolling origin. Single-horizon/computed rules stay intact.|

### Crossing values and provenance

A all finite: **11,678/385,295**, exact retained ratio **0.030309243566617787**,
display3.030924%. Available targets: **11,593/384,769**, exact retained ratio
**0.030129766171391147**, display3.012977%. B both populations have18,018/567,817,
ratio0.03173205451756464; supports/sources stay distinct despite numerical coincidence.
No prediction regeneration or replacement scoring is involved.

A all-finite source: historical-comparison-v1/uncertainty-populations.json,
provenance A-2025-1b2614be1e30, SHA-256
d87cc95b8fdb0ff84fa914b7cea5ee3abe9fe5fd4e9e30f34b36cb14c664cdb5.
A available-target source: historical-comparison-v1/uncertainty-metrics.parquet,
provenance A-2025-6709f2999236, SHA-256
d4a7332f5b5af2b1fe6ca04b9d164413bbfbf84542b7a6e2387a4708fbb9fbe4.
Full B source identities, exact row values, own supports and catalog metadata are retained
in verification.json. Count/rate sufficient statistics are read only where retained;
macro rates are not fabricated from pooled counts or assumed to have pooled denominators.
Original null/undefined values, U01 h1 scope, separate estimator identity and supplementary
validation macro-pinball evidence remain intact. No scientific source/dependency changed.

## Newly executed verification

- Focused synthetic backend/HTTP tests:33 passed/19.35s after fixture corrections. The new
  seven parametrized cases cover A/B distinct/coincident populations, unsupported dimensions,
  null macro statistics, own supports/catalog discovery and preflight limits/exact bounds.
- Scientific regression:327 passed/159.77s,93.08% combined statement+branch coverage.
- Full combined scientific/backend regression:387 passed/175.61s,92.82%, unchanged90% gate.
- Frontend24 Vitest tests pass, strict TypeScript/build/Prettier pass; eight targeted
  Chromium tests pass/8.7s. New browser cases assert both A crossing populations and mixed
  replay submission/boundary gaps; a unit regression covers selected issuance with missing
  latest retained origin. OpenAPI export drift, Ruff and documentation checks are recorded
  with final handoff evidence.
- scripts/verify_application_remediation.py independently compares API rows to both retained
  sources, verifies exact A/B values, own supports, catalog fields, mixed boundary replay,
  configured limits and protected identities. It never fits/regenerates publications.
- Real native loopback Chromium159 renders changed Evidence/Forecast at1440×900 and390×844;
  twelve viewport/full/detail screenshots retained. Zero external runtime HTTP requests,
  console/page errors and computed-inference requests. Representative images were visually
  inspected, including both crossing counts and h24 gap notices. Narrow tables retain the
  existing keyboard-scroll alternative; source/support columns may require horizontal scroll.

Commands use Python3.12/root or isolated backend environment, unique ignored basetemp/cache
and COVERAGE_FILE paths; frontend uses existing Node24/npm11/locked dependencies and local
Playwright Chromium. Reproduce the targeted retained check with:

```powershell
uv run --project apps/backend --locked python -B scripts/verify_application_remediation.py --output data/processed/phase05-targeted-remediation-local
npm --prefix apps/frontend test
npm --prefix apps/frontend run build
npm --prefix apps/frontend run test:browser
```

Full gate command remains pytest tests apps/backend/tests with --cov=flowcast
--cov=flowcast_app --cov-branch --cov-fail-under=90 and unique ignored basetemp. Native
real screenshots use scripts/verify_remediation_browser.mjs with the existing configured
PLAYWRIGHT_BROWSERS_PATH. Routine regression tests use synthetic fixtures without ignored
publications, downloads or external services. Existing backend performance, broad Phase04
parity, geography and unrelated review evidence were reused, not repeated.

Genuine setbacks: sandboxed TestClient execution stalled and was interrupted, then rerun
with native Windows socket permissions. Initial synthetic additions needed their artifact
index refreshed; absent optional catalog files needed explicit handling. Four targeted
failures were fixed. A new test filename initially collided with an existing scientific
module during combined collection; renaming the application test fixed collection without
changing scientific tests or import policy. Strict new gap schemas caught a mocked response
missing timestamps; the fixture was completed, not validation weakened. Logs remain retained.

## Preservation, evidence and remaining gates

All182 protected files,300 catalog entries and43 ready capabilities verify; accepted root
lock SHA-256 remains7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555.
Freeze configuration/generalization/Phase04 review anchors remain those in report023's
retained integrity.json; no original completion manifest changed. Ledger SHA-256 remains
293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d;55/55 completed.
Dependency locks, fitted models/transforms/feature contracts, accepted data and publications
remain unchanged. No calibration, fit, scientific benchmark or independent geometry rerun.

Ignored evidence: data/processed/phase05-targeted-remediation-v1 (verification.json,
regression/coverage/browser/build logs, screenshots, storage.json and SHA-256 evidence
manifest). Independent evidence is retained separately under phase05-independent-review-v1
with47 exact source copies and its hashed retention manifest (report023). New screenshots:
evidence-crossings-A-{1440,390}-{viewport,full,detail}.png and
replay-mixed-boundary-{1440,390}-{viewport,full,detail}.png. They depict actual artifact
responses; no mock screenshot or scientific artifact was distributed externally.

[Retention inventory](../plans/phase-05-storage-retention.md) records exact temporary fixture/
cache/build candidates and current measurements. No deletion occurred. Git temporary
objects are a separate authorization item, excluded from ordinary cleanup. TD13/15/17
identity behavior is preserved; TD14/16 scientific implementation corrections and TD20/21
performance/bundle work remain deferred. Known Starlette test-client deprecation persists;
no dependency change or warning suppression was used.

Hosted Windows/Ubuntu CI must run on the exact submitted revision, with unchanged quality
and coverage gates; results/run URLs are reported in the PR and completion handoff. Local
Windows checks do not prove hosted or native Ubuntu retained-artifact operation. This
remediation does not merge, formally close Phase05, authorize cleanup or start Phase06.


Submission checks: eight browser tests pass/7.5s,69 Markdown files have no broken local
links and nine JSON examples parse. Ruff215-file formatting/lint and generated contract
checks pass. Offline backend/geography lock checks resolve51/6 packages with no lock
changes. The initial uv sandbox cache permission failure was resolved using an isolated
workspace UV_CACHE_DIR; it did not require dependency changes or weakened checks.


### First hosted run and bounded checkout correction

PR5 submitted2208d76; run https://github.com/C00LOO5/flowcast/actions/runs/47176358927.
Ubuntu passed327 scientific tests/92.24% coverage and387 combined/92.52%, frontend24 tests,
build and eight browser tests. Windows passed327/93.12% and387/93.17%, then failed frontend
Prettier: Git's native CRLF checkout conflicted with the existing LF formatter policy in37
files. Dependencies, scientific checks and backend gates passed; this was a checkout issue.
Retained first-run job logs/status are ci-2208d76-{windows,ubuntu}.log and hosted-ci-2208d76.json.

Bounded correction: .gitattributes adds only /apps/frontend/** text=auto eol=lf, preserving
/uv.lock -text and every scientific lock/source identity. No formatter rule, threshold,
dependency or test was weakened. Synthetic Git core.autocrlf=true checkout verifies all
tracked frontend files and accepted root-lock exact bytes; frontend formatting passes.
The initial fixture wrongly also expected LF for .gitattributes itself (outside the scoped
rule); correcting that assertion preserved normal checkout behavior for other files.
Subsequent exact-head CI outcomes are retained in hosted-ci.json and reported in the PR/handoff.


Owner formally accepted M05.10 and all Phase05 milestones after corrected run47178090836
succeeded on both platforms at1a1dc5897bf2133d15d7fb55c57f9ee339fd4dd4. See
[acceptance025](025-phase05-formal-acceptance.md) for the current decision and pending
administrative merge/CI/retention steps. Earlier pending-authority statements are historical.
