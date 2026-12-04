# Phase 06 operational foundation verification

**Date:** 2026-12-04. **Scope:** Checkpoint B, M06.2–M06.5. Locally complete for owner acceptance.
Owner accepted M06.1 at77c5cd12818eb2f3a0422c1bf0d98bde6c6235c7 and authorized autonomous
implementation, meaningful tests, exact R01, bounded recovery/causal checks and four
descriptive local commits. No Checkpoint C implementation or external actions.

## Starting state and protected science

development/phase-06 at77c5cd1; main/local origin-main at
c308c9ae96b6d624566b572e012d2fb8aaa4bc21; clean tree/index before changes.
Closure manifest SHA-256 b8c8b578ca8bac18f174f200a0bec5e2265811b20a460eb23f25f4416979d2bd.
All332 protected catalog/closure/lock/ledger files verified against the M06.1 baseline,
aggregate d145c100aefafded192ca3e1aa475dd8bb92a536966ed775d415d3ac80c9a9e7.
The fit ledger remains52 completed entries plus three recorded StageA calls=55/55,
SHA-256 293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d.
No accepted scientific source, feature, model, transform, catalog or dependency changed.

## Implemented architecture and reuse boundary

Backend package flowcast_app.operations supplies versioned events/clock, SQLite state,
original-boundary snapshots, thin forecasting adapters, delayed evaluation, resource
checks and a shared headless runner. Native application Services and headless hosts
hold the same workspace OS lock. SQLite uses actual WAL/FULL/foreign-key transactions,
a bounded64-entry index and one per-run database. Existing shared Resources admission
covers heavy work; status/control state does not require the heavy inference gate.

Sources uses the accepted validated observation repository. Effective Panel values
come only from retained delivered-valid payloads at the sealed sequence/boundary,
with canonical masks retained separately. The complete672-position/all263-zone UTC
grid remains intact. FrozenForecasts routes this Panel into the existing Forecasts,
feature builder, registry, saved B05 summaries and independent U01 triple. No new
forecast math, estimator scope, feature fitting, ML fallback or scientific publication.

Commands record IDs/revisions/results. Snapshot reconstruction rechecks immutable
payload evidence and original digest. Computation occurs outside write transactions;
publication is atomic, unique and retains statuses/attempts. Job-level runtime failure
is explicit, not substitution; a failed batch does not fabricate baseline/model output.
Backup is quiescent sqlite3 backup with hashes/integrity checks; restore retains the
original and creates a paused recovery generation. No WAL deletion or stale-lock stealing.

## Causal, transactional and delayed-evaluation verification

Synthetic tests use real SQLite and real DuckDB source reads. They cover deterministic
schedule/seed/order, approved pacing/restart, UTC/New York calendar/year/month/DST,
source inventory, duplicates/conflicts/invalids and count conservation; transaction
rollback, host contention, commands and backup/restore; original-snapshot reconstruction
after later arrivals, interruption before/inside/after publication and unique results.

Undelivered payload variants must produce identical sealed inputs/results; valid late
observations may change subsequent history/results without changing earlier publication.
Inclusive24h inference and7d outcome boundaries are separate. Pending/unavailable/
rejected/missing/outside-period targets are never zero-filled or scored as errors.
Window revisions are append-only and final at window_end+7d; later evidence cannot
rewrite finalized results. Metrics reuse accepted formulas/scales with pooled/macro/
per-zone and native/final/common/own support. U01 includes separate all-finite and
available-target crossing identities and explicit raw/final pinball fields.

Hand controls check error signs, MAE, zero denominators/scales, coverage/width/pinball,
support differences and exact deadlines. Real R01 batch comparison uses identical
support and the accepted batch metric function; that shared formula is disclosed,
not called an independent scientific audit.

## Exact R01 and execution history

Issuance/scored target period [2026-02-03T05Z,2026-02-05T05Z), origins one hour earlier.
Warm source-hour starts [2026-01-06T05Z,2026-02-03T05Z):672 hours, explicit bootstrap
visibility at first issuance, excluded from scored populations. Outcome drain ends
2026-02-12T05Z. Full-2025 ML03/F04+B05, all263 zones, h1/3/6/24, independent U01 h1,
seed6002, no data fault. Run26fc18cfa8ec4acbbde567736cdb4b76.

Prepared189,360 source rows=176,736 bootstrap+12,624 operational. All48 origins published:
100,992 points+12,624 interval triples=113,616 rows. In-period outcome associations97,836;
outside-period15,780. Horizon target-boundary exclusions are preserved, not filled.

The first execution exposed an unindexed rejected/pending-outcome lookup. EXPLAIN
reported SCAN deliveries over the warm ledger. A durable pause was requested but could
not finish promptly inside that operation; the owned process was interrupted and
resumed from its committed phase. First-origin2367 prediction rows/four completed jobs
were retained. Added deliveries_target(start,zone,arrival); the new plan reports SEARCH
using that index. This is measured query remediation, not a speculative optimization.

The next segment reached a safe instrumentation pause in341.1328491s. Native peak
RSS471,498,752 bytes, sampled peak462,872,576, minimum available6,298,300,416, sampled
spill0, no resource breach. Required cache/accounting/support metadata was then completed
before continuing the same run. Scientific configuration and published values were
unchanged. A distinct off-hour scheduling correction ensures a delayed/duplicate arrival
cannot shift the next forecast boundary off the UTC hour; synthetic regression covers it.

Execution-source byte copies and hashes for each segment, interruption memory/state,
raw logs and final verification JSON are retained at
data/processed/phase06b-verification-v1 and data/tmp/phase06b-checks. The run used an
explicitly dirty implementation checkout, not merely the M06.2 commit. Preserve those
source versions alongside the final milestone commits; no successful uninterrupted
end-to-end timing is inferred from interrupted segments.

## Resources, regressions and retained evidence

Resource limits and experiment methodology remain those in the
[simulation specification](../operational-simulation-specification.md) and
[Phase06 plan](../plans/phase-06.md). Sampling is100ms plus native process peak; memory
limits/pauses are cooperative, not hard cancellation. SQLite DB/WAL, spill, logs,
evidence and additional-phase storage are accounted separately. No cleanup authorized.

Initial milestone evidence: replay25 targeted tests; standalone scientific327/182.20s/
93.08% coverage; combined working-checkout430/205.97s/90.95%, including in-progress
later-milestone tests. The sandboxed combined run stalled in existing application
checkout tests and was interrupted; native scoped rerun passed. Subsequent targeted
foundation52 tests passed in29.33s; operation-only coverage was a non-gating diagnostic,
not a change to the90% combined gate. Initial tuple-return handling in the U01 adapter
and an unordered SQL test selection were corrected before acceptance checks.

Final measured results and gates follow. No hosted Ubuntu execution
or frontend behavior change is claimed. No full monthly/fault experiment, detector,
complete alert lifecycle, dashboard, fitting, installation, push/merge or Phase07 work.


## Completed real-artifact evidence

All189,360 expected/delivered/accepted source events have disposition applied:
176,736 bootstrap plus12,624 operational. There are48 immutable snapshots,192 completed
horizon jobs and192 attempts. Points100,992 plus12,624 U01 triples=113,616 visible rows
and outcome associations. Matched-on-time97,836; outside-period15,780; no pending,
missing-final, overdue or invalid population. Seven append-only revisions represent
three unique windows, all finalized. Every prediction was compared with the accepted
inference path: max absolute difference0, within1e-6; B05 also exact.
Original2367-row first issuance reconstructed after later ledger arrivals, retaining
four original attempts and no republication. Batch own-support metric comparison checked
21,200 numerical values at1e-12; normalized logical scientific keys exclude run IDs and
actual wall times. Synthetic tests separately check late-arrival changes and undelivered
payload noninterference; these controlled scenarios are not observed historical faults.

All-finite and available-target U01 crossing populations each contain12,624 triples and
440 crossings (0.03485424588086185), with distinct support IDs despite equal membership.
Post-review paged-matching/metrics verification on the completed ledger produced identical
42,400 point-summary and267 uncertainty-summary rows, verified four publication hashes,
created zero attempts, and took7.7224373s with native peak526,524,416 bytes. This is a
separate bounded verification measurement, not R01 throughput.

The final R01 segment took1379.4692511s, advancing from1770199200000000 to1770872400000000
UTC microseconds,488.013777 virtual seconds per wall second (requested unpaced). Native
peak704,610,304 bytes, sampled peak702,279,680, terminal RSS660,062,208, minimum available
6,148,235,264;12,015 samples, spill0, no resource breach. Earlier successful segment
341.1328491s; interrupted initial segment has no reliable successful-duration measurement.
Do not sum successful segments into an uninterrupted total. First interrupted worker
native peak354,693,120 bytes is retained separately from its launcher process.

Across192 jobs, compute latency median0.7601416s, nearest-rank p95=1.7113024s,
max2.5652631s, sum192.6564408s. These are job compute times, not end-to-end issuance
latency. Final segment cache7/8 resident (four ML03 horizon bundles, three U01 quantiles),
hits120/misses7. Cache counters are segment-local, not total-run counts.
SQLite terminal DB677,359,616 bytes, WAL0; journal logs14,539 bytes. Intermediate WAL
observations are not a measured peak. Native/RSS sampling is cooperative and cannot
provide hard process-memory/latency guarantees. No exactly-once or production-ready claim.

## Focused review and final gates

One focused B review, followed by targeted corrections/verification, covered causal
boundaries, publication keys/hashes, resource sampler lifecycle, bounded outcome reads,
integer UTC precision, off-hour scheduling, SQLite worker-thread index use and headless
control ownership. A reproduced cross-thread ProgrammingError was corrected with a
serialized shared index; per-run connections remain thread-owned. Read pages are bounded
at2630 predictions with a1s soft elapsed check; this does not forcibly interrupt native
SQLite queries. Original first-attempt publication rows survive interruption. Invalid
result shapes/keys fail explicitly; completed-job retries verify their original hashes.
Status/pause/stop use local clients without acquiring a second host; real SQLite tests
verify commands under existing host ownership. Final CLI status on R01 reports completed,
revision1310, simulated clock2026-02-12T05Z and explicit simulation labels.

Final standalone scientific:327 passed/128.70s,93.08% combined statement/branch coverage.
Final exact-code combined:458 passed/197.13s, one existing Starlette TestClient deprecation
warning (TD18).71 operational tests pass/38.78s. Earlier460-test gates included separate
mock routing cases later consolidated into the stronger real ownership/client test;
no scientific or pre-existing test was removed or weakened. Final combined coverage:
5497/5805 statements=94.69%;1540/1762 branches=87.40%; combined7037/7567=93.00%.
The unchanged90% gate applies to combined statement+branch coverage, not each separately.
Ruff lint passes;242 Python files format-check. Actual backend OpenAPI matches frontend
contracts. No frontend behavior/shared wire change; frontend unit/browser checks were
not rerun. No hosted Ubuntu run is claimed; POSIX ownership code remains locally
unexecuted on Windows. Dependency locks and scientific sources unchanged.

Commands (PowerShell, existing environments; use fresh temp/cache paths when repeating):

```powershell
.venv/Scripts/python.exe -B -m pytest tests --cov=flowcast --cov-branch --basetemp=data/tmp/<unique-scientific> -o cache_dir=data/tmp/<unique-cache>
apps/backend/.venv/Scripts/python.exe -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --basetemp=data/tmp/<unique-combined> -o cache_dir=data/tmp/<unique-cache>
apps/backend/.venv/Scripts/python.exe -B -m pytest apps/backend/tests -k operational --basetemp=data/tmp/<unique-targeted> -o cache_dir=data/tmp/<unique-cache>
.venv/Scripts/ruff.exe check .
.venv/Scripts/ruff.exe format --check .
apps/backend/.venv/Scripts/python.exe -B scripts/export_application_contracts.py --check
git diff --check
```

Full-suite logs/data are at data/tmp/phase06b-checks, including accepted-final-combined.log
and accepted-final-combined.coverage. Final coverage JSON is retained in the evidence
root. CLI coverage JSON export initially used an unsupported --output flag; the installed
coverage API json_report exported the same recorded data successfully, without rerunning
or changing tests. Temporary documentation encoding errors were corrected before checks.
Final evidence manifest hashes member sizes/bytes and final source identities; source
copies for each actual R01 segment remain distinct from later scoped review fixes. R01
was not repeated merely to attach the final commit hash. Final code changes are covered
by exact-code regressions and the small retained-ledger post-review check as applicable.

## Storage projection, debt and owner decision

See [exact retention inventory](../plans/phase-06-storage-retention.md) and
storage-projections.json. Measured source TEXT244,796,076 bytes, forecast138,999,189,
windows92,889,578, fixed9348; numeric/index/header/other residual200,665,425. Installed
sqlite3 lacks dbstat: no physical per-table allocation claim. Seven-day source ratio
1.1667, forecast3.5, window16/7; February ratios1.8667,14,58/7, assuming two no-fault
revisions/window. Workload includes all horizons and independent U01, not an h1-only
extrapolation. Seven-day conservative1,686,749,954 bytes (1.57GiB),2x3,373,499,908;
February5,981,923,122 (5.57GiB),2x11,963,846,245. Monthly logical TEXT alone3,172,607,172
bytes already exceeds2GiB. Additional C monitoring/fault revisions unmeasured/excluded.
These are estimates, not larger-run measurements. Initial2048-byte row admission rejects
February; seven-day initial projection passes but the measured2x gate fails.

TD22 is material before larger experiments. Recommend a separately approved bounded
storage/layout design preserving immutable evidence, scientific scope and recovery,
then remeasure before C experiments; alternatively owner may explicitly revise resource
limits. Current limits are unchanged; no larger run attempted, automatic deletion,
scope reduction, dependency installation or speculative optimization. Earlier monthly
0.6–1.8GiB estimate is superseded by these measurements. Per-row JSON retention and full
metric-window revisions explain substantial growth; no accepted contract is silently
relaxed. Matching revisits existing predictions each boundary; correctness is verified,
but larger-run performance is unmeasured. No monthly wall-time promise is defensible
from interrupted48h segments and growing evaluation/state costs.

Existing TD13–21 remain deferred. B is locally complete for acceptance; C implementation
and larger experiments await owner acceptance/authorization and capacity resolution.
No drift detector, full alert lifecycle, dashboard, full February control/fault matrix,
training, new data, publication regeneration, cleanup, push/merge or Phase07 work occurred.
