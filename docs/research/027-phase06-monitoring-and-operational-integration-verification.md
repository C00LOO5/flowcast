# Phase 06 monitoring and operational integration verification

## Execution status — 2026-12-04

Owner accepted B and authorized this overnight assignment. M06.6–M06.8 implementation
passes its latest exact-code gate below; this report is a progress record, not
Checkpoint C acceptance. M06.9 execution status is tracked separately in report028.
No M06.10 review, hosted CI, push, merge, training or scientific publication change.

Starting branch development/phase-06, clean at72423163e0f2ee16cdff73add9cfb79b22030c26.
Main/local origin-main remain c308c9ae96b6d624566b572e012d2fb8aaa4bc21. All332 protected
files and all71 B evidence-manifest members verified before implementation. Ledger55/55.

## Storage, references and scientific reuse

ADR029 and report029 record the measured TD22 diagnosis, lossless schema2, exact sample
readback, small real-artifact prediction parity, immutable schema1 access and selected
conditional envelope. Accepted R01 was inspected read-only, not migrated or repeated.
Store snapshots retain original issuance boundaries/ledger cutoffs; later arrivals do
not alter a published information set. Evaluation association/basis cursors advance
only after their durable rows. All revisions remain append-only, finalized rows frozen.
Restore creates a new physical generation while retaining the original logical namespace.

Full reference identity ff5fc5d416dd381bb0b79bd3138a6900124ce7e78c17e27fb6de6f1d0103309d;
original identity76eb6bbe53c7fcf1d95e296fb4df5954e2d2538374c8905b067001d6208ed522.
Their compressed payloads are4,891,618 and1,796,794 bytes. Full construction native peak
844,320,768 bytes/minimum available5,940,400,128; original537,202,688/5,966,237,696;
spill0. No fits. January h24 includes7,364 February-maturing rows among195,672 eligible
rows, all outcomes released before February2 05Z activation. Original references have
no January prediction/error/coverage baseline. Run anchors pin reference identities.

Feature bins and four sentinels use the accepted F04 builder; no scientific source edits.
Joint zone/calendar/bin fixed histograms preserve geographical identity under weighting.
Base2 JS distance, explicit missing/zero/clipping/failure support, per-zone/cohort views,
paired ML03/B05 errors, U01 coverage/width/pinball and distinct crossing populations are
implemented. Unknown denominators and inactive/insufficient/warm-up states stay unknown.
Thresholds are frozen and compared to decimal literals without epsilon bands. No tuning.

The new two-origin integration retains7,398 final warm-up rows;10,600 point and267
uncertainty metric rows agree exactly with the existing operational evaluation at the
same cutoff and frozen scales. Native peak531,628,032 bytes,45.6164s, spill0. This was
pre-final implementation: later empty-horizon states and runtime changes are verified
by tests and the subsequent R04 execution, not retroactively attributed to this run.

## Alerts, operational health and application integration

Durable pending/open/acknowledged/resolved episodes, persistence, unknown breaks,
suppression with expiry, recurrence and transition evidence survive restart/restore.
Acknowledgement is independent of resolution. Resource/integrity recovery requires
verified action. Actual-time heartbeat supervision is distinct from simulated statistical
evaluations. Delivery deadlines, receipt diagnostics, job failures, latency, replay speed,
wall backlog, resources, recovery segments and bounded logs are recorded.

Additive loopback/same-origin token-protected operations endpoints use a managed worker,
bounded metadata reads, immutable pagination high-water marks and authenticated expiring
cursors. Commands retain IDs/body hashes/revisions; concurrent runs conflict. No arbitrary
paths, SQL, uploads, external notification or automatic model actions. Run creation is
paused. Status reads do not share the inference admission lock.

The fourth Operations view preserves the accepted three views and visual identity.
It labels simulated historical operation persistently, separates actual/virtual time,
support and provisional/final evidence, and exposes controls, quality, job/resource,
MAE/drift/U01 details, predictions and alert acknowledgements. Polling is bounded and
hidden/stale requests are cancelled. No WebSocket/SSE or automatic experiment start.

## Verification record

Raw logs: data/tmp/phase06c-checks. Scientific standalone327 passed,148.13s,93.00%.
Preliminary combined check492 passed/one shutdown-race failure; corrected via cooperative
worker shutdown and focused native API checks5 passed. Preliminary combined91.68% is
diagnostic, not the final exact-code result. Early sandbox TestClient stalled before app
startup in Windows socketpair setup; native scoped execution succeeded. No dependency
change. Numerical JS equality assertion corrected to a floating tolerance, not a threshold
change. A real-run status metadata overwrite was corrected and added to the API fixture.

Frontend27 unit tests, strict TypeScript and production build passed using retained
Node24. Targeted browser10 passed15.1s, including8 accepted regressions and2 operations
tests. Runtime schema identity, stale responses, command retries/revision conflicts,
acknowledgement, explicit simulation, unavailable support and offline external-request
exclusion are covered. Final gate and actual desktop/narrow screenshots follow below
when executed. Detector fixture success is not a claim of historical effectiveness.

## Exact implementation gate

Final combined498 passed/219.76s, including scientific and operational regressions.
Statements6749/7207=93.65%; branches1892/2214=85.46%; combined8641/9421=91.72%.
The unchanged90% gate applies to the combined statement/branch total. One existing
Starlette/httpx deprecation warning remains TD18; no installation to silence it.
Coverage JSON: data/processed/phase06c-verification-v1/coverage-final.json. Ruff lint
and format265 Python files pass. Actual OpenAPI export matches generated contracts.
Offline root/backend uv lock checks resolve124/51 packages without installation;
frontend installed direct dependencies match its unchanged lock. Initial sandbox uv
cache persistence failed; a workspace-local cache/native check succeeded. Root/backend/
frontend lock identities remain protected.

Final frontend27 tests, TypeScript, Prettier and production build pass with retained
Node24. Existing large bundle warning remains deferred TD21. Final browser regression
9 passed/one transient chart-width overflow failed; scoped Operations canvas containment
fix followed by both affected tests passing5.5s, with earlier8 view regressions unaffected.
A first targeted retry omitted the retained browser environment variable and failed to
launch; corrected invocation used the existing browser, no download. Model-version and
sentinel labels were corrected during actual screenshot inspection. No visual redesign.

Actual screenshots at100% zoom/device scale1: data/processed/phase06c-verification-v1/
operations-1920x1080.png, operations-1440x900.png, operations-1366x768.png and
operations-390x844.png. Desktop and narrow inspected; no page errors, page scroll width
equals viewport width at all four sizes. Tables scroll within bounded containers. They
show the genuine retained two-origin pre-final integration, hence missing runtime fields
remain unavailable instead of fabricated. Local server stopped after capture.

Local implementation commits:31e0f92 TD22;4c9eb56 M06.6;e537e61 M06.7;b07f3a9 M06.8.
Report028 records R04 execution started only after the backend gate and targeted browser
remediation. These implementation checks do not complete the experiment matrix.

## Remaining verification

Final evidence sealing, storage inventory and protected evidence recheck remain, together
with the frozen experiment matrix. No Checkpoint C completion claim yet.

## Resource-remediation final gate

After the guarded first R02 initialization, failure paths retain run/prepared-row identity
and sampled/native resource evidence. New100ms sampled DB/WAL/combined high-water bytes
are reported. An observed R04 live WAL125907232 bytes replaces the initial64MiB allowance
with128MiB before2x; monthly projection6605633868 bytes still fits7GiB/90%. No ceiling,
memory, concurrency, threshold or forecasting-method change. Earlier6.471GB estimates are
historical v1 projections; compact-projections-v2.json records the current estimate.

Latest exact-code combined500 passed226.84s, statements6769/7225=93.69%, branches
1898/2220=85.50%, combined8667/9445=91.76%; unchanged90% gate. Coverage-resource-final.json
and raw combined-resource-final.log retain evidence. One existing TD18 warning. Final
browser all10 passed together13.4s; frontend27/TypeScript/build/format, OpenAPI and
offline lock consistency pass. Ruff269 Python files format-check and lint pass.

All332 protected files reverified, aggregate d145c100aefafded192ca3e1aa475dd8bb92a536966ed775d415d3ac80c9a9e7,
zero mismatches; all71 accepted B evidence members verify, including DB/SHM/WAL. Ledger
remains55/55 with original digest. Scientific source, accepted publications/catalog and
all three dependency locks remain unchanged. No dependency installation or training.
Focused implementation review covered snapshot/cursor durability, restore namespace,
alert persistence, status metadata, worker shutdown, bounded API/cursors and actual
narrow rendering. Corrections and negative outcomes are recorded above; no M06.10 review.

Explicit operational-only final gate113 passed/60 deselected/65.53s. Final protected
logs are protected-scientific-last.log and protected-B-final.log. No orphan assignment
server/browser/experiment was observed before the renewed retry admission.

## Final uniform-WAL/readmission gate and actual UI evidence

Latest combined512 passed238.90s, unchanged90% gate achieved at91.90%: statements
6865/7319=93.80%, branches1927/2248=85.72%, combined8792/9567. Operational-only125
passed60.06s; source includes operator-only fault hooks, explicit insufficient-ceiling
resume rejection, append-only policy history, backup and metadata fallback. The uniform
448MiB bootstrap allowance is tested; v4 estimate identity also has a direct smoke export.
Final frontend27 unit tests, TypeScript, Prettier/build and all10 browsers10.8s pass.
Existing TD18/TD21 warnings remain; no dependency changes. Ruff271 files format-check.

Actual completed R04 and partial paused R02 screenshot sets are operations-R04-* and
operations-R02-paused-* under C verification, with1920x1080/1440x900/1366x768/390x844
at100% zoom. Representative desktop/narrow inspected, no overflow/page errors. Scoped
semantic fixes: scenario-arrival footer, accepted model labels/colors, explicit absent
adjusted-MAE message and sampled-minimum memory label. No broader refinement cycle.

Real R02 readmission11:36:29Z used7.75GiB/20GiB, uniform448MiB WAL before2x, projected
7276722508 bytes. Free68295835648/minimum available3775234048/no breach/spill. All23670
existing prediction payloads,40 job publications/computation records,10 snapshots,
configuration/anchors and original birth policy hash exactly unchanged before/after.
Only a parent-linked storage policy revision was appended. R02-v4-readmission.json
retains all hashes; this is real metadata-only parity, not a repeated forecasting run.
New full48h projections select2.25GiB because the bootstrap is shared and the original
R04 point sample did not prove a smaller peak. Completed R04's historical policy stays.


## Sealed overnight outcome

M06.6–M06.8 implementation and local verification are complete for owner review.
M06.9 and Checkpoint C are incomplete; M06.10 has not begun. R04 completed;
R02 stopped after the repeated real available-memory guard, preserving run
4462215a1cc94d7f810a00546142bb5c paused at February2 01Z/phase0, with20/672
origins,80/2688 jobs and47340 predictions. Its minimum available2971795456 bytes
breached3GiB while native process peak675438592 bytes remained below4GiB; spill0.
No further retry, heavy experiment or unrelated process termination followed.
TD23 records this shared-headroom blocker; report028 distinguishes all experiment states.

All80 publication hashes and the pre-readmission prediction/job/snapshot/config/birth
policy prefix remain exact after later arrivals. Snapshot reconstruction and quick_check
pass (R02-post-resume-integrity.json). Four additional owned synthetic workers actually
exited73 at ingestion/publication boundaries and recovered to526 identical synthetic
records each; these bounded fixtures do not complete the real seven-day F06 scenarios.

Final gates remain512 combined/327 standalone scientific/125 operational tests,
91.90% combined coverage (statement93.80%, branch85.72%),27 frontend units,10 browsers,
TypeScript, build, OpenAPI/runtime contracts, offline locks and formatting/lint.
Ruff now checks272 Python files after the executed process-crash evidence script.
No broad independent review or hosted checks were initiated. Final-source screenshots
operations-final-R04-* and operations-final-R02-paused-* retain all four viewports;
the latter shows the genuine earlier10-origin paused checkpoint, not a fabricated
post-failure UI. Desktop/narrow were inspected at100% zoom.

Final sealed protection:332 files aggregate
`d145c100aefafded192ca3e1aa475dd8bb92a536966ed775d415d3ac80c9a9e7`,
all71 B manifest members unchanged, original Phase05 closure digest unchanged,
training ledger55/55. Root scientific source/catalog/publications/three locks unchanged.
Final raw logs are protected-scientific-sealed.log and protected-B-sealed.log.
Storage inventory and completion-evidence.json under C verification enumerate retained
files and hashes; no cleanup or deletion occurred. No M06.9 completion commit is made.
