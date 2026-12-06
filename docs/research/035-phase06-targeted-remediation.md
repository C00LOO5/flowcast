# Phase 06 targeted remediation of the independent review

**Date:** 2026-12-06. **Gate:** M06.10 mandatory targeted remediation. Phase 06 is
not formally accepted. The original independent verdict remains **C: reject pending
material correction**. This report records the implementation engineer's corrections;
it is not the subsequent focused independent verification or a phase closure.

## Repository, authority and preserved scope

The assignment started clean on `development/phase-06` at
`10a05e4d582167ad4b40ff53f9caea7f1ce164d9`. Main and local origin/main remain
`c308c9ae96b6d624566b572e012d2fb8aaa4bc21`. Descriptive local correction commits and
the final clean source identity are bound by the new remediation evidence manifest.
The material corrections are committed locally as
`50606094a55da04e496af1279824d202866a82be` (backend durability/commands and ADR031) and
`9d00a0c972e7fe15399936e39f2a1b1235aa3d4a` (polling/chart and frontend regressions).
The following documentation commit is bound by the final source/evidence seal.
No push, merge, hosted CI, dependency installation, cleanup or unrelated audit occurred.

The owner authorized H1, M1–M4 and L1 corrections, isolated reproductions, fresh regression
gates and a bounded read-only historical impact assessment. No experiment was resumed,
replaced or rerun. No model, transformation, feature, scientific source, reference,
threshold, protocol, memory/concurrency/storage limit or dependency lock was changed.
The original review is summarized without altering it in [report034](034-phase06-independent-review.md).

## Findings, roots and corrections

| Finding | Root cause | Correction and preserved behavior |
|---|---|---|
| H1, High | `persist` committed a monitoring revision before a separate alert transaction. A crash in that gap left evidence that the checksum guard would subsequently skip, losing its primary alert observation. | Commit evidence and its non-zone alert observation in one run-database transaction. `observe` joins the caller's transaction or owns one when called independently. Existing checksum, finality, identities, primary/revision rules, support, thresholds and lifecycle are unchanged. |
| M1, Medium | Start reserved the host index before validating the run command, so stale A returned409 while retaining ownership. | Validate command/state before admission and repeat validation under the run transaction. Keep index/run changes rollbackable through activation and worker launch; release a gated worker only after both local commits succeed. Preserve command-id/hash precedence, legitimate paused reservations, host exclusion and one worker. |
| M2, Medium | Time-dependent suppression validation ran before resolving a committed command ID. | Resolve the ID and equivalent request hash first. Identical retries return the stored result after expiry, without reapplying suppression. Changed bodies conflict; new expired/out-of-range requests still fail. |
| M3, Medium | The next status timeout was scheduled only after success, while manual reads used a separate path. | One selected-run poller owns the pending request and timer. Retry transient network/5xx failures at the last accepted cadence; manual recovery schedules that same loop. Keep2s running/10s paused/stopped, visibility/cancellation, revision/run isolation, error visibility and no automatic429 retry. |
| M4, Medium | The chart consumed latest-window rows in revision-publication sequence. | Select the highest publication sequence per monitoring identity, then sort a copy by actual window end for each model. Preserve API/cursor ordering, model labels/colors, exact values, nulls, support and finality. `connectNulls:false` remains. |
| L1, Low | Leading summaries still described earlier partial checkpoints. | Correct roadmap and leading simulation/monitoring/application/API/plan/debt summaries. Retain dated historical text and the original review. |

[ADR031](../decisions/031-monitoring-and-command-transaction-boundaries.md) records the
material transaction decision. There is no schema change, outbox, broker or new dependency.
Inference remains outside write transactions. The run database and workspace index are
separate WAL databases: these two local commits are **not globally atomic against power
loss or storage failure**. Run commit precedes index commit; no worker executes before
both succeed. Uncertain cross-commit interruption uses existing exact-ID paused recovery,
not reservation stealing or automatic execution. WAL/FULL requirements remain.

The focused implementation review found the initial admission scope still held the
host-index lock during resource checks. It was narrowed to the ownership commit and
the original creation-ledger lock restored. A concurrent status-read regression verifies
responsiveness during admission. This was corrected before the final source commits.

## Before-and-after reproductions

Original independent mechanisms were copied to new, isolated output roots before
execution; sealed review scripts and fixtures were never overwritten.

| Reproduction | Before | After |
|---|---|---|
| Monitoring interruption | Evidence committed with no alert observation; retry skipped it; second high remained Pending/high1. | The exact pre-observation process-exit boundary rolls back both records. Retry restores the first observation; the second opens severity2. |
| Stale A, valid B | A409 reserved A; valid B then409. | A409 leaves ownership unchanged and starts no worker; B202 starts normally. |
| Suppression beyond expiry | Identical retry raised validation error after expiry. | Identical retry returns the committed result; current suppression stays expired and no transition is added. |
| Browser status503 | Two initial scheduled reads, then no scheduled recovery; manual reads did not restart the loop. | Real retained-R02 harness reached3 reads before manual refresh,5 immediately after existing sequential manual reads,6 after the next normal cadence. |
| Retained R02 chart | Six backward finite segments per model. | Zero per model,14 points each; all plotted timestamps and metric values exactly match the retained latest-window rows. |

Before backend reproductions completed in13.54s/2.76s/2.65s; after checks in3.763s/1.954s/
1.887s. Cold-start differences are not performance claims. Genuine isolated child exits
use `os._exit(73)`, not solely mocked successful recovery. The six crash cases cover
before alert application, after in-transaction application and after the full commit,
for provisional and finalized first publications. Logical recovered outcomes match the
uninterrupted two-high control; repeated recovery produces no duplicate observation or
episode. An ordinary exception after applying the alert also rolls back the full pair.

The first baseline browser attempt lacked the configured existing browser-cache path;
it was corrected without downloading or installing anything. The first new browser-suite
run passed the existing10 tests but failed two new locator assertions. Corrected test
selectors use the actual navigation button and chart container; the next full run passed12.
All failure logs remain. A frontend format invocation from repository root included
generated files normally excluded by the frontend configuration; the final check runs
from the established frontend directory. Only the new unit file needed formatting.

## Regression coverage added

Fifteen backend cases cover genuine crash/rollback/commit boundaries, repeated recovery,
acknowledgement, expiry, healthy resolution and recurrence, changed-payload conflicts,
stale A/valid B, legitimate competing reservations, activation/thread/admission failures,
invalid states and responsive status reads during admission. Six frontend unit tests
cover transient503 recovery, cadence, manual coalescing,429 manual recovery, hidden/late
responses, disposal/terminal states, chronology, latest revisions and missing/support values.
Two browser tests exercise actual component polling and chart series with controlled
responses, including hidden/unmount behavior and maximum one concurrent status request.
Existing run-selection/stale-response/navigation/runtime-contract coverage is retained.

## Read-only historical evidence impact

`historical-monitoring-impact.json` examines R02 and all13 revised cases using immutable
SQLite readers. There are **1,008 positive primary monitoring observations**, all in R02,
and **zero missing positive alert-history links**. Independent final daily-streak arithmetic
matches every retained condition:363 statistical condition keys for R02 and187 in each
short case. No late first publication at an eligible midnight was found. Revision
publications are not counted as new primary breaches. Short cases have no eligible
positive statistical observations; this is warm-up, not evidence of healthy distributions.

R02 resource episodes1,2,147,148 are all retained and resolved. The known resource stops
are cooperative guards outside `Monitor.persist`, not evidence of interruption inside its
old split-commit gap. F06a–d stop at the recorded February10 05Z ingestion/publication
boundaries, outside a daily statistical publication. F08's desktop interruption and
last retained phase0 checkpoint are recorded separately. Prefix and whole-file integrity
checks preserve all original evidence rather than retroactively repairing it.

**No concrete discrepancy affecting retained alert or scientific claims was found.** This
is bounded evidence, not proof of every unrecorded timing event: old neutral observations
without an episode lack complete per-observation audit linkage. The fix prevents future
split commits; no historical database is rewritten and no broader execution is justified
by the observed evidence. No new estimator parity experiment was needed: scientific
sources and all accepted prediction publications remain byte-identical; the original
review's independent7101-row inference/86-metric verification is reused, not relabeled
as a new execution.

## Real-artifact application verification

The GET/HEAD-only local harness serves the new production build and opens accepted run
databases with immutable/query-only readers and an in-memory index. It cannot start a
run or acknowledge an accepted alert. Chromium159 was used from the existing local cache.
No external HTTP request, mutation request or page error was observed. The server exited0
and the owned browser closed. Screenshots were inspected at100% zoom/DPR1:

- `data/processed/phase06-targeted-remediation-v1/R02-monitoring-corrected-1440.png`
- `data/processed/phase06-targeted-remediation-v1/R02-chart-corrected-1440.png`
- `data/processed/phase06-targeted-remediation-v1/R02-monitoring-corrected-390.png`
- `data/processed/phase06-targeted-remediation-v1/R02-chart-corrected-390.png`

Desktop1440×900 and narrow390×844 have no page-level horizontal overflow. The narrow
evidence table retains its existing bounded horizontal scrolling. The chart preserves
the accepted visual identity; no dashboard redesign or visual refinement cycle occurred.
The manual button's existing wrapper performs two sequential explicit status reads;
these do not overlap or create another timer. The correction does not introduce a new
transport, background experiment or automatic monitoring-detail fetch.

## Fresh verification and resources

Final gate results and exact commands are recorded in the evidence directory. The
standalone scientific result is327 passed with93.08189655% combined coverage
(94.90140845% statements,87.15596330% branches). Frontend33 unit tests, strict TypeScript,
isolated production build and the complete12-test browser suite passed. The final combined suite passed562 tests in228.89s (managed driver231.936s), with
92.05398823% combined coverage:7073/7532 statements (93.90600106%) and1998/2322 branches
(86.04651163%). The unchanged90% combined gate passes. Operational regression passed175
with60 deselected in70.62s (managed72.603s). The15-case focused suite passed in12.12s.
The earlier draft also passed561/174 tests before the status-lock regression was added;
its retained logs are not substituted for the final562/175 results.

| Current gate | Result |
|---|---|
| Standalone scientific |327 passed;126.49s pytest,129.091s managed;93.08189655% combined|
| Combined science/backend |562 passed;228.89s pytest;92.05398823% combined|
| Operational |175 passed,60 deselected;70.62s|
| Targeted remediation |15 passed;12.12s, including6 genuine process exits|
| Frontend unit/runtime |33 passed|
| Browser, including applicable existing suite |12 passed;25.7s|
| Strict TypeScript / production build |Passed; build isolated from accepted bundles|
| Ruff / frontend formatting / OpenAPI drift |All passed;293 Python files formatted; generated contracts unchanged|
| Dependency locks / relative links / whitespace |Passed;40 shared versions/12 direct requirements/frontend manifest exact; no missing links|

The known TestClient/httpx deprecation and frontend bundle-size observations remain
nonblocking existing debt. No tests were weakened and no coverage exclusions were added.
The standalone scientific gate is reused from this assignment because the subsequent
focused correction touched only backend admission locking and its regression test.

Preflight available memory minimum was7,569,252,352 bytes over five samples, physical
total16,435,761,152, system commit10,185,912,320, commit limit33,078,759,424 and free disk
60,992,032,768 bytes. System commit and available memory are machine-wide; worker RSS
is not an attribution of unrelated memory pressure. Heavy workloads run sequentially.
One-second native parent/descendant measurements are sampled RSS sums and can double-count
shared pages or miss short peaks; they are not hard process caps. No prolonged memory
profile or experiment was run. The final combined minimum available was7,480,799,232
bytes and maximum sampled parent/descendant RSS sum861,736,960; operational minimum
7,640,973,312 and sampled maximum734,748,672. The browser suite minimum was7,633,268,736
and sampled maximum972,214,272. These are execution-scoped observations, not promises
for future runs or measurements of an operational experiment. Existing3GiB available-memory guard and all original
resource contracts remain unchanged. Actual per-gate runtimes, minimum headroom and
sampled RSS are retained in `*-execution.json` rather than inferred from HTTP benchmarks.

## Protected evidence, retained state and next boundary

The final preservation proof verifies332 protected identities,71 CheckpointB members,
318 CheckpointC members with authorized tracked-document provenance distinguished,133
sealed independent-review members, exact dependency locks and the55/55 training ledger.
The original R02 prefixes at131,308 and332 origins are independently recomputed. The
whole retained database stays byte-identical at355/355 bounded origins,355/672 original,
840285 predictions,1420 hashes and C16/phase3. E9 remains finalized; E10–E15 provisional.
The first final preservation pass verified313 current exact C members and5 original
versioned-document identities; the subsequent retention-document update is also verified
against its original source, yielding312 exact retained members and6 authorized historical
source members in the closing proof. All13 case databases and accepted index remain unchanged. The317 remaining original
origins/full-prefix drain and original seven-day requirements stay deferred by protocol030.

Phase05 closure remains
`b8c8b578ca8bac18f174f200a0bec5e2265811b20a460eb23f25f4416979d2bd`;
ledger digest remains
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
The CheckpointC manifest remains
`4ede19cd777220182026389f163f45be99042671037af4e189791a9946b43a5c`,
and independent review manifest remains
`6a0298e4c71c8dc6804f1bca8025d15d91663f6148705c8d412952fdf0e41fa5`.

The new root `data/processed/phase06-targeted-remediation-v1/` retains reproduction
scripts/results, crash fixtures, historical impact calculation, chart parity, screenshots,
fresh gate logs/coverage/native measurements, preservation proofs, inventory and a new
sealed manifest. New disposable fixtures remain under `data/tmp/phase06-targeted-remediation*`;
no accepted evidence or pre-existing cleanup candidate was removed. The exact snapshot totals10,863,659,308 Phase06 bytes,275,584,388 new assignment bytes,
and60,686,450,688 free disk bytes. The processed root contains8,544,954 bytes/125 files
at that snapshot. Later closing proof/seal bytes are accounted separately in the new
manifest. Zero bytes were deleted or claimed recovered. See the updated
[retention inventory](../plans/phase-06-storage-retention.md).

TD22's accepted lossless refinement/envelope and TD23's residual shared-headroom limitation
are unchanged. Seven-day statistical windows remain correlated; distribution drift does
not establish model failure or causal change. This assignment establishes no new detector
effectiveness, fresh independent forecasting performance, live ingestion or production
readiness. No mandatory finding is intentionally deferred. Closing native evidence confirms no matching assignment worker/server remains, the host
OS lock is available, and the unchanged index pointer refers to completed F09 rather
than an active reservation. Owned browser/server processes closed normally; R02 remains
paused and is not authorized to resume. No process or accepted alert was manually erased.
The tracked tree/index are left clean on development/phase-06, with main/origin unchanged.
The new manifest SHA-256 is returned in the completion message and is not embedded in
this report to avoid a circular report/manifest hash dependency.

Subsequent **focused independent
verification requires owner review** before hosted CI or formal acceptance. Phase06
remains open; no Phase07 work is authorized.
