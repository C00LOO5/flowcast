# FlowCast development log

Entry ordering: chronological, appended at the end of this file; the newest
entry is the final section below. Early Phase 07 entries near the top are a
historical deviation, preserved unchanged. Current status:
[roadmap](roadmap.md); unresolved issues: [technical debt](technical-debt.md).

## Phase 07 Checkpoint B budget disposition and completion review - 2026-12-07

Started clean development/phase-07 e127673; implementation aa7201c unchanged. Owner accepts
one retrospective LP exception:72 authorized,96 actual,24 recovery repetitions (33.33%),
without redefining the old budget or authorizing another LP. Original189-member seal and
all hashes verified at a19f1ce3b2577ed05786c532eeb526694a443b36f00b052bbbfa2ebae4ef3261;
attachment's62-character transcription is not substituted. Preserve all original evidence.

Fresh17 mocked recovery controls pass7.51s; real LP/MILP entry points forbidden. Restart,
material cache identities, failed/interrupted starts and exhausted admission checked. No
production change or full regression rerun. Read-only reconstruction matches24 LP keys;
LP matrix/solver/forecast projection source ASTs agree across original/resumed runs. Both
passed bound checks, but original detailed bounds were lost before partition publication,
so exact original/repeated bound equality remains unprovable. No new solve fills that gap.

Protected663 snapshot and261 Phase06 members verify under historical Git contracts;
M07.1 evidence unchanged, ledger55/55. Current Phase07 retained30,246,315/temp97,566,835
bytes are point-in-time sizes; no cleanup. Existing643 tests/92.5268187145% gate reused.
Actual178 primary+178 secondary calls leave602 primary/1204 total under original caps.
Fixed remaining620/620 needs a proposed798/1596 cumulative envelope, not yet approved.
Projected future8705.255s; updated wall projection11329.885s including known verification
and25% margin. Carry568.899s known conservative guard charge forward; projected nested
guard accounting with margin13734.664s remains below14400s, without resetting usage. Base retained and
twofold aggregate reserve fit; doubled retained output would exceed separate1GiB cap.
All limits unchanged. [Report040](research/040-phase07-checkpoint-b-completion-review.md)
and isolated supplemental evidence consolidate all M07.2-M07.6 dispositions. B technical
work is complete for owner acceptance; stop without C, final Q1/sensitivity, real solver
calls, training, dependencies, R02 work, cleanup, push/merge or hosted CI.

## Phase 07 Checkpoint B implementation and verification - 2026-12-06

Implemented M07.2-M07.6: causal retained-input adapters, frozen decision contracts,
Hamilton baselines, exact marginal allocation, independent enumeration/MILP/LP,
quantile policies, separate outcomes/hindsight, common-support metrics and immutable
restartable publications. No training, API/dashboard or final Q1 experiment. See
[Checkpoint B report](research/039-phase07-checkpoint-b-verification.md).

Two distinct secondary MILPs timed out at2s. Owner authorized5s exclusively for
secondaries; the two single retries passed in1.922611s and2.999351s. Primary stays2s;
exact objectives/minimum adjustment and independent feasibility checks remain required.
All original attempts remain. Recovery mistakenly repeated24 real LP calls:96 actual
against72 approved. Fixed identity-bound cache/pre-call accounting, retained every call,
and recorded TD24. Checkpoint B remains incomplete pending owner scope disposition.

Fixed48 enumeration cases pass exactly; numerical solver tolerance does not establish
exact equality for the deliberate tiny-positive case. Development168 complete epochs
produce1176 physical decisions/309288 rows. ML03 proportional beats ML03 exact by
10278 served proxies/2014.4 utility; no date, scenario or quantile tuning. DST has25
scheduled/23 complete epochs, preserving ambiguous outcomes. Independent reconstruction
checks7056 exact metric aggregates;29/32 alternative optima change realized utility.

Current scientific406 and backend237 tests pass, combined643 and92.5268187145% against
unchanged90% coverage gate. Sandbox asyncio initialization hangs independently of app
code; native backend verification passes119.21s under unchanged300s/resource controls.
Interrupted attempts and diagnostic evidence retained. No dependency changes, cleanup,
push or merge. Final matrix/resource projection remains a proposal for Checkpoint C.

## 2026-12-06 - Phase07 M07.1 mathematical formulation and architecture

Owner accepts onboarding with explicit refinements and authorizes Checkpoint A only:
development/phase-07, documentation/ADRs and natural local documentation commits.
Started clean main/local origin1fcde7b3f70ad9dff40db1b39d60e884efcc00e8. Single live
git ls-remote origin refs/heads/main retry failed DNS; owner permits local-only work.
Initial sandbox branch creation could not write Git metadata; explicitly authorized
git switch -c development/phase-07 then succeeded through the permission-controlled path.
No branch overwritten or existing changes discarded. No push/merge authorized or attempted.

Closure SHA452b1a80558bed6150fadad44acbed208274da2dd0f7049b8dbeee09eb860a56 and261 members
verify. Ledger has3 pilots+52 completed charged entries=55/55 at accepted293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d.
Pre-edit integrity snapshot covers651 identities/9,978,415,366 bytes, including protected332,
closure members, all regular Phase06 operation files and accepted geography;26.674s hash
pass. This is read-only integrity verification, not a solver/resource experiment.

The [optimization specification](decision-optimization-specification.md) gives a rigorous
upper-bound/attainment proof: independently ordered recipient gains/donor losses have
non-increasing net marginals; their strictly positive prefix cannot contain a zone on
both sides. It attains the global bound, minimizes actual adjustment and yields fixed
zone-ID canonical allocation. No generic greedy exactness assumption, reversal loophole
or epsilon objective perturbation. Exact binary-rational forecast/decimal scenario
arithmetic is specified; reference MILP uses separate stated numerical tolerances and
cannot declare a worse exact primary objective to be an alternative optimum.

P04/P06 become logical aliases; the prospective revised research matrix has18,340 exact
specialized calls and9,304,940 physical allocation rows. Reference verification proposes
732 real+at most48 synthetic primary MILPs, at most1,560 including secondary checks,
plus at most72 LPs. These are counts/specifications, not executed results. Alias/reduced
matrix and final experiment freeze require owner approval. Existing SciPy1.18.1 is explicitly
provided/preflighted through the supported exact locked environment without lock edits.

Created plan, optimization/evaluation specifications, retention plan, research038 and
ADRs032-034; added planned API/fifth-view contracts and current roadmap/debt status.
Primary/sensitivity dates, exact scenario arithmetic, complete-epoch support, outcome
separation, metrics/nulls, immutable publications, milestones/pilots/resource guards and
scope exclusions are specified. Application interfaces remain planned, not implemented.

Documentation verification passed102 Markdown files/547 relative file links, no broken
targets; schedule/workload/dimensions and three direct objective substitutions match.
The checks are prose/arithmetic verification, not an optimizer, enumeration pilot or solver
experiment. Whitespace includes staged/unstaged diffs and all13 changed Markdown files.
Actual commands used existing .venv/Scripts/python.exe -B with the ignored
data/processed/phase07a-specification-v1/check-documentation.py, inventory.py and
verify-protected.py, each with a fresh --output JSON path. git diff --check and final
staged diff inspection supplement them. No expensive regression suite is warranted for
prose-only changes; no new runtime tests were invented.

Metadata inventory20.918s:19,138,129,630 logical workspace bytes/109,950 regular files,
7,443 links excluded,0 errors; free60,595,281,920 bytes. Exact root totals are retained
in storage-inventory-01.json and the retention plan; subsequent evidence/Git bytes are
additions, not a physical-reclamation claim. Deletion list empty, removed/savings0 bytes.

Final protected pass27.197s:646 current exact files plus5 authorized documentation versions.
Closure members256 current exact+5 original main Git checkout representations verified.
The first source-proof helper rejected those five because Git blobs are LF while original
sealed checkout bytes are CRLF; explicit core.autocrlf/attribute checks reconstruct the
exact sealed original bytes. Failed JSON and corrected proof are retained. No scientific,
lock, DB or manifest mismatch, blanket normalization or rewritten evidence. Ledger55/55
and closure digest unchanged. Natural local commit identity/final clean status belong to
the ignored completion-manifest.json after commit, avoiding a circular self-hash.

No runtime module, solver/pilot, training/recalibration, R02 resume, new package/lock,
accepted artifact/DB change, cleanup or external write occurred. Stop at M07.1 and await
owner acceptance/Checkpoint B authorization. Historical log follows.

## 2026-12-06 — Phase06 product integration and controlled retention verified

Owner accepts independent A, all findings resolved and technical M06.1–M06.10 evidence.
Preparation ab9b6d9 normally pushed; PR7 exact-head run47645254213 passed both platforms,
327 science/562 combined/33 frontend each,12 Linux browser,92.05% Windows/91.65% Ubuntu.
Regular merge b2ba1c4 has parents c308c9a/ab9b6d9; preserved development refs, clean main
synchronized. Main run47645934624 passed the same populations at92.05%/91.68%. Ruff,
format/types/build/OpenAPI/locked sync passed. No CI correction, experiment or new fit.

After integration, exact inventory193.734s and221 manifest-reference checks classified189
candidate roots. Durable pre-deletion inventory39df9c1 listed83 disposable cache/empty
roots,1,171,132 bytes;106 Git/link/sealed/uncertain roots stayed. Fresh owner-continuation
memory minimum4347453440 bytes and host-lock/process checks passed; no guard/settings
change. Protected332 and38 accepted operational members rehashed immediately before
cleanup. Held-lock per-file validation and non-recursive deletion removed all83 /326files.
All106 retained roots and7443 links unchanged; post-cleanup full protected/manifest and
131/308/332 prefix checks pass, ledger55/55. No accepted DB/evidence, Git internal,
environment, asset or link target was deleted. New closure evidence remains ignored.

Cleanup-window net decrease661802 bytes versus gross1171132 reflects509330 bytes of
new retained verification. Snapshot figures and residual debt are in report037/retention.
An uncommitted-source proof guard and initial PowerShell empty-key JSON parse each
stopped before deletion; durable source commit/hashtable parsing corrected those helper
issues, failed evidence retained. Normal Windows source checkout forms were matched
against original Git bytes, with no scientific/lock identity normalization.

This small documentation branch/PR must pass its own unchanged hosted gates and regular
merge/main CI before the write-once completion manifest attests administrative closure.
All final identities/results belong to that seal. No Phase07 work or further model action.


## Current status — owner technical acceptance, integration pending

The owner accepts independent verdict **A — Accept**, all six resolved findings and
M06.1–M06.10 technical evidence. Hosted Windows/Ubuntu/frontend/browser/OpenAPI gates,
regular-merge integration, post-merge checks and retention verification remain mandatory
before administrative closure. Original R02 stays parked355/355 bounded,355/672 original,
840285 predictions/1420 hashes at C16 phase3; E9 final, E10–E15 provisional. All13 revised
cases passed engineering criteria. Original317 origins/full-prefix drain and original
seven-day requirements remain deferred under protocol030. No experiment resumes here.
TD22 is mitigated within this workload; TD23 underlying environmental memory pressure
remains unresolved. Separate-WAL power-loss and historical neutral-audit limitations stay.
Ledger55/55; scientific identities, thresholds/references and resource guards unchanged.
The original rejection and remediation history remain. No Phase07 work is authorized.

[Focused independent acceptance036](research/036-phase06-independent-remediation-verification.md); [formal acceptance037](research/037-phase06-formal-acceptance.md).

2026-12-06 preparation: clean97ad28e and remote mainc308c9a verified; remote phase06
branch absent. New closure evidence root is exclusive. GitHub REST uses Git's existing
credential broker in memory, without exposing/storing credentials or adding dependencies;
the GitHub CLI is not installed. No local heavy verification is admitted with current
available2733867008 bytes below3GiB. Hosted CI will cover the applicable withheld gates.
Pre-integration protected332/B71/C318/review133/remediation154/focused44 and prefixes
131/308/332 verify. Complete101-file integration inventory has no scientific-source/lock,
large local evidence or credential-pattern inclusion. No experiment or cleanup is run.

Earlier dated checkpoints below retain their historical scope.

## 2026-12-06 — Mandatory targeted remediation after independent verdict C

Started clean at10a05e4 on development/phase-06, with main/origin c308c9a unchanged.
The owner authorizes H1/M1–M4 and L1 correction, not a new experiment or broad review.
Monitoring evidence and alert observation now share one transaction; command validation
precedes ownership, ordinary launch failures roll back, and a gated worker waits for both
local commits. ADR031 explicitly limits cross-database power-loss guarantees. Suppression
retries resolve the committed identity before clock-dependent validation. One bounded
frontend poller recovers503/manual reads; chart latest revisions are sorted by window end.

Original backend reproductions show the faults before and corrected outcomes after.
Genuine child exits cover pre-observation, post-application and post-commit boundaries.
The focused source review caught an overly broad admission index lock and restored the
creation lock; a new concurrent status-read regression passes. No scientific source,
model, threshold, reference, protocol, schema, lock or resource envelope changed.

Read-only historical assessment covers14 runs:1008 positive primary observations all
have alert-history links, and independently calculated final streaks match. Known R02
cooperative guards, F06 ingestion/publication boundaries and F08 desktop interruption
are separately inspected. No concrete effect on retained claims was found; old neutral
observations without episodes have incomplete per-observation audit linkage, disclosed.

Real R02 browser verification finds zero backward segments/model,14 exact retained-value
points/model, recovery after503, no external HTTP/mutation/page errors. Desktop1440×900
and narrow390×844 screenshots were inspected at100% zoom. Initial missing browser-cache
configuration and two test-locator failures were corrected without installing anything;
failed logs remain. No experiment was resumed and no accepted database was changed.
Final327 scientific/562 combined/175 operational tests and33 frontend/12 browser tests
pass. Combined coverage92.05398823%, statements93.90600106%, branches86.04651163%;90%
gate unchanged. Ruff/format/strictTS/build/OpenAPI/locks/links/whitespace pass. Protected332,
B71, C318 role-aware and review133 identities verify; original131/308/332 prefixes exact;
ledger55/55. Inventory10,863,659,308 Phase06 bytes/new275,584,388/free60,686,450,688 at
snapshot; closing additions accounted separately. No deleted bytes. Report035/new seal
bind final commit, closing native state and evidence.
The final gate remains subsequent focused independent verification with owner approval;
Phase06 is not formally accepted. No push, merge, hosted CI or cleanup.

[Original review034](research/034-phase06-independent-review.md),
[remediation035](research/035-phase06-targeted-remediation.md),
[ADR031](decisions/031-monitoring-and-command-transaction-boundaries.md).

### R02 sustained continuation and guarded stop — 2026-12-04 evening

Same run advanced20→131 origins; then available minimum2767056896 caused safe pause
February6 16Z/phase0. Native1417560064/spill0. No experiment retry. Original prefix,
524 publications/snapshot, and R01 overlap113616 scientific rows all verify; max difference0.
Read-only page allocation exposes missing outcomes_status cost in old projection sample.
Bounded v5 estimate correction retains approved caps and2x margin, rejecting R02 rather
than raising7.75GiB. No schema/index/scientific/threshold change. Targeted12 pass13.12s;
first new test fixture lacked its predictions table, corrected by realistic initialization,
with failed log retained. Standalone/combined full regression underway. TD22/TD23 remain
blocking; no M06.9 completion or M06.10. See report028 and phase06c-continuation-v2 evidence.

## 2026-12-04 — Operational checkpoint retained after repeated memory guard

R02's same-run continuation reached20/672 origins/80 jobs/47340 predictions and one
provisional daily window. Available memory fell to2971795456 bytes while native process
peak remained675438592/spill0. Guard paused safely at next February2 01Z/phase0; first
resource episode open/severity2. No third retry, per owner rule. R03 and real faults
are blocked/unstarted; M06.9/Checkpoint C incomplete, no M06.10 review. TD23 records the
resource blocker without changing limits or attributing it to unrelated processes.

All80 publication hashes verify; original23670 predictions/40 jobs/10 snapshots/config/
birth policy exact after continuation; an original snapshot reconstructs after later
arrivals. Read-only helper lookup-path error corrected from catalog, both logs retained.
Four bounded synthetic owned-process exits73/recoveries reproduce526 records exactly
against control with no resource breach; these supplement contracts, not real F06 runs.
Reports027–029 preserve exact statuses, partial19h metrics and monitoring limitations.
No further heavy real experiments; finish protected evidence/inventory/sealing and owner
report. No training, cleanup, external action or accepted-publication regeneration.

## 2026-12-04 — R02 durable checkpoint and measured WAL policy revision

Focused retry passed source initialization,353472 prepared rows,10 completed origins,
40 jobs/23670 prediction rows. Native peak667672576/min available3659194368/spill0;
no repeated guard breach. Sampled WAL403121432 bytes exceeded the128MiB estimate, so
paused safely at February1 14Z, retained all rows, and checkpointed DB510894080/WAL0.
Projection v3 uses448MiB WAL before2x. Monthly7276722508 bytes needs7.75GiB;7.5 fails
90% headroom. Quarter-GiB selection chooses the smallest fit within owner8GiB ceiling;
R03=3.25GiB/R04=2GiB and aggregate20GiB. No RAM/concurrency increase. Explicit policy
readmission appends parent-linked history, preserves birth records, and guards API/
headless resume/backup consistently. Expanded512 tests passed before the final old-
ceiling resume guard; exact-code follow-up gate underway. All10 browser tests12.9s and
27 frontend units pass. Fixed Operations-only footer semantics and reused accepted model
labels/colors; existing three views unchanged. Actual R04 and paused R02 screenshots
captured/inspected with no page overflow/errors. Operator-only frozen F06/F08/F09c hooks
have10 synthetic contract tests; real fault experiments remain unstarted. No C completion.

## 2026-12-04 — DST compatibility completed; monthly initialization guarded

R04 all48 origins/192 jobs/113616 rows completed, DB544043008 bytes, native peak888295424,
minimum available5319663616, spill0. Seven selected DST-adjacent origins/16569 rows agree
exactly with accepted frozen inference; B05 exact, original snapshots reconstruct after
later arrivals. Warm-up/reference-unavailable monitoring and zero episodes do not establish
detector effectiveness. F07 and F09a/b synthetic controls sealed. Report028 records exact
resource/time admission for a bounded full-scope monthly segment.

First R02 preparation stopped80.7469s in at49970 source rows with the unchanged memory/
spill guard, before forecasting. Failed evidence retained; original sampler summary was
discarded by the initialization exception path and cannot be claimed. Corrected failure
identity/resource retention and verified with7 runner tests; final full gate in progress.
Only one focused retry is allowed after renewed admission. No memory/concurrency increase,
accepted evidence mutation, cleanup, source change, fit or independent review.

## 2026-12-04 — Authorized overnight TD22 and Checkpoint C progress

Owner accepted B at72423163e0f2ee16cdff73add9cfb79b22030c26 and authorized bounded
storage refinement, M06.6–M06.8, conditional M06.9 and local commits. Starting332
protected files/all71 B manifest members verify; ledger55/55. No dependencies installed.
Read-only R01 page accounting disproves snapshot-duplication speculation: snapshots
102,400 bytes versus677,359,616 total; predictions/deliveries/schedule/window revisions
dominate. Lossless schema2 and incremental affected-window evaluation preserve identities,
precision and append-only history; legacy schema1 read-only. Report029/ADR029 contain
measured samples and conditional2/7GiB DB,20GiB aggregate policy with unchanged2x margin.
Small real replay4734 predictions/triples exactly matches R01 subset; monitoring integration
10600 point/267 uncertainty metric rows exact, warm-up only. References built without fit.
Monitoring, durable alerts/health, loopback API and additive Operations view implemented.
Full gate underway; report027 records genuine corrections and preliminary tests. Report028
lists all experiment statuses; no Checkpoint C/M06.9 completion or M06.10 claim.

## 2026-12-04 — M06.5 delayed outcomes and Checkpoint B verification

Completed exact eligible prediction/outcome association, append-only provisional/final
windows, accepted MAE/RMSE/WAPE/MASE/signed-error support, pooled/macro/native/final/
common/own reporting and independent U01 metrics/crossing populations. Shared headless
runner supports replay, step, restart, pause/stop, backup/restore and bounded resource
checks. Metadata/control clients operate without creating a competing inference host.
Operations HTTP/dashboard/drift/alert features are excluded; accepted frontend unchanged.

Exact R01 [2026-02-03T05Z,2026-02-05T05Z), full-2025 ML03/F04+B05,263zones,h1/3/6/24,
independent U01h1,672h bootstrap, seed6002/no fault, drain throughFeb12 05Z completed.
189,360 deliveries accepted;48 snapshots/192 completed jobs/113,616 prediction rows.
All100,992 points and12,624 triples agree with accepted inference (max difference0;
B05 exact).97,836 matched-on-time plus15,780 outside-period; no missing/pending errors.
Seven revisions/three final windows.21,200 batch metric values agree at1e-12; first
2367-row snapshot reconstruction uses original cutoff despite later ledger arrivals.
No republication/new attempt. U01440/12,624 crossings, separate all-finite/available IDs.

First smoke segment exposed full-scan outcome lookups; interrupted owned process after
requesting durable pause, added measured target index and resumed committed state.
Later successful segments341.1328491s and1379.4692511s; no uninterrupted total invented.
Final native peak704,610,304 bytes/min available6,148,235,264/spill0/cache7of8/no breach.
Per-job p95=1.7113024s; not end-to-end issuance latency. DB677,359,616 bytes/WAL0 terminal;
logs14,539 bytes. Source copies/hash identities preserve each dirty-checkout execution.
Post-review bounded paged match/metrics7.7224373s verifies identical42,400 point/267
uncertainty summaries and four original publication hashes without new attempts.

One focused review corrected integer time, off-hour scheduling, SQLite thread-index use,
result-key/hash validation, bounded reads, sampler lifecycle and headless control
ownership; targeted real-SQLite regressions pass. Final327 scientific/128.70s/93.08%;
458 combined/197.13s,94.69% statements/87.40% branches/93.00% combined, unchanged90% gate.
71 operational tests/38.78s; Ruff lint/242-file format, actual OpenAPI contract and Git
whitespace checks pass. Existing TD18 warning retained; no frontend behavior change or
hosted Ubuntu execution claimed. Initial unsupported coverage JSON CLI flag corrected
using installed coverage API; tests/data unchanged. Protected332 aggregate and55/55
ledger reverified unchanged. No lock/dependency/scientific source/publication changes.

Measured workload-aware seven-day2x projection3,373,499,908 bytes exceeds2GiB; February
conservative5,981,923,122 and2x11,963,846,245 exceed per-run/aggregate gates before C costs.
TD22 records material capacity decision before larger experiments. Limits unchanged;
no monthly/fault matrix attempted. Existing debt remains deferred. Logical inventory
9,412,311,676 bytes workspace,82,835,742,720 free,1,382,603,337 Phase06 generated before
final evidence additions; candidates702,614,922 retained, nothing deleted. These are
scoped logical observations, not allocated-space recovery or an exact B growth delta.
See [verification026](research/026-phase06-operational-foundation-verification.md) and
[retention inventory](plans/phase-06-storage-retention.md). M06.2–M06.5 have local milestone
commits. Stop for owner acceptance before C; no push/merge, installation, fitting,
publication regeneration, cleanup, new data, external deployment or Phase07 work.

## 2026-12-04 — M06.4 scheduled frozen forecasting and immutable predictions

Implemented complete-grid effective Panels, immutable issuance/cutoff snapshots,
payload/digest reconstruction, durable horizon jobs/attempts and atomic unique publication.
Thin adapters reuse existing Forecasts/features/Registry/B05/U01 unchanged. Computation
is outside write transactions; retry verifies completed population hashes and never
overwrites them. Exact expected zone/model/output keys are checked. Operational exceptions
publish typed failed rows without ML substitution; U01 remains independent/uncalibrated.

R01 published48 origins/192 jobs:100,992 points and12,624 U01 triples. All113,616 rows
match retained B evidence with maximum difference0; B05 also checked exactly. Original
first-issuance reconstruction after later observations reproduces2367 rows; four original
attempts remain, no republishing. Synthetic payload perturbation, late-arrival, crash/
rollback/uniqueness and corruption controls pass, comparing normalized scientific keys
across separate run identities. Per-job latency192 samples: median0.7601416s,
p95 nearest-rank1.7113024s, max2.5652631s; these are job computations, not whole-origin or
end-to-end production latency guarantees. Raw source/execution/parity evidence retained
under data/processed/phase06b-verification-v1. No fits/publication regeneration or C work.

Uses the full460-test/93.03% combined gate and327-test standalone gate recorded above,
plus targeted post-review checks verifying original publication hashes and identical
42,400 point/267 uncertainty summary rows. Native post-review peak526,524,416 bytes is
separate from R01 runtime measurement. Deferred debt and55/55 ledger remain unchanged.

## 2026-12-04 — M06.3 durable ingestion and recovery

Added real SQLite WAL/FULL/foreign-key operational ledgers, bounded index, held Windows/
POSIX workspace ownership, deterministic receipt decisions, inclusive deadlines, commands,
checkpoints and integrity-checked backup/restore. Effective-history payload evidence is
retained for later original-boundary reconstruction. Added ignored data/operations root;
existing application hosts and headless hosts share ownership. No source/artifact changes.

Focused review reproduced cross-thread index use failing with sqlite3.ProgrammingError.
Serialized shared-index connection access fixes application worker-thread ownership;
per-run connections remain worker-owned. A real SQLite two-thread competing-start test
now passes. Index/source/backup/control tests and existing application lifecycle tests
pass. UTC parsing now uses exact integer timedelta arithmetic for microsecond boundaries.
No new dependency, scientific source or frozen methodology change.

Full standalone327 passed128.70s/93.08%; combined working checkout460 passed189.54s/
93.03% combined statement+branch coverage, unchanged90% gate. These full-checkout gates
also cover M06.4/5 work being verified; later milestone acceptance is not implied by
this commit. Ruff and unchanged actual OpenAPI contract export pass. Bounded R01 finished
without source/model changes; parity/recovery/evaluation results belong to the subsequent
verification milestone. Earlier failed thread test and interrupted smoke evidence retained.

## 2026-12-04 — M06.2 deterministic replay foundation

Owner accepted M06.1 at77c5cd1 and authorized autonomous B through M06.5, exact R01 smoke
and local milestone commits. Starting development/phase-06/main/origin-main and clean
tree matched the request. Protected332-file aggregate d145c100aefafded192ca3e1aa475dd8bb92a536966ed775d415d3ac80c9a9e7
and closure/55-of-55 ledger match. Added backend-only versioned identities/envelopes,
seed-v1 scenario primitives, bounded verified source reads, UTC/New York calendar and
monotonic paced/accelerated clock. No accepted scientific source or dependency changed.

Targeted replay25 tests pass. Standalone scientific327 passed in182.20s,93.08% combined
statement/branch coverage. Full combined working-checkout suite430 passed in205.97s,
90.95% coverage (includes in-progress M06.3/4 tests, not a claim those milestones are
complete);90% gate unchanged. Ruff lint/format pass. Evidence under ignored
data/tmp/phase06b-checks/m062-*. The initial sandboxed combined run stalled after existing
application CLI tests and was interrupted; native scoped-escalation rerun completed.
Targeted snapshot test initially compared unordered SQL rows; explicit logical key
selection corrected that fixture. No scientific failure or changed forecasting formula.
Runtime state/prediction/evaluation work continues under B; no C implementation.

## 2026-12-03–04 — Phase06 M06.1 architecture and methodology

Owner authorized Checkpoint A documentation, development/phase-06 from accepted main
c308c9ae96b6d624566b572e012d2fb8aaa4bc21 and a local descriptive commit. Starting main
and local origin/main matched exactly; index/tree clean. Read AGENTS.md and the accepted
onboarding proposal/refinements. Closure SHA-256 matched
b8c8b578ca8bac18f174f200a0bec5e2265811b20a460eb23f25f4416979d2bd.
Before edits, 332 protected catalog/closure/lock/ledger files verified with no mismatch;
aggregate SHA-256 d145c100aefafded192ca3e1aa475dd8bb92a536966ed775d415d3ac80c9a9e7.
Branch creation first encountered sandbox .git/index.lock permission denial; the same
owner-authorized branch creation then succeeded with scoped escalation. No lock deletion
or Git maintenance. No failed scientific experiment or runtime bug is inferred.

Created ADR024–028, operational simulation/monitoring specifications and Phase06 plan;
extended application/API specs and roadmap without changing accepted historical ADRs.
Defined native SQLite WAL/FULL/foreign-key architecture, shared host ownership and heavy
admission, effective Panel masks, immutable ledger-based snapshot reconstruction, fixed
issuance and transactional predictions. Separated 24h inference correction from seven-day
outcome eligibility and append-only provisional/final windows. January-origin reference
includes February-maturing longer horizons and activates only February2T05Z.

Frozen engineering JS/MAE/coverage/delivery thresholds, calendar/support weighting,
unknown/persistence/resolution and alert lifecycle; exact 48h smoke, February control,
seven-day faults, synthetic monitor fixtures and November DST case. Seven-day real
faults cannot generally supply two full seven-day daily windows; this sensitivity limit
is explicit, not disguised as detector success. The 31-day extension needs separate
owner approval. Resource caps and smoke-based feasibility gate remain unmeasured design.

Documentation verification on 2026-12-04: existing .venv/Scripts/python.exe -B in-memory
checks covered all12 changed/new Markdown files,92 local links/anchors, final newlines,
trailing whitespace, docs-only scope and unique ADR024–028 identities; zero errors.
Parsed real experiment bounds measured R01=48h,R02=672h,R03=168h,R04=48h. Calendar
arithmetic confirmed the last January-origin h24 outcome ends February2T04Z before
reference activation February2T05Z. Checked all10 milestone/F01–F09 identities and
263-zone delivery threshold counts (three warning,14 immediate alert). git diff --check
passed. Protected332-file aggregate matches the pre-edit digest above, with zero
mismatches; ledger52 completed entries plus three recorded StageA calls remains55/55.
Final verification repeats these scoped checks after documentation edits and stages
only the12 named documentation files before the authorized local commit. No full
Python/frontend suite or benchmark was run for this documentation-only milestone.
No runtime, dependencies, datasets, fits/calibration, accepted publication regeneration,
cleanup, push/merge or Phase07 work. Deferred debt unchanged; 55/55 ledger protected.
Stop at A completion and await owner acceptance before M06.2.

## 2026-12-03 - M05.9 native deployment and local Checkpoint C completion

After M05.8 f883b69, integrated compiled frontend with one loopback Uvicorn worker;
controlled index/view/asset routes preserve API404s and reject links/traversal/data roots.
Normal navigation/reload/back works; Node/Vite is unnecessary after build. Missing build
503 remains separate from backend readiness. Concrete framework404/405 envelope mismatch
corrected; no product/scientific semantic changes. Integration inspection found temporary
loads remounted Explore widgets; persistent instances, stale original-hour labels and
hidden/cleared chart states now verified by actual browser element identity checks.

Final scientific327 tests215.95s/93.00%; combined380 tests212.37s/93.05%, application
subset92.95%, unchanged90% gate. Five new deployment tests; initial fixture-scope failure
corrected after25 passes/three setup errors. Final npm ci77 packages, strict TS/build,
Prettier,17 Vitest/five synthetic browser tests, Ruff211 files, schema/lock checks pass.
Windows/Ubuntu CI design extended without triggering hosted execution. Native Chromium159
full workflow passes, ten final screenshots visually inspected across desktop/narrow;
targeted narrow replay and real map hover/click also verified without extra inference.
No external HTTP/WebSockets, page/console errors. Exactly one all-zone ML03/B05×four
horizon+U01 inference in the final comprehensive flow, actuals separately queried.
Final worker native peak357687296 bytes; seven bundles, zero sampled spill. Ten JS heap
snapshots max40846448 bytes excludes browser worker/native/GPU memory. Map/chart-ready
single sample1.478s; cold multi-horizon/U01 submit-to-result7.605s, not a warm-h1 p95.

Protected182 files/300 catalog identities/43 capabilities/all30 bundles and three Python
locks unchanged. Ledger55 completed calls; scientific src/tests/pyproject/root-lock diff
empty against accepted main. TD13/15 preserved, TD14/16 deferred, TD17 local Windows
preserved/hosted pending; TD20 not reopened, TD21 records large-library chunk warning.
[Report022](research/022-phase05-frontend-integration-verification.md) and updated retention
inventory preserve actual measurements/failures/screenshots. No retained artifact cleanup,
scientific fits, external artifact distribution, independent review, hosted run, push/merge
or M05.10. Stop at C for owner review/authorization.

## 2026-12-03 - M05.8 forecast, uncertainty and accepted evidence

After M05.7 e687016, implemented explicit retained/computed modes around actual schemas,
eligible model versions, advanced point/horizon/scope controls, shared selection,
target-aligned maps/charts and separate actual queries. Raw/native/final diagnostics,
no ML fallback and independent U01 median/interval are preserved. Rolling retained and
sparse direct forecasts remain distinct; nulls break missing/unqueried time-grid gaps.
Client requests are bounded/sequenced; no automatic retry/inference on control movement.
Evidence reads accepted support/counts/MASE scales and TD16 supplement; native dialog
exposes curated identities. Seventeen Vitest/five browser tests pass, strict build passes.
An initial JSX nesting error was corrected. Actual Chromium159 workflow generated ten
local screenshots, visually inspected; exactly one ML03/B05×four-horizon all-zone request
plus h1 U01, separate actual queries, validation supplement and provenance verified.
No external requests or console/page errors. Peak backend RSS352514048 bytes, seven
cached bundles, zero sampled spill for this bounded flow. Screenshot scroll positioning,
skip-link clipping and legend colors refined for final integrated captures. Full375-test
regression178.21s/92.95%; no scientific code/lock/artifact edits or added experimental fits.

## 2026-12-03 - M05.7 historical geographical exploration

Following M05.6 commit2a6d60b, implemented official offline map, zone/borough/search
interactions, UTC controls, selected-zone ECharts history and accessible tables. Bounded
48-hour/28-day/12-month single-zone history preserves partial/missing totals and local
calendar/DST boundaries. Fixed hourly bins remain comparable across subsequent maps.
Real Chromium inspection caught a MapLibre worker URL served as HTML; named exports and
explicit worker asset fixed package integration. Successful desktop/narrow screenshots
visually inspected, including263 zones/Newark and missing autumn hour. Responsive refit
corrected clipped map bounds; no fabricated geometry, external requests or console errors.
Synthetic select-label timeout corrected with accessible-role selector. Eleven Vitest,
three browser tests, strict build/typecheck and full375-test regression pass (178.34s,
92.95% combined coverage); Ruff208-file checks pass. Large map/chart chunk warning is
retained; no speculative optimization or warning suppression. Added pinned development
formatter for readable source. Actual screenshots and logs remain ignored/local.

## 2026-12-03 - M05.6 frontend foundation

Owner accepted Checkpoint B locally and authorized M05.6–M05.9. Verified clean expected
e9f13aa/development/phase-05. Node24.23.0 installed in ignored workspace tooling; host
Node26 unchanged. Separate exact frontend package-lock; no Python lock/source changes.
Actual OpenAPI inspected/captured and used for lightweight generated TypeScript/schema
contracts with runtime validation. React shell/navigation/tokens, error/loading states,
focus, UTC labels, typed fetch and stale/cancel guards established. Approved packages
and pinned Chromium159 installed; npm sandbox DNS failure retried through permissioned
network. First strict build exposed schema weak-type and CSS declaration errors, fixed
with schema title support and Vite ambient types. Six Vitest and two mocked Chromium
tests pass; real scientific/map verification follows later milestones. No fabricated data
is shown by the application; CI fixtures are explicit synthetic responses. Full regression
results follow in the milestone record. No frontend/cloud release, scientific fits or deletion.

M05.6 full scientific+backend regression375 passed/164.65s/92.95% combined coverage.
Unchanged90% gate, Ruff lint/207-file formatting and schema drift check pass. Foundation
build239.45kB JS/76.24kB CSS before later map/chart code; gzip73.43/11.80kB. No claim
of completed geographical/forecast interactions at this foundation milestone.

## 2026-12-03 - M05.5 and local Checkpoint B completion

Owner-authorized M05.2–M05.5 completed sequentially on development/phase-05. Previous
local milestone commits bb30093/b5ffab6/7d4a4c2 establish isolated dependencies and
verified artifacts, historical/geographical access, then causal forecast/evidence HTTP.
M05.5 adds bounded parity/performance harnesses, CLI JSON configuration and verify exit
status, soft operation-budget reporting, meaningful tests, CI design and operator guide.
The [verification report021](research/021-phase05-backend-verification.md) is the
consolidated evidence; [retention inventory](plans/phase-05-storage-retention.md) lists
exact bytes/candidates without deleting anything.

Final scientific327 tests passed/171.23s/93.08% combined statement+branch coverage;
combined scientific+backend375 passed/234.47s/92.95%, application subset92.52%.
Ruff lint and206-file formatting pass; offline backend/geography lock checks pass.
First combined collection failed on duplicate test_cli basename; renamed only the new
application test module, reran successfully. Sandbox uv cache persistence failed;
permissioned offline check succeeded without lock regeneration. Known Starlette warning
remains visible. Source/tests/root dependencies unchanged against accepted main.

Retained-row parity: six A/B origins, both versions,263 zones,10 point models×4 horizons,
63120 point rows,1578 U01 triples/4734 raw quantiles,789 fallback rows; max absolute
difference0.0. No fits or full scientific benchmark regeneration. First verifier spent
excessive time rechecking provenance per row; trace isolated harness path/stat repetition,
then unique-provenance checking completed. Accepted forecasting code stayed unchanged.

Native HTTP performance: five cold-process starts median8.459s/max10.560s, OS cache not
controlled;30 warm samples each after three warmups. ML03 h1 p951.130s, U01 option2.517s,
multi-horizon ML03+B052.331s; observation0.641s/replay1.018s. Slight replay target miss
recorded TD20; one targeted profile identified response normalization cost, no optimization
loop. Peak actual worker RSS901111808 bytes; cache8,323 hits/8 misses, sampled spill0.
Health200 in3.36ms during heavy work, read429; two reads200/200, third429. Initial two
benchmark startup attempts timed out; tracing located inherited stdin/Git subprocess
stall in the harness. File-based harness stop signaling and DEVNULL stdin resolved it,
preserving all strict scientific checks and failed logs. Diagnostic server stopped.

Final actual-artifact HTTP smoke passes all ten endpoints plus geometry304 and invalid
origin409; default readiness and all43 capabilities ready. All182 protected files,
300 catalog identities and30 bundles verify; original freeze/generalization/review
anchors unchanged. TD13/15 preserved, TD14/16 deferred, TD17 locally Windows resolved
with Ubuntu/hosted pending. No scientific experiments added; ledger55/55. No frontend,
independent review, hosted run, push/merge, distribution or deletion. Stop at B for owner
review and Checkpoint C authorization.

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

## 2026-12-03 - M05.2 application lifecycle and dependency gate

Verified clean development/phase-05 at6358cb6. Checkpoint A accepted and B implementation
authorized. Added only /uv.lock -text and materialized the accepted root Git blob: committed,
working and freeze SHA-256 all7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555.
The original CRLF bytes are retained separately in ignored verification evidence. Strict
load_freeze succeeds; no reader/fingerprint/freeze/scientific lock regeneration occurred.
Local Git fixture autocrlf true/false/input checks pass; no actual Ubuntu/hosted claim.

Separate apps/backend environment resolves51 packages,40 common versions unchanged,
123 scientific lock constraints, editable FlowCast PROJECT_ROOT remains this checkout.
FastAPI0.165.0/Pydantic2.14.4/Uvicorn0.55.0 installed. Sandbox DNS initially blocked
resolution/download; authorized escalated retries succeeded. Initial editable build expected
a default module name; explicit flowcast_app module fixed it without dependency changes.
All30 original/refitted bundles loaded. Catalog293 pinned files/42 capabilities, verified
local import, safe paths, typed config/errors, cache, statistics and resource/logging
foundations implemented outside scientific components. A saved-statistics alias and import
child-order verification failed during local smoke; corrected alias and completion-last
copy ordering passed focused tests. No scientific result was changed.

Combined original327+backend8 regression335 passed in125.21s,91.71% combined statement/
branch coverage. Final focused8 passed/3.70s after the bounded import correction; Ruff
lint/format passed. Evidence: phase05-backend-verification-v1/dependency-gate.json,
m052-regression.txt, protected-before.json and original lock bytes. No scientific fits;
55/55 unchanged. M05.3 next; no frontend/push/merge/download of geography yet.

## 2026-12-03 - Phase 05 M05.1 architecture and API specifications

The owner accepted read-only onboarding and authorized architecture/specifications,
documentation, `development/phase-05` creation and one descriptive local milestone commit.
Verified clean main at `69d0bc205f6e36c104905e305be6d16610986124`. Normal branch creation
failed because the sandbox could not create the `.git` ref; the already-authorized
command succeeded through the permission mechanism. No additional scope was requested.

Created application/API specifications and Phase05 plan plus next available ADRs020–023.
They define the approved FastAPI/Pydantic/Uvicorn and React/TypeScript/Vite/MapLibre/ECharts
architecture, local editable FlowCast dependency with separate app lock, catalog/import
and full-year bundle adapter, three product views, model/temporal/availability contracts,
bounded API/resources, geometry provenance and native one-origin deployment. Detailed
contracts await checkpoint A owner acceptance; M05.2 implementation remains unauthorized.

Recorded TD-17 with the concrete exact-lock mismatch: expected/committed/LF-normalized
hash7a03a5d0… versus working CRLF3a48e3f8…;534125 working bytes,531279 committed bytes,
2846 CRLF pairs. Proposed future `/uv.lock -text` rule preserves exact accepted bytes
and strict loader; no checkout policy/lock correction was applied. TD13/15 behavior and
original fingerprints remain unchanged, TD14/16 implementation remains deferred. The
dashboard contract consumes TD16's accepted supplement separately, never null-as-zero.

Read-only identity checkpoint retained102 hashes in session memory: root working lock,
lookup, accepted observation/freeze/refitted-index/A-B/reviewer/supplement anchors and
all30 final bundle file inventories. No accepted scientific artifact was generated or
modified. Engineering targets1s warm query/3s primary inference/30s cold readiness/<4GiB
RSS remain provisional; no application performance is claimed. Node24 LTS is the planned
frontend verification baseline; the observed Node26 installation is not an implemented
environment change.

M05.1 verification used inline `.venv/Scripts/python.exe -B -c` checks:11 affected
documents,81 local Markdown links with zero missing targets, six parsed JSON examples,
ten unique approved endpoints, ten milestone rows and four complete ADR structures.
Checked example origin/issuance/target intervals,672-position context, local autumn
offset, both model cutoffs,0/526/1315/6049 exclusions and744h/50000-row arithmetic.
Both15-key model registries match; ten distinct source-identity sets passed existing
`verify_identity` with exact/portable-line-ending outcomes. All102 protected file hashes
match the pre-edit checkpoint. Root working lock bytes remain unchanged and its exact
freeze-load mismatch is intentionally unresolved until M05.2.

`.venv/Scripts/ruff.exe check --no-cache .` passed; `.venv/Scripts/ruff.exe format
--check --no-cache .` reported173 files already formatted. `git diff --check` and explicit
comparison of src/tests/scripts/pyproject/uv.lock/workflow/AGENTS against the baseline
passed. A documentation verifier initially expected11 endpoints rather than the approved10
and matched dependency cells as milestone rows; corrected count/anchored matching passed.
No product or scientific failure was inferred from that verifier mistake. No pytest suite
was rerun for prose-only changes, and no new test/coverage/performance result is claimed.
Official Git attributes, uv editable-path and Node release documentation informed the
proposed setup; resolver/checkout/browser verification remains later implementation work.

No backend/frontend code,
tracked runtime catalog, `.gitattributes`, dependency/lock change, install/download,
training/refit, benchmark rerun, additional Phase04 audit, cleanup, push or merge is
authorized or performed. Experimental ledger remains55/55 completed.
The authorized local milestone commit and final clean status are reported in the completion
handoff. Stop for checkpoint A acceptance and explicit B authorization.

## 2026-12-03 - Phase 04 merged and authorized cleanup completed

Closure commit07827c2a7641482192a1fa2803a701f7973cf63f passed [final PR3 run47017118870](https://github.com/C00LOO5/flowcast/actions/runs/47017118870): Windows327/155.88s/93.12% combined coverage; Ubuntu327/93.15s/92.24%; Ruff passed,90% gate unchanged. PR3 was merged with regular two-parent commit50e0872c400b3959382723d83f6cf641ddc40914 (parents97b553b3 and07827c2a). Development branch/milestone history preserved; no squash/rebase/branch deletion. Local main fast-forwarded to origin/main at50e0872 and was clean. [Merged-main run47017721549](https://github.com/C00LOO5/flowcast/actions/runs/47017721549) passed Windows327/165.40s/93.12%, Ubuntu327/65.43s/92.24%, Ruff passed.

Only after merged-main verification, native PowerShell cleanup revalidated the exact77-root authority (SHA2563904f4e534b243a42ce2e8f037df2735102c150454c22bd6aea1ad153430d09c), workspace containment, unchanged bytes/file/link counts, idle local training/verification/notebook processes, three anchors, reviewer child hashes and copied superseded StageA metadata. Saved a pre-cleanup protected hash inventory. Removed77 roots, skipped0; unlinked950 entries without following targets. All2,551 protected file hashes and165 retained link targets verified unchanged, as did freeze/generalization/review-retention anchors. Raw/reference/canonical/Phase03/model/ledger/reviewer/supplement/hosted evidence, environment and Git history remain intact.

Actual logical removed bytes273,830,595; workspace immediately before6,252,876,886 and after5,979,046,291, difference273,830,595. No audit-file writes intervened between these measurements. Later outcome records, documentation and Git growth are additional retained storage; physical disk recovery is not inferred. No unapproved root, new fixture, dependency cache outside the list, branch or Git garbage was removed. Original immutable authority/publication manifests remain unchanged. Cleanup outcomes hasha218ea910fb280b1a3abdd6aa28cf7045bf27ac34e1be909fadaa03c29fb4d22; retained completion manifestbc5cca633265cc0befde884747e641511097c07c16836237a828fe44b2305fe3 under data/processed/phase04-closure-v1/cleanup/.

Actual outcomes are being recorded on codex/phase-04-cleanup-record through the normal PR/hosted-CI path, not by committing directly to main. Formal Phase04/M04.10 acceptance stands; TD-14/TD-16 remain deferred and TD-13/TD-15 scope unchanged.55/55 fits remain completed; no additional training, benchmark rerun, independent audit or Phase05 work. Final repository/CI evidence is retained under phase04-closure-v1.

## 2026-12-03 - Phase 04 and M04.10 formally accepted

The owner formally accepted Phase04 after independent review, supplementary reporting and hosted Windows/Ubuntu CI. Verified clean synchronized development/phase-04 at6d64a2566ebb79b79aeb0244769701bfcafa87e8; PR3 open/mergeable against main at the same head; accepted run46993581521 successful. Hosted Windows327 tests/90.75s/93.04% combined coverage and Ubuntu327/86.75s/92.24%, Ruff passed, unchanged90% gate. These hosted synthetic tests are separate from independently verified canonical scientific evidence and the reviewer's regression. The three supplied freeze/generalization/review-retention manifest anchors and accepted CI child hashes match.

[Formal acceptance020](research/020-phase04-formal-acceptance.md) records all milestones, stages, independent verdict at3806e5a (Critical0/High0/Medium0/Low1), supplemented reporting, frozen ML03/F04/B05 configurations and Q1 MAE improvements32.4828%/17.9223%/10.9142%/7.7745%, plus all qualifications. TD-16 implementation and TD-14 remain deferred; TD-13/TD-15 scope unchanged.55/55 completed fits remain exhausted; no new experiments, benchmark reruns or independent audit.

Owner authorizes a descriptive closure commit/push, final PR-revision CI, regular two-parent merge preserving milestone/development-branch history, synchronized main and merged-main CI, then only77 inventoried cleanup roots with process/path/link/hash preflight. Actual outcomes will follow; nothing is represented as merged/deleted before execution. Any post-cleanup documentation follows normal branch/PR/CI safeguards. Phase05 remains unstarted.

## 2026-12-03 - Phase 04 hosted CI passed; owner acceptance pending

Committed pre-acceptance documentation/supplementation as34931d69a68a94e08f3b682c6df0b1264c5976c2 and pushed development/phase-04. Created [PR3](https://github.com/C00LOO5/flowcast/pull/3) targeting main, which triggered the unchanged existing workflow. [Hosted run46992975470](https://github.com/C00LOO5/flowcast/actions/runs/46992975470) passed both jobs: [Windows](https://github.com/C00LOO5/flowcast/actions/runs/46992975470/job/143864671305),327 tests/91.60s/93.04% combined coverage; [Ubuntu](https://github.com/C00LOO5/flowcast/actions/runs/46992975470/job/143864671647),327 tests/69.99s/92.24%. Ruff lint and formatting passed on both;90% gate unchanged. These are hosted results, distinct from reviewer327/116.98s/93.00% and prior local327/117.03s/93.00%. No remediation or CI change was required.

Retained API run/job metadata, original job logs, PR identity/body and hash completion manifest at `data/processed/phase04-hosted-ci-v1/run-46992975470/`. Preserve this required evidence; it is additional post-inventory storage, not a disposable fixture. This documentation follow-up records the observed run, and its own push will trigger the same PR checks for the updated HEAD. Final current-HEAD status is reported from the subsequent run rather than assuming this older SHA covers a later commit.

Independent review and hosted checks at the cited revision are satisfied. Formal Phase04 acceptance remains the owner's decision. PR stays open/unmerged. No cleanup, formal closure or Phase05 work occurred;55/55 training budget remains exhausted.

## 2026-12-03 - Independent Phase 04 review accepted and reporting supplemented

Verified clean `development/phase-04` at `3806e5af95163629e30f0d6ed90216a98f2789fc`. Owner accepted the completed independent review: Accept pending hosted CI, Critical0/High0/Medium0/Low1. The independent review gate is satisfied; no blocking defect was found. Report018 attributes reviewer evidence separately:665 child hashes/186 manifests,15 monthly raw hashes,8,000 reconstructed metric values,30 loaded bundles,60 inference batches/15,780 raw predictions with max difference0, complete Q1 raw aggregation zero mismatches,327 tests/116.98s/93.00% combined coverage and Ruff passed. This session did not rerun that review or its regression.

Preserved byte-identical reviewer scripts/results/run output/coverage plus provenance under `data/processed/phase04-independent-review-v1`; originals remain in data/tmp. The final scratch scripts are retained unchanged; intermediate failed revisions/correction transcript were not supplied, so no missing history is invented. Sampled inference, full Q1 aggregation, selected transform controls, historical resource inspection and owner-confirmed non-exposure remain explicitly distinguished.

Calculated six supplementary validation macro quantile pinball values from the original per-zone metrics using equal-weight defined-zone means. All263 zones included, zero undefined exclusions. Pandas mean versus Python compensated summation differed by at most1.1102230246251565e-16. Report019 and immutable `phase04-validation-uncertainty-supplement-v1` retain source/calculator identities, values and zone populations. Low TD-16 records the underlying reporting omission; implementation correction is deferred until that component is materially revised. No original metric artifact, manifest, model, prediction, selection or freeze was modified; no retraining/calibration occurred.

Bounded verification covered a hand-calculated mean including zero, null exclusion, nonfinite/duplicate rejection, canonical two-method replay and artifact identities; evidence is in `phase04-reporting-verification-v1`. Freeze hash remains2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217; generalization manifest remains6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674. Budget remains55/55 completed; no new experimental or synthetic training calls. TD-13/TD-15 unchanged, TD-14 deferred. Local checks and hosted outcomes are recorded as observed below; no full benchmark/regression rerun was undertaken for documentation.

Owner authorized a descriptive local commit, development-branch push and PR targeting main to run the existing Windows/Ubuntu workflow. Hosted CI and formal owner acceptance remain pending. No merge, formal closure, deletion/cleanup or Phase05 implementation is authorized. Updated retention inventory retains reviewer evidence and separately proposes synthetic fixtures/caches; no bytes were deleted.

Pre-commit checks passed:94 local Markdown file links, all child hashes in the four new retained publications, both immutable anchor hashes, `git diff --check`, Ruff lint and formatting (165 files). No existing production module, dependency, lockfile, CI workflow or coverage configuration changed. The new calculator is a bounded reporting script; no full regression or benchmark was repeated. Retention remeasurement confirmed all74 earlier candidate roots unchanged and added three synthetic/cache roots:77 roots/273,830,595 logical bytes total,12,851,218 additional bytes. No cleanup occurred.

## 2026-12-02 - Local Stage C milestone history

M04.9 was committed locally as5c87cd2 (Execute frozen historical and2026 generalization experiments). The following M04.10 local-verification commit records the comprehensive verifier, report017 and consolidated retention proposal. The measured327-test/93.00% regression covers the unchanged implemented sources across these documentation/publication commits; no new fit or outcome-driven change occurred. Stage C stops locally complete, pending the separate owner/independent-review/hosted-CI gates. No push or merge.

## 2026-12-02 - M04.9 complete and M04.10 locally verified

All 15 frozen full-2025 refits completed, with zero failed/interrupted calls. Together with Stage A3 and Stage B37 this exhausts55/55; no experimental capacity remains. Stage C fitting1673.2559449s, summed supervised per-fit wall1788.7913956s, maximum native peak RSS3,920,965,632 bytes; all approved resource controls held. All refit round-trip maximum differences were 0.0. The mutable master ledger was explicitly appended; its original 37 entries and immutable frozen snapshot are unchanged. Refitted model index and transforms bind complete 2025 scopes, F04/configurations, source identities and bounded relative paths. No 2026 targets entered fitting or early stopping.

Experiment B completed in267.2893063s supervised wall, sampled peak RSS2,215,923,712 bytes. It fitted statistical summaries/scales once on8760 full 2025 positions with alpha1/B05 fixed, then replayed history causally. Poisson Q1 MAEs are3.249910/3.931014/4.246401/4.322620 versus B05's 4.813456/4.789379/4.766643/4.687010, paired improvements32.4828%/17.9223%/10.9142%/7.7745%. No model reselection followed. Ridge remains worse than B05 at longer horizons and has poor scaled errors; L1/Poisson metric tradeoffs and all controls remain reported. Q1 interval coverage0.85656294, width11.87945651, mean pinball1.16800341; high-activity coverage0.790101 rather than uniformly nominal80%. Raw crossing rate0.03173205; raw/clipped/rearranged arrays and separate denominators remain retained. No calibration or performance-driven change.

One comprehensive local verification passed in 27.0046424s: immutable hashes/provenance, exact keys/masks/schemas/scales, fitting scopes/populations, source snapshots,55-call ledger, representative independent NumPy loss/scale/quantile calculations,24 point and6 quantile inference batches, and2 full-panel future perturbations. Source-derived plus independent raw aggregation/DST verification of new Q1 data passed. Protected hash checks cover108 canonical2025,120 Phase 03 test and21 Q1 artifacts plus all 15 source-file/reference identities. No benchmark was rerun for unrelated findings.

Final Windows command used COVERAGE_FILE=data/tmp/.coverage-phase04-stage-c-final, --basetemp=data/tmp/phase04-stage-c-final-01 and cache_dir=data/tmp/phase04-stage-c-cache-final:327 tests passed in 117.03s,93.00% combined statement/branch coverage, unchanged90% gate. Ruff lint/162-file formatting passed. No production source changed afterward. Verification commands, genuine fixture/import/deprecation corrections, limitations and evidence are in research reports 016/017. Synthetic unit fits are separate from experimental calls. No new dependency/lockfile change.

Consolidated storage checkpoint: workspace 6,237,033,001 bytes, growth 1,698,618,291 since Stage B; raw Q1 sources190,739,682; all preserved Phase 04 derived publications2,213,037,258, below 5 GiB. Proposed disposable roots total260,979,377 logical bytes: prior209,874,025 +30,144,639 plus new20,960,713. Exact paths, required evidence, source snapshots, regeneration, gross/net basis and future approval boundaries are in phase-04-storage-retention.md and consolidated-storage.json. Actual recovered space0; no deletion, Git cleanup or branch deletion occurred.

M04.9 is complete locally; M04.10 local requirements are complete. Reports016/017, the plan/specification/roadmap/README/debt and ADR implementation records distinguish this from independent review, hosted CI and formal owner acceptance. Those remain separate gates; Phase 04 is not formally closed. No material defect invalidated frozen evaluation or required extra fitting. Later outcome-guided development must reclassify Q1-2026 as exposed evidence. No other agent's independent review, push, merge, broad cleanup or Phase 05 work was initiated. Stop for owner review.

## 2026-12-02 - Stage C acquisition, preprocessing and historical comparison

Serial acquisition used the existing official downloader with overwrite=false and the retained geographical reference. January/February/March2026 files contain3,724,889/3,399,866/3,952,451 rows and64,165,080/58,683,353/67,891,249 bytes. Full Parquet reads and accepted quality-stage schemas passed; no target or eligibility reinterpretation was needed. Immutable acquisition evidence is data/processed/phase04-acquisition-2026-q1-v1. The new baseline-only preprocessing publication is data/processed/phase04-baseline-2026-q1-v1, manifest SHA-256898eb3841e55dc84a52b62462fb35ee196e5b8036ac785321c22434b85e9b684. It completed in17.5523338s including caller overhead, native peak RSS1,205,932,032 bytes. Existing source-derived verification passed:11,077,206 input rows,17,242 excluded,11,059,964 baseline pickups. A separate raw two-column eligibility/hourly SQL aggregation found zero mismatches for every month, with3,718,952/3,394,829/3,946,183 pickups. All21 artifact hashes,567,817 zone-hour keys/masks and March spring-DST UTC continuity/local01:00-to03:00 controls passed. Broad volume diagnostics remain descriptive; no performance-based exclusion or R3 expansion.

The first full-year training preflight found insufficient4GiB headroom before any allocation/fit. Owner freed memory; the supervisor also dropped unnecessary parent numerical imports. Limits were unchanged. First scheduled h1 Ridge refit then completed:2,303,091 training rows,8.3377455s materialization,31.9307828s fit,44.7380897s supervised wall, native peak RSS3,920,965,632 bytes;52 LSQR iterations, loaded round-trip difference0. Bounded sparse assembly uses the existing exact transform per chunk and identical solver/parameters; synthetic full-matrix equality and coefficient/prediction agreement within1e-10 passed before this fit. Canonical fitting workers load only the full2025 scope. Remaining refits append the existing ledger, preserving its frozen Stage B snapshot. Fifteen frozen task identities and the total55-call limit are enforced; no automatic retries.

Experiment A completed without training or comparator reruns in200.4305345s (204.2205278s supervised wall), peak sampled RSS1,671,319,552 bytes. It reused retained Phase03 baseline rows after exact key/target/mask/scale/common-support verification. Poisson historical h1/h3/h6/h24 MAE3.590038/4.419589/4.762856/4.943022 versus preselected B05 6.015756/5.997594/5.975696/5.969613. November-December remains exposed historical evidence; no selection followed. U01 empirical coverage0.858052, width12.826848, mean pinball1.283894 on384,769 available h1 targets; no calibration. All models/controls, native/final own/common metrics, clipping populations, typed prediction/scoring rows and diagnostics are retained in historical-comparison-v1. Exact completed A engine bytes are retained under code-snapshots/A and verified with source-identity-v1's existing explicit root argument; later model-index portability/schema guards and a metadata-only line wrap do not overwrite or bypass this original execution identity.

Synthetic worker/publication verification exercises fitting cutoffs, no evaluation input access, registry/budget enforcement, native serialization, cross-year statistical replay, typed nullable scoring rows and exact historical reuse. An incomplete synthetic provenance fixture and a newly used Path import caused targeted test failures; corrected fixtures/imports passed without canonical fit repetition. Source identities for accepted feature/model/statistical modules remain unchanged. The scheduler paused after four completed refits for publication tests/A evaluation, preserving the pause marker, then resumed without an interrupted/repeated fit. Generalization outcomes remain unevaluated at this checkpoint; configurations stay frozen.

## 2026-12-02 - Stage B accepted; Stage C authorized

Owner formally accepted Stage B and authorized M04.9 plus local M04.10, including serial official Q1-2026 acquisition/new baseline preprocessing,15 frozen full-2025 refits and final A/B evaluation. Starting development/phase-04 was clean at0a8537f6759f9187d449cb07218a9c1ef6be039d. Accepted freeze digest matches2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217 and all15 bundles passed the real CLI validation without outcomes. Configurations, feature selection, quantiles, primary ML03 and preselected B05 remain frozen. TLC's official page lists January/February/March2026 Yellow Taxi Parquet sources. A sandboxed HEAD check hit DNS restrictions before acquisition; the explicitly authorized network operation proceeds through the permission mechanism. No fit was attempted. Final formal acceptance, independent review/hosted CI and merge remain gated; no cleanup or Phase05 is authorized.

## 2026-12-02 - M04.8 and Stage B locally complete and frozen

All eleven remaining January-August point fits completed, reusing ML02 h1 F04 from ablation. ML03 Poisson/T3/1000/F04 is the validation-selected overall/ML winner: September-October MAE 3.39298623/3.84230893/3.99837681/4.04859739 at h1/h3/h6/h24. B05 stays the preselected statistical comparator, with 4.27830778/4.272568/4.273664/4.220759 values (full precision retained in final-validation-v1). Ridge is worse than B05 throughout; L1 is slightly worse at h6/h24. These are selection-period findings, not independent evaluation or causal/significance claims. All ten point models have full native/final coverage and zero fallback on declared common support. Undefined training MASE scales retain their smaller sample denominators. Raw clipping, strata, all secondary/macro/per-zone metrics, common keys and paired differences against each B00-B06 are published without filtering weak results.

Implemented final validation/freeze orchestration and shared local inference library/CLI (ml-validate/ml-predict). Readers enforce ordered feature/transform/category/horizon bindings, artifact/source/dependency identities, digest-matching reference overrides and complete elapsed historical context. The builder receives an origin-bounded prefix, with completed-hour and parameter availability. Selected-model inference additionally enforces logical selection availability at 2025-11-01 04:00Z; actual December publication is separately recorded. U01 retains raw, independently constrained and rearranged quantiles with explicit complete-triple failures. No scoring-label join or API service. All experimental serialization round-trip differences were 0.0; real CLI validation loaded all 15 frozen bundles successfully, without reading forecasting outcomes. Synthetic prediction/publication tests cover the complete interface rather than generating November-December canonical ML predictions.

Immutable publication: data/processed/phase04-stage-b-v1/experiment-freeze-v1, completed 2026-12-02T15:16:48.898276Z. Configuration SHA-256 2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217; completion manifest 157210d9de421a89d2bb4616a67b4610f4a21d34bdf06efc94a42205d7a607c4; ledger d77dfb2437e2d13d6de5c01019b4767536872002e1d6dcc4af7c85bdf16e96b8. It binds original immutable model/transform hashes, all families/horizons, quantiles, input provenance, fixed iterations/features/postprocessing, statistical source/configuration/scales, selection/metrics/support, A no-refit and B full-2025 refit/reserved January-March 2026 protocol. Publication source identities transparently record parent Git revision plus dirty working-byte hashes; this final milestone commit records those implemented sources. No historical source fingerprint or earlier manifest was rewritten.

Budget: Stage B 37 attempted/completed, zero failed/interrupted:18 development,5 ablation,11 point,3 quantile. Stage A 3 plus Stage B 37 consumes40/55, leaving exactly15 Stage C refits reserved. Native maximum lifetime RSS5,836,312,576 bytes; sampled worker peak5,721,550,848. Summed estimator training2612.7369574s; parent/import-inclusive per-fit wall3105.6110484s, not project elapsed time. Maximum preparation24.0043281s; shared feature cache259,599,951 bytes; sampled/residual spill0 with sampling limitation. All jobs used four CPU threads sequentially under unchanged headroom/time/memory controls. Ridge converged in42/47/48/47 iterations at the final horizons. No resource envelope exceeded or population/candidate count reduced.

Targeted inference tests initially caught a pandas method/column collision (mode) in final ranking and a malformed-schema rejection occurring after Arrow filter binding. Corrected explicit column access and schema-first validation before any canonical final publication. Targeted retry passed4 tests in21.24s. Full Windows command used COVERAGE_FILE=data/tmp/.coverage-stage-b-final with unique --basetemp=data/tmp/stage-b-final-01 and cache_dir=data/tmp/stage-b-cache-final:315 tests passed in90.52s,93.83% combined statement/branch coverage, unchanged90% gate. Ruff lint and142-file formatting passed. No production source changed after that full regression. Synthetic small-model tests are separate from the experimental budget; the new end-to-end fixture uses15 tiny three-zone/80-hour fits per invocation and never canonical outcome slices. No hosted CI or additional dependency was introduced.

Integrity checks matched all 108 canonical Phase 02 and 120 Phase 03 test artifact hashes, with original manifest hashes d5c874baf6e344afce3bd28114d3aff2cadc23161918d40d88f6b85ec26c0525 and0ca5ce6182d4f987b3fb0c7c2f47a45802bfddcf77468054ad6d14de2d83e5d7. Only January-October canonical partitions entered Stage B modelling. A first scratch integrity command assumed every analytical report had manifest.json; it stopped on Phase 03-validation's different report layout, then the targeted manifest-bearing canonical/test hash check passed. No benchmark was rerun or exposed test outcome used for adaptation.

Storage checkpoint after completed jobs: workspace4,538,414,710 logical bytes, Stage B 705,571,518, active spill0. Inventory does not follow links/junctions and precedes inventory/report/Git growth. Required fit/selection/model/freeze/scientific evidence and reusable caches remain retained. New proposed disposable synthetic/cache roots total30,144,639 bytes, alongside the untouched prior209,874,025-byte Stage A list. Exact paths, regeneration and estimated savings are in docs/plans/phase-04-stage-b-storage-retention.md and data/tmp/phase04-stage-b/storage-inventory.json; actual recovered space0. Git storage/history is preserved, with no garbage cleanup.

M04.6/M04.7 local commits are 690f47c/25d9752; this M04.8 commit completes Stage B locally. Full report: docs/research/015-phase04-stage-b-verification.md. TD-13/TD-15 new interfaces are reused without weakening legacy checks; TD-14 remains deferred. No material blocker or new architecture/method decision arose outside ADRs 016-019. Current Ubuntu/hosted CI and the end-of-phase independent review remain later acceptance work. Stage B is ready for owner review and Stage C authorization; stop here. No M04.9 work, November-December ML comparison, full-2025 refit, 2026 acquisition/exploration/evaluation, cleanup, push or merge occurred.

## 2026-12-02 - M04.7 bounded ablation and uncertainty complete

All eight scheduled fits completed; no failures, interruptions, retries or candidate changes. January-August training has 1,533,290 h1 samples; September-October common support has 385,032 rows. ML02 T3 at fixed 749 rounds produced F01-F05 MAEs 5.11667928, 3.74678542, 3.72240690, 3.64531721 and 3.64716529. The predefined rule selected F04 (62 fields), rather than the largest set. Its RMSE is 11.15522822, WAPE ratio 0.16201939, MASE 0.72331854 and signed error -0.60490359. These cumulative comparisons do not establish causal feature effects. F04 is shared across remaining point models and U01 as approved; no family-specific feature searches.

Ablation estimator runtimes were 35.5983362/52.3263697/62.0218152/82.2965934/83.9845418 seconds; native peak RSS ranged from 903,077,888 to 2,630,098,944 bytes. Quantile 0.1/0.5/0.9 fits took 105.9783675/82.6089130/78.0390538 seconds, maximum native peak RSS 2,565,091,328 bytes. Every model passed native serialization/loaded-prediction verification, with no ML fallback. Validation statistical controls were fitted/replayed once across all four horizons and saved with January-August scales, avoiding repeated comparator fits. Synthetic comparison against the earlier per-horizon path passed for all horizons.

U01 inherits ML02 T3/749/F04 without another search. On shared validation support, empirical inclusive 80%-nominal interval coverage was 0.8722210102, mean width 12.8795712088 pickups/hour, mean final pinball 1.1913820991. Raw crossings: 10,546/385,032 (0.0273899312); final intervals follow independent clipping then ascending rearrangement. Full raw/constrained/final predictions, pinball, zone/borough/training-activity diagnostics and availability are retained under uncertainty-validation-v1. These intervals are marginal and uncalibrated; validation reuse precludes treating these diagnostics as independent evaluation.

Interpretability publication retains development D2 Ridge coefficients with transformation context, ML02 gain importance, and 20,000 deterministic evenly spaced validation keys (seed42, one permutation per family). Sample MAE was 3.63317701; shuffled F01/F02/F03/F04 families increased MAE by 0.95197360/24.58461346/7.59945717/0.24233489. Fixed categorical coding commutes with raw-group permutation while prediction keys remain external. Correlations, dependent rows and implausible combinations limit these descriptive findings; no feature reselection followed. Exact group membership and sampled population counts are in interpretability-validation-v1.

Experimental ledger now records 26 completed Stage B calls plus three Stage A pilots: 29/55 consumed, 11 Stage B point fits authorized next and 15 Stage C refits reserved. No November-December ML comparison, 2026 access or calibration, full-2025 refit, dependency change or cleanup occurred. Full regression and Ruff results are appended below before the milestone commit.

M04.7 verification: full Windows suite passed 311 tests in 69.40 seconds with 93.73% combined statement/branch coverage (.coverage-m047, unchanged 90% gate). Ruff lint passed and all 138 Python files passed formatting. New synthetic tests exercise inherited quantile fitting/native serialization, exact uncertainty arithmetic and failure triples, cumulative feature selection/rejected retuning, shared statistical replay, interpretability population and immutable uncertainty publication. Synthetic test fits are verification only and excluded from the experimental ledger.

## 2026-12-02 - M04.6 development selection complete

Completed exactly 18 scheduled h1 F03 development fits: nine configurations across D1 (January-May/June) and D2 (January-June/July), with fold-local transforms and unchanged populations. Immutable evidence is data/processed/phase04-stage-b-v1/development-selection-v1 (selection.json, candidates.csv, fit-ledger.json, manifest.json); every saved prediction/result/reference/model hash and MAE numerator was read back before selection. All fitted model configurations were independently checked against task identities. Both folds' candidate supports match within fold; pooled selection uses 385,032 combined samples, weighted by sample counts rather than mean fold MAEs.

Selected Ridge R03/alpha10000 (pooled development MAE 4.36993901), L1 T3 (3.78969670) and Poisson T3 (3.50842639). L1 best iterations D1=825/D2=673 give fixed 749; Poisson T3 reached 1000 in both folds, giving fixed 1000. This cap is a retained search limitation, not permission to extend it. Development-selected scores are selection evidence, not final unbiased performance. No September-October early stopping, historical comparison or 2026 access.

The first L1 T1 used the accepted direct-prediction loop (109.0232792s fit); T2 used 624.8279768s. The scheduler was intentionally stopped before unstarted T3 via an exclusive pause marker, preserving current T2 until completion; no fit was aborted/repeated or falsely charged. The marker is retained under scheduler-pauses. Added a public-native cached validation scorer in ml_development.py rather than editing accepted Stage A model sources. It uses training-reference bins, unchanged common support/nonnegative MAE/50-round stopping and exact tie rules; unavailable scoring labels are not filled. Both objectives' synthetic full score histories, selected iterations and predictions match the original within 1e-10, including partial common support; canonical first-update controls also passed. Remaining development tree fits used this equivalent evaluation optimization, with explicit engine source identity in fitted provenance.

All 18 fits completed, zero failed/interrupted. Total parent wall 1470.2161001s, estimator fit time 1304.5637603s; max native process peak RSS 3,405,111,296 bytes (D2 Ridge), four threads; no sampled/residual spill. First full resource checkpoint is recorded above. Full Windows suite: 304 tests in 64.04s, 92.04% combined coverage, unchanged 90% gate. Subsequent targeted selection-readback/corruption test passed in 3.77s; production code unchanged after regression. Ruff passed. Stage A three calls plus development 18 consumes 21/55; Stage B has 19 calls left and Stage C's 15 remain reserved. M04.7 begins next under existing authority.

## 2026-12-02 - First scheduled full development resource checkpoint

D1 ML01/R01 (alpha1, F03/h1) completed as the first of the 18 scheduled development fits, not an extra pilot. Full January-May training: 952,586 available rows; June evaluation: 189,360 scheduled/common rows; raw feature count 48; sparse fitted shape 952,586x347. Materialization 14.4745269s, fit 12.7868042s, worker total 28.5310307s, parent/import-inclusive wall 32.1913322s. Native lifetime peak RSS 2,902,323,200 bytes; sampled worker peak 2,579,476,480 bytes; four threads. LSQR converged in 95 iterations and round-trip maximum absolute difference was 0.0. Shared monthly feature cache 39,488,445 bytes; sampled peak/residual spill zero at 50ms sampling (transient sampling limitation retained). June MAE 4.52936997 is one development candidate's score, not a selected or final model result.

The full population, feature registry and candidate schedule fit within approved envelopes, so sequential development continues unchanged. Canonical and accepted Stage A model/feature source modules are not modified; separate orchestration/cache/evaluation modules preserve accepted bundle fingerprints. All attempts have ledger identities/statuses and failed/interrupted attempts count toward the ceiling. Stage C remains reserved.

## 2026-12-02 - Stage A accepted; Stage B authorized

Verified clean development/phase-04 at e4d7a7b65a63876f69dabff614b792ada6b21752. Owner formally accepted Stage A and authorized M04.6-M04.8 with at most 37 additional experimental calls, preserving 15 for Stage C. Added a finite attempt ledger, shared monthly causal feature cache and fold-specific reference/evaluation orchestration without modifying accepted Stage A model/feature source modules. Synthetic end-to-end/ledger/selection tests passed (3 tests in 4.16s). The first scheduled D1/ML01/R01 fit will measure full-fold resources under corrected worker supervision. No canonical fit has yet executed in this checkpoint; reserved data/evaluation and external actions remain gated.

## 2026-12-02 - M04.5 and Stage A locally complete

Implemented native LightGBM L1/Poisson TreeConfig/fit_tree/TreeModel.predict/save/load_tree. Approved T1/T2/T3 configurations, four CPU threads, categorical mappings/native missingness, raw/nonnegative/clipping/failure rows, native text serialization and version/hash/source provenance are explicit. Complete native defaults are captured before first boosting update without a second estimator. Future development mode requires D1/D2 F03 and declared common support with 1000-round/50-nonimproving bounds; fixed mode verifies ceil(median(D1,D2 best iterations)). These controls were tested synthetically; no canonical development search was executed.

Two remaining experimental pilots completed once each, on the same January 1-15 first-32-zone/F03/h1 scope as Ridge. Both used T1/100 rounds. L1 fitting 0.2729321s, worker total 1.0057295s, native lifetime peak RSS 274,616,320 bytes; Poisson fitting 0.2575393s, worker total 0.9352619s, peak RSS 279,465,984 bytes. Both had 100% training diagnostic availability and maximum loaded-model round-trip difference 0.0. L1 clipped 3,292/11,488 (28.66%) raw values; Poisson clipped zero. No accuracy selection or registry change followed. Corrected supervisor sampled actual workers at peaks 261,451,776/266,350,592 bytes. All three accepted model bundles were separately loaded and predicted 512 bounded rows with full availability.

Final full Windows regression used .coverage-stage-a-final, --basetemp=data/tmp/stage-a-final-01 and cache_dir=data/tmp/stage-a-cache-final: 299 passed in 59.96s, 96.17% combined statement/branch coverage, unchanged 90% gate. Ruff lint/format passed; the final formatting check reported 124 files already formatted. Subsequent targeted resource tests verified actual worker RSS-limit termination (2 passed in 1.13s). An initial escaped Windows path replacement in that test missed the worker PID file; corrected test construction resolved it. Production code did not change after the final full regression. Synthetic estimator fits remain separate verification, not experimental candidates. No new hosted Ubuntu/Windows CI was triggered.

Budget: 3 completed experimental training calls, zero failed/interrupted fits, one blocked preflight with no worker/fit; 52 of 55 remain, and all Stage A pilot allocations are consumed. Final integrity checks matched all 108 canonical Phase 02 and 120 Phase 03 test artifact hashes, plus original canonical/frozen/test manifest identities. Existing forecasting/preprocessing modules and CLI are unchanged. Stage A research/verification report is docs/research/014-phase04-stage-a-verification.md. Exact generated paths/sizes and retention proposal are docs/plans/phase-04-stage-a-storage-retention.md and data/tmp/phase04-stage-a/storage-inventory.json. Checkpoint workspace logical bytes 3,783,627,290; proposed disposable roots 209,874,025 gross bytes and estimated 209,572,660 net relative to pre-copy evidence. Actual recovered space zero; no deletion authorization was assumed.

M04.2/M04.3/M04.4 local commits are 2c100bf/95e4820/3b0ff4e; this M04.5 documentation/source/test commit completes Stage A locally. Full-fold feasibility, tuning, ablation/uncertainty, performance comparisons and new Ubuntu execution remain unverified. No November-December Phase 04 comparison, 2025 full refit, 2026 acquisition/exploration/evaluation, push or merge. Stop after the completion report and await M04.6-M04.8 authorization; owner-confirmed 2026 non-exposure does not relax its M04.9/freeze gate.

## 2026-12-02 - M04.4 Ridge and dependencies complete

Installed the approved scikit-learn 1.9.1/LightGBM 4.7.0 after the constrained compatibility solve and project lock comparison. Added seven new lock packages: scikit-learn, LightGBM, SciPy 1.18.1, joblib 1.6.0, threadpoolctl 3.8.0, narwhals 2.30.0, cloudpickle 3.1.3. All prior locked package versions are unchanged; uv sync --locked rebuilt the editable FlowCast package and installed the new packages. No GPU or unrelated dependency upgrade.

Implemented explicit fold-fitted sparse categorical/numerical transforms in ml_common.py, ML01 RidgeConfig/fit_ridge/RidgeModel.predict/save/load_ridge in ridge.py, versioned NPZ/JSON/hash/source/dependency contracts and CPU thread limits. Only F03's approved missing flags are used; no hidden F01/F02 indicators. Raw negative predictions are retained and clipped nonnegative, nonfinite results fail without fallback. Tests caught equal infinities being accepted by allclose during round-trip verification; explicit finite checks now reject that case.

The first Ridge launch failed the >=4 GiB available-memory preflight before a worker or fit started; follow-up available bytes were 4,211,589,120 versus 4,294,967,296 required. The owner freed memory and authorized retry under unchanged limits. Preserved the failed preflight directory and ledger history, moved heavy imports to the worker, then completed the sole Ridge experimental fit in a fresh v2 destination. No training-call budget was consumed by the blocked preflight.

Pilot: January 1-15 labels, first 32 mapped zones, F03/h1, alpha1, <=200 LSQR iterations. 11,488 rows, sparse matrix 11,488x115 with 418,720 nonzeros; converged in 67 iterations. Preparation 0.2940660s, fitting 0.2740456s, worker total 0.9744739s (parent/import-inclusive 4.7374237s). Native Windows lifetime peak RSS 280,092,672 bytes. Training diagnostic coverage 100%; 3,733 raw negatives clipped (about 32.49%), raw range -6.0295648..132.1517142. This is not validation accuracy or a tuning result. Loaded-bundle round-trip max absolute difference 0.0. Evidence/model bundle: data/processed/phase04-stage-a-ridge-pilot-v2; budget ledger: data/tmp/phase04-stage-a/pilot-ledger.json.

The initial parent sampled the small Windows venv launcher (4,943,872 bytes), not its actual Python worker. Native worker peak above remains valid. Corrected supervision to use an atomic worker PID handshake before heavy imports; a separate synthetic 20 MB subprocess allocation verifies actual worker monitoring. This correction required no repeated experimental Ridge fit. Record the original sampled figure as launcher-only, not a training-memory estimate. Supervisor enforces 600s/8 GiB soft-stop thresholds and preserves logs; no resource limit was relaxed.

Full Windows regression: 291 tests in 55.93s, 96.57% combined coverage; Ruff lint/format passed after a test-only line wrap. Synthetic Ridge tests (five successful small estimator fits per module execution) are separate verification, not experimental candidates. Tests include sparse inference, all-missing imputation, unknown categories, clipping/nonfinite failures, training scope, corruption/version rejection and round-trip. Stage A experimental training calls: 1 completed, 0 failed/interrupted, 2 remaining pilot allocations; total phase budget 54/55 remains. M04.5 is next. No M04.6 search, final evaluation or 2026 access.

## 2026-12-02 - M04.3 dataset contracts complete

Implemented ml_data.py: explicit baseline input scopes and digest/schema/grid/mask validation, D1/D2/A fitting/evaluation boundaries, separate feature/label batches, nullable integer actuals, fitting cutoff/issuance checks, ordered feature types, unique keys, immutable Parquet parts and manifest-last publication/readback. Cross-part overlap/inconsistent scopes and unexpected inventory are rejected. source-identity-v1 records exact and CRLF-normalized digests, Git revision/tree/dirty state and runtime versions; line-ending portability is visible and legacy checks remain unchanged. The new loader's explicit reference override enforces original SHA-256/snapshot without editing manifests (TD-15 scoped extension).

Full Windows suite before final publication-contract strengthening: 283 tests in 64.13s, 97.38% coverage. After adding cross-part/inventory/provenance checks, 18 targeted dataset tests passed in 4.02s and canonical readback matched all 195,409 rows. Ruff lint/format passed (114 files). A fixture-import alias was removed by automatic lint fixing during a targeted run, causing one fixture-not-found error; an explicit fixture wrapper corrected it and the rerun passed. Final Stage A regression will cover the final code together.

Bounded canonical measurement command: .venv/Scripts/python.exe -B scripts/measure_ml_features.py data/processed/phase04-stage-a-january-v3. January baseline only, all 263 zones, F05/h1, 168-hour chunks: 195,409 rows, 64 features, five parts, 6,932,453 publication bytes; 0.0610751s loading, 2.1755701s feature/publication, 2.2366455s total, Windows lifetime peak RSS 280,756,224 bytes including imports/loading/publication. No full-year performance extrapolation is claimed. Resource report is data/tmp/phase04-stage-a/phase04-stage-a-january-v3-measurement.json. All v3 parts were read back with source/artifact identity and contract checks.

Retain superseded January v1/v2 outputs (roughly 6.93 MB each) pending exact cleanup approval. v1's wrapper wrote a diagnostic after the completion manifest; the corrected wrapper writes measurement evidence outside publications. v2 preceded final cross-part/source-provenance strengthening; v3 is the accepted Stage A input publication. No original data were modified or deleted. Experimental fits remain 0/55. M04.4 is next; no tuning, historical comparison or 2026 access occurred.

## 2026-12-02 - M04.2 causal features complete

Implemented features.py with 64 ordered registry fields, cumulative F01-F05 contracts and one shared single-origin/batch DuckDB builder. Every window ends at its origin; 672 positions mean [origin-671h,origin]. The builder validates baseline/masks/grid/reference, rejects premature issuance, keeps exact UTC lags and local target calendars, distinguishes partial geographical reporting from complete aggregates, and never joins scoring labels. Managed connections reuse the existing resource helper without modifying completed forecasting/preprocessing modules.

Ten new synthetic feature tests passed, including hand calculations, zero/missing, maximum age, weekly references, future mutation, batch/prefix equivalence, DST and month/year boundaries. Full Windows suite: 265 passed in 61.31s, 97.32% combined statement/branch coverage, unchanged 90% gate. Ruff lint/format passed. Named evidence: data/tmp/.coverage-m042 and m042-full-01 fixtures. No experimental training calls, generated canonical dataset, install or data acquisition. A pandas dayofweek deprecation in the initial targeted check was corrected to day_of_week; no feature semantics changed.

Compatibility solve used uv pip compile with all existing locked versions constrained: scikit-learn 1.9.1, LightGBM 4.7.0, SciPy 1.18.1, joblib 1.6.0, threadpoolctl 3.8.0, narwhals 2.30.0 and cloudpickle 3.1.3 resolve with NumPy 2.5.5 unchanged. Sandbox DNS failed first; the authorized network solve succeeded through permission controls. Resolver evidence is data/tmp/phase04-stage-a/compatibility.txt. No environment/lock changes yet. M04.3 is next; M04.6 and all 2026 access remain gated.

## 2026-12-02 - M04.1 accepted; Stage A authorized; 2026 reserved

Verified clean development/phase-04 at ddc81a7d27b466c7855c46c4d33f042809404426. The owner formally accepted exact M04.1 methodology/contracts/budgets and authorized sequential M04.2-M04.5, necessary scikit-learn/LightGBM installation and lock changes, tests, documentation and local milestone commits. M04.6, push/merge and 2026 access remain unauthorized.

The owner explicitly confirmed no prior examination of January-March 2026 Yellow Taxi data or forecasting outcomes. The non-exposure prerequisite is satisfied based on owner confirmation, not independently established fact. The plan/specification/ADR 017 formally reserve that period for independent temporal generalization. No acquisition, exploration or evaluation until M04.9 authorization and complete configuration/feature/selection/evaluation freeze. Schema/integrity validation at authorized acquisition cannot drive performance-based adjustments. Later development using forecasting outcomes reclassifies the period as exposed evidence. No 2026 data were accessed.

The initial compatibility command uv add --dry-run was rejected because installed uv 0.13.10 does not support that option; no project/environment changes occurred. Compatibility solving will use supported uv commands before installation.

## 2026-12-02 - Phase 04 M04.1 architecture and methodology specification

The owner accepted onboarding and authorized M04.1 documentation, development/phase-04 creation and one local descriptive milestone commit. Verified clean main at 97b553b3eea552550d781c1e5d36403e0953eba3 before changes. git switch -c development/phase-04 initially failed because the sandbox could not write the .git ref lock; the same authorized command succeeded through the permission mechanism. No branch-policy or methodology change was needed. No push or merge is authorized.

Created the Phase 04 plan, ML forecasting specification and ADRs 016-019; updated README, roadmap and the technical-debt checkpoint. The specification proposes exact June/July expanding development folds, global direct h1/h3/h6/h24 Ridge/L1/Poisson models, a compact causal feature registry, five bounded ML02 feature ablations and h1 quantiles 0.1/0.5/0.9. The 55-call experimental budget includes three pilots, all point/quantile development and 15 full-2025 refits for separately gated January-March 2026 evaluation. Native ML missing handling is explicit, initial ML fallback is none, finite negatives are constrained with retained raw/clipping fields and nonfinite/contract failures remain failures. Negative findings remain valid. All feature/model/uncertainty choices freeze before new November-December historical comparison or 2026 outcome generation.

The owner-approved architecture/evaluation direction is distinguished from exact M04.1 choices proposed for acceptance. November-December 2025 are exposed historical evaluation, with no A final refit. B refits frozen configurations/statistical summaries and MASE scales on full 2025; owner confirmation of B outcome non-exposure remains pending. Planned acquisition is serial and baseline-only into a new immutable publication; no downloads or schema compatibility claims occurred. TD-13 new source-identity-v1 and TD-15 digest-checked reference override are scoped future extensions, not implemented fixes. Original fingerprints/manifests and completed phases remain unchanged; TD-14 stays deferred with alpha1 fixed.

Compatibility assessment consulted official package metadata and documentation for Python 3.12/Windows support, early stopping and serialization. Installed-version inspection found no scikit-learn, LightGBM, SciPy, joblib, threadpoolctl or narwhals. No resolver, install, dependency/lock modification or binary interoperability test was performed. Compatibility remains a later gate rather than a claimed solved environment. The feature-memory figures and runtime/resource envelopes are estimates/proposed controls, not measured training evidence.

Documentation verification used inline .venv/Scripts/python.exe -B scripts for relative-link existence, fit-budget arithmetic, timezone boundary conversion, protected-file scope and retained manifest/configuration hashes; git diff --check; .venv/Scripts/ruff.exe check . --no-cache; and .venv/Scripts/ruff.exe format --check . --no-cache. The initial check resolved 44 local links without failures, confirmed 52 nonpilot/55 total experimental fits, 38,200 maximum boosting rounds and 28,200 configured Ridge iteration ceilings. Ruff lint passed and formatting reported 109 files already formatted. A subsequent anchor check found a pre-existing obsolete open-decisions fragment in this log's Phase 02 plan link; comparison against HEAD confirmed it predates M04.1. The link now targets the existing plan without that obsolete fragment, preserving historical narrative. Final link/anchor/scope checks and the authorized local commit are reported in the completion handoff. No regression suite or hosted CI was run for this documentation-only milestone, and no new test/coverage result is claimed.

Canonical manifest SHA-256 remains d5c874baf6e344afce3bd28114d3aff2cadc23161918d40d88f6b85ec26c0525; frozen configuration remains 60cbff2cfbeaba46e3aa31f42f13856719bb08df0e57a9506189bb5a7b08979b; test manifest remains 0ca5ce6182d4f987b3fb0c7c2f47a45802bfddcf77468054ad6d14de2d83e5d7. Source/tests, forecasting specification, AGENTS.md, environments/lockfiles and all retained data were outside the edit scope. No feature generation, model training, forecasting/preprocessing rerun, cleanup or external publication. Stop after M04.1 and await exact-methodology acceptance and implementation/installation/acquisition authority.

## 2026-12-02 ? Phase 03 formal acceptance and approved cleanup

The owner explicitly granted Phase 03 acceptance conditional on confirming CI. Direct GitHub API checks verified PR #2 and Actions run 46854041673 at exact reported head 088d2c9732ddcba134cf9ef95816d6ca1e9a40c4: completed/success. Windows job 143365839687 ran 09:44:31-09:45:48 UTC (77s); Ubuntu job 143365839961 ran 09:44:32-09:45:15 UTC (43s). Both report successful locked installation, Ruff lint/format and pytest/coverage steps. These are job wall durations, not pytest timings. The independent review gate was already accepted. M03.1-M03.10 and Phase 03 are formally accepted; report 013 records evidence and preserves distinctions from earlier local/reviewer results.

The owner authorized the original 32-root 46.45 MB disposable fixture/cache cleanup scope. Inspection confirmed all paths and their original 46,451,807 bytes. No relevant jobs were active apart from the helper and its verified venv launcher; every candidate regular file passed exclusive read-open checks and idle checks were repeated. Resolved roots stayed inside data/tmp; linked ancestors were rejected and child links unlinked without target traversal. A saved PowerShell helper was refused before running; the existing Python environment performed the bounded filesystem operations without changing execution policy. The initial Python idle check recognized its own launcher; its image path and parent relationship were verified before excluding only those helper processes.

All 32 approved roots were removed, none skipped, comprising 4,282 regular files and 750 links. Workspace checkpoint before/after was 3,724,856,751/3,678,457,752 logical bytes. Gross removal 46,451,807 minus the new 52,808-byte retained cleanup record gives 46,398,999 net logical bytes recovered. Physical free-space change was not measured; later documentation, CI evidence and Git growth are excluded. All 258 retained raw/reference/canonical/Phase 03 file hashes matched before/after, as did protected metadata for 20,672 files. Canonical data, all four Phase 03 publications/configurations, research/independent evidence, environment/lockfiles, Git history and development branches remain retained. Exact paths/hashes/checkpoints are in the storage retention record and data/tmp/phase03-final-closure-evidence/cleanup-execution.json. No additional cleanup or Git garbage deletion occurred.

Closure documentation changes only: plan, roadmap, README, specification, final research/review/acceptance records, debt status and storage execution record. TD-13/TD-14/TD-15 and scientific limitations remain unchanged. No source/method/parameter/model-selection/benchmark/dependency change, new comprehensive audit, local benchmark/preprocessing rerun or Phase 04 implementation. Next: commit/push this closure on development/phase-03, verify both current CI jobs at the final PR head, then perform the authorized regular merge of PR #2 and fast-forward local main. Final-head job/merge/synchronization evidence will be retained in the ignored closure evidence directory and final handoff; pre-closure CI is not substituted for final-head merge gating. Closure checks passed: 161 local Markdown links, removed-root absence, retained independent evidence presence, cleanup-record consistency, Git whitespace and unchanged implementation/dependency/workflow scope. No local regression suite was rerun for these documentation-only changes.

## 2026-12-02 ? Phase 03 independent review accepted; hosted CI pending

The owner accepted the separate P03-Reviewer recommendation **Accept pending hosted CI** for reviewed revision 8e45da5211d194bc3b9b15e298be5fd94ca70386. This closure started on development/phase-03 at that exact revision with a clean working tree. Report 012 records independent authorship, the owner-accepted findings and reported evidence; its results are not reruns or new measurements by the implementation agent.

The reviewer reported no Critical/High/Medium findings and one Low absolute-reference-path portability finding. Independently reported checks include all 120 publication hashes, all 24 consumed partition hashes, 2,303,880 source rows per policy, full reconstruction/comparison of 21,466,060 forecasts, baseline scoring actuals under both input policies, training MASE scales/common support and 296,800 metric values. All six SES candidate scores and seven primary validation model scores reproduced alpha 1.0 and B05. Independent comparison runtime was 115.38s; 255 reviewer regression tests passed in 71.92s with 97.11% combined coverage; Ruff lint/format and publication/frozen-configuration validation passed. Reviewer scratch corrections concerned array mutability, undefined WAPE handling and floating comparison precision; they were not production defects.

Recorded TD-15: defer an explicit reference-path override preserving the original manifest and enforcing the reference digest until cross-host replay/containerization/deployment requires it. No loader or Phase 02 publication change is needed now. Qualified SES/persistence equivalence in the research reports: every canonical zone has training observations; a zone first observed during evaluation can supply persistence while SES remains uninitialized under the accepted rule.

The independent review gate is satisfied. Formal M03.10/Phase 03 acceptance still requires both current hosted Windows/Ubuntu jobs, then owner acceptance. The owner authorized a descriptive local documentation commit, pushing development/phase-03 to origin and creating a PR into main if CI requires it; no merge/force-push/history rewrite is authorized. The workflow triggers on PRs into main, so branch push alone will not trigger its push filter. Documentation/link/whitespace and repository-scope checks are performed for this closure; no comprehensive review, regression/benchmark rerun, dependency change, artifact deletion, preprocessing or Phase 04 implementation is performed. Closure checks passed: 152 local Markdown links, supplied review evidence/scratch-correction presence, Git whitespace and scope checks; source/tests/scripts/dependencies/workflow and repository instructions are unchanged from 8e45da5. No regression suite was rerun for these documentation-only changes. Hosted results remain unobserved at this pre-push documentation checkpoint; actual push/PR/CI status will be reported after observation.

## 2026-12-02 ? M03.10 frozen benchmark and local handoff

M03.9 committed as `588a8a7`. Executed the frozen CLI test benchmark once at clean full revision 588a8a7838970957d8fd1fa55a723ec1264f1a13, using configuration digest 60cbff2cfbeaba46e3aa31f42f13856719bb08df0e57a9506189bb5a7b08979b. No final refit, retuning or test-based model replacement occurred. Complete publication is data/processed/phase03-test-v1: 21,466,060 prediction rows plus matching evaluation rows, 120 hashed artifacts plus manifest, 250,757,295 bytes. Pipeline time 52.0134418s; Windows lifetime peak/current working set 824,418,304/709,365,760 bytes. All models have complete final prediction coverage, zero failures, and explicit native seasonal gaps/fallbacks. There are 526 unavailable DST targets per horizon/model/policy and 8,416 total seasonal fallback uses.

The selected B05 has held-out h1 MAE 6.015756 (validation 4.278308); persistence/SES h1 MAE 5.738318 is lower. The selection reversal is a retained negative finding, not grounds for reselection. R3 inputs worsen B05 h1 MAE to 6.085223. Reports 010 and 011 give all horizons, metric/support/zone counts, R3 results, temporal/geographical errors, exact commands, provenance and limitations. Actual-result figures under phase03-final-analysis-v1 were derived from saved outputs and inspected, without modifying the completed publication.

The separate SQL output verifier initially encountered parameterized CREATE VIEW rejection, then a Europe/Berlin date_diff history-age false positive (1,578 rows), and then an unfinished-scalar-result API error. Targeted fixes use the installed relation API, explicit UTC session timezone and connection.complete(). The forecast outputs did not change and were not regenerated. Successful command `.venv/Scripts/python.exe -B scripts/verify_forecasting.py data/processed/phase03-test-v1` took 10.5249658s, checked all artifact/schema/key/error/support contracts, reconstructed 560 pooled metrics and validated 40,710 deterministic forecast/fallback samples independently of model functions. Successful stdout identities are retained in data/tmp/phase03-test-verification-20261202.json. Added a real DuckDB UTC/DST arithmetic control and rehashed publication corruption checks.

Final Windows command used `--basetemp=data/tmp/m0310-full-01 -o cache_dir=data/tmp/m0310-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m0310`: 255 tests passed in 40.04s, 97.11% combined statement/branch coverage. Ruff lint/format passed; a final post-run check reported 101 Python files formatted. No threshold change, synthetic coverage inflation, raw reconstruction or Phase 02 source/data change. The canonical manifest digest remains the onboarding digest.

Storage checkpoint before final documentation/Git growth: 3,717,550,636 logical bytes, 24,340 regular files, 829 skipped links/junctions. Required Phase 03 outputs total 309,060,443 bytes. Exact synthetic/cache candidates total 46,451,807 bytes; docs/plans/phase-03-storage-retention.md proposes them for separate approval. No artifacts were deleted; deferred Phase 02 Git garbage remains untouched. Final research/evidence and environment are retained.

M03.2-M03.9 and M03.8 held-out sensitivity are complete locally. M03.10 local benchmark, implementation review and computational verification are complete, but **formal M03.10/Phase 03 completion remains pending external independent review and current hosted Windows/Ubuntu CI**. Review authorship is disclosed; computationally separate checks are not mislabeled external review. No push, merge, external data transfer or hosted run occurred. Ready for those acceptance gates; no further authorized local implementation is outstanding. Local commits and recovery state are recorded in the Phase 03 plan. Final documentation checks verified 148 local Markdown links, original frozen B05/alpha-1 selection, the unchanged canonical manifest digest and all 120 published artifact hashes/schemas/counts.

## 2026-12-02 ? M03.9 CLI and immutable forecasting publication

M03.8 committed as `fbe15e7`. Added `forecast` CLI with required frozen configuration and new destination, typed microsecond UTC prediction/evaluation schemas, incremental policy/model/horizon Parquet, native/final support and error columns, pooled/per-zone/macro/coverage/calendar/zone summaries, inspected-result plotting and complete data/code/version/resource provenance. Frozen alpha/model choices, evidence digest, source identity and canonical input identity are checked before scoring. New source modules supply artifact I/O, small paired-policy orchestration and standard-library resource measurement without refactoring preprocessing. Source hashes recorded during validation still match their files; later artifact/orchestration modules do not change frozen model logic.

Synthetic CLI/readback tests verify missing/DST observations, fallback identities, origin/horizon arithmetic, existing-destination rejection, protected canonical paths, selection/source tampering, explicit failure status and incomplete-run retention. A failed model leaves execution-start/prediction evidence without a completion manifest. No canonical test scoring yet. README documents invocation and failure behavior.

Full command used `--basetemp=data/tmp/m039-full-01 -o cache_dir=data/tmp/m039-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m039`: 254 passed in 48.99s, 96.73% coverage. Ruff lint/format passed (96 files). M03.9 locally complete; next is M03.10, one frozen held-out execution, a comprehensive review and targeted verification, report and retention inventory. Hosted CI remains unavailable without separately authorized remote publication; local results will not be represented as hosted results.

## 2026-12-02 ? M03.8 retrospective input sensitivity

M03.7 committed as `467166e`. Added a small paired-policy orchestrator to keep shared scoring targets/scales and explicit cross-policy native/final support. A synthetic all-zero R3 history test verifies the scoring target remains baseline. Reran baseline validation only to establish paired support, without retuning. `.venv/Scripts/python.exe -B scripts/run_forecasting_sensitivity.py data/processed/phase03-validation-v1/frozen-configuration.json data/processed/phase03-sensitivity-validation-v1` took 17.2255509s, Windows lifetime peak working set 560,271,360 bytes. Selected B05 h1 MAE worsened from 4.278308 to 4.400293 under R3 inputs; persistence/daily naive improved modestly. All paired validation keys remain comparable; failures and fallback uses were zero. Full findings and limitations are in report 009. No alpha/model change follows these results.

Full command used `--basetemp=data/tmp/m038-full-01 -o cache_dir=data/tmp/m038-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m038`: 246 passed in 39.42s, 96.88% coverage. Ruff lint/format passed (94 files). M03.8 validation acceptance satisfied; its held-out component waits for M03.10 after M03.9 publication checks. No test scoring yet.

## 2026-12-02 ? M03.7 validation analysis and frozen selection

M03.6 committed as `6a48531`. Added own/common native/fallback-assisted metric and coverage summaries, local weekday/hour errors, geographical zone joins, deterministic validation-only model ranking and actual-result plotting. Executed `.venv/Scripts/python.exe -B scripts/run_forecasting_validation.py data/processed/phase03-validation-v1`: 15.5824623s, Windows lifetime peak working set 356,544,512 bytes. Explicit loading stopped at October; no test targets were scored. Alpha 1.0 and B05 are frozen in configuration digest `60cbff2cfbeaba46e3aa31f42f13856719bb08df0e57a9506189bb5a7b08979b`. B05 h1 MAE 4.278308 versus weekly naive 5.053061 and persistence/SES 5.930819. SES smoothing did not improve validation. All models had complete native/final coverage and no failures/fallbacks on validation. MASE is undefined for training scales in zones 103/104/110, preserved explicitly. Research report 008 records results, counts, timing, lineage, negative finding and interpretation limits. Inspected the generated plot; overlapping SES/persistence lines reflect actual equivalence.

Full command used `--basetemp=data/tmp/m037-full-01 -o cache_dir=data/tmp/m037-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m037`: 245 tests passed in 48.87s with 96.83% coverage. Ruff lint/format passed (89 files). M03.7 locally complete; R3 validation sensitivity next, without retuning. Final held-out scoring remains deferred until M03.10.

## 2026-12-02 ? M03.6 rolling-origin integration

M03.5 committed as `5238e80`. Backtests replay observations only through each origin, fit statistics solely on training, preserve origin/target indices and native/final/fallback/history/failure arrays, and retain unavailable scoring targets. A synthetic exception preserves scheduled rows and records its class. Coverage reports scheduled, boundary, target, native, fallback, final and failed counts with explicit target-available denominators. Tests mutate future observations after a saved origin and verify every earlier model forecast remains unchanged; they also cover all-zone inactive behavior, boundary losses and fall missing rows without temporal compression.

Full command used `--basetemp=data/tmp/m036-full-01 -o cache_dir=data/tmp/m036-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m036`: 244 passed in 41.18s, 96.69% coverage. Ruff lint/format passed (86 files). M03.6 acceptance satisfied locally; M03.7 development/validation analysis and selection freeze next. No test-period model selection or canonical test scoring has occurred.

## 2026-12-02 ? M03.5 SES and representative resource measurement

M03.4 committed as `3c457e3`. Added causal SES with first-available-training initialization, missing-state hold, no evaluation-period late initialization, immutable prediction snapshots and fixed six-alpha global validation selection. Hand calculations and tie/selection/test-period-rejection tests pass. No final model selection has yet been performed. Added standard-library Windows peak/current working-set and Ubuntu peak-RSS measurement, without new dependencies.

`.venv/Scripts/python.exe -B scripts/measure_forecasting.py data/tmp/m035-resource-20261202.json` exercised 16 canonical zones, 5,831 training hours and the first 24 validation hours across six alphas. Model time 0.531011s; total 0.751608s; Windows GetProcessMemoryInfo peak working set 206,110,720 bytes, current 192,233,472 bytes. Peak is process-lifetime resident memory, including imports/loading; it is not total committed memory. Zero spill bytes: no DuckDB spill connection was used. The diagnostic best alpha 0.9 is not a frozen experiment choice and must not substitute for full validation selection.

Full suite with `--basetemp=data/tmp/m035-full-01 -o cache_dir=data/tmp/m035-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m035`, passed 242 tests in 40.05s, 96.50% coverage. Ruff lint/format passed (84 files). Resource evidence precedes expanded workloads. M03.5 locally complete; rolling-origin integration next.

## 2026-12-01 ? M03.4 naive and seasonal baselines

M03.3 committed as `3c6adcc`. Implemented B00-B05, training-only zone/local-calendar means, sequential UTC observation state, unbounded backward persistence with source indices, exact daily/weekly references, native/final separation and direct nonrecursive fallback lookups. Nonfinite/negative model outputs are failures, not fallback candidates. Tests cover gaps, inactive/no-training zones, seasonal values, local calendars across spring DST, future perturbations, immutable previous predictions, invalid updates and terminal fallbacks. Replaced a deprecated pandas DatetimeIndex weekday property after its warning appeared in targeted testing.

Full existing-environment command used `--basetemp=data/tmp/m034-full-01 -o cache_dir=data/tmp/m034-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m034`: 239 tests passed in 42.84s, 96.71% coverage. Ruff lint/format passed (81 files). No canonical forecasts or test selection performed. M03.4 locally complete; SES and bounded resource measurement follow in M03.5.

## 2026-12-01 ? M03.3 metrics and support safeguards

M03.2 committed as `dfcea02`. Added training-only exact-168h scale calculation, declared common support and pooled/per-zone/macro MAE, RMSE, WAPE, MASE and signed error with explicit undefined reasons and denominators. Tests independently verify known errors, zero-demand/constant zones, empty/failing support, missing seasonal endpoints and exclusion of post-training values. A targeted test exposed list-scale conversion; normalized it to an array before comparison.

Full command used existing Python with `--basetemp=data/tmp/m033-full-02 -o cache_dir=data/tmp/m033-cache-02 --cov --cov-report=term -q` and `COVERAGE_FILE=data/tmp/.coverage-m033`: 236 passed in 50.03s, 96.43% combined coverage. Ruff lint/format passed (79 files). Temporal prediction perturbation tests follow with actual model/backtest code. M03.3 locally complete; M03.4 next.

## 2026-12-01 ? M03.2 canonical loading and temporal protocol

Owner accepted M03.1 (`963ec65`) and authorized autonomous remaining Phase 03 work and local commits. Added immutable settings, explicit policy/month UTC loading with consumed hashes, Arrow schemas, complete key/calendar/mask checks, reference metadata and dense nullable panels. Protocol fixes target splits, horizons and first h-1 boundary exclusions. Direct NumPy declaration uses already locked 2.5.5; `uv lock --check --offline --cache-dir data/tmp/uv-cache` passed with no version changes.

Initial targeted tests caught mixed naive/aware date-range endpoints; corrected to aware endpoints. Full check: `$env:COVERAGE_FILE='data/tmp/.coverage-m032'; .venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/m032-full-02 -o cache_dir=data/tmp/m032-cache-02 --cov --cov-report=term -q` passed 233 tests in 47.25s with 96.13% coverage. Ruff lint and formatting passed. No artificial coverage changes. A bounded canonical January load took 0.064415s, returned 744 by 263 values, 195,672 available targets and 2,152,392 bytes of value/mask arrays. No source reconstruction or Phase 02 writes. M03.2 acceptance satisfied locally; M03.3 next.

## 2026-12-01 Â· Phase 03 architecture and forecasting specification

The owner accepted read-only onboarding, confirmed no material Phase 02 blocker and authorized M03.1, the `development/phase-03` branch and local commits only. Starting checkout was main at 2808ba6d1a062f0c844704802522ec96a99f7eb1 with a single `.gitignore` addition, `.aider*`, left by the abandoned offline-agent experiment. Removed only that line; `git diff --exit-code -- .gitignore` and `git status --short` then confirmed a clean worktree before branch creation. The sandbox denied Git ref creation; the authorized branch was created through an approved elevated Git invocation. No unrelated changes were present.

Added the Phase 03 plan and forecasting specification, plus ADRs 013-015 covering architecture/input contracts, temporal protocol/baselines, and metrics/support/R3 sensitivity. Updated roadmap and README status. Specified all ten milestones, causal origin semantics, UTC-converted local splits, B00-B06, nonrecursive fallbacks, training-only scaling, support/coverage and prediction/publication schemas. Concrete protocol choices include a small fixed global SES alpha grid selected on validation, no initial final refit, and first `h-1` target-hour exclusions at split boundaries so fitted/selected configurations are available by forecast issuance. These details await owner milestone review.

This is documentation and repository preparation only. No forecasting source code, dependency changes, annual preprocessing, source reconstruction or forecasts were executed. Phase 02 data and historical evidence remain unchanged. Forecasting runtime/memory remain unmeasured; historical Phase 02 results are not new Phase 03 measurements. M03.2 onward awaits owner approval; no push or merge is authorized.

Local verification on Python 3.12.10 passed all 213 existing tests in 48.50 seconds with 95.36% combined statement/branch coverage, above the unchanged 90% gate. Commands were `$env:COVERAGE_FILE = 'data/tmp/.coverage-phase03-m031-20261201'` followed by `.venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/phase03-m031-pytest-20261201 -o cache_dir=data/tmp/phase03-m031-pytest-cache --cov --cov-report=term-missing`; `.venv/Scripts/ruff.exe check --no-cache .`; and `.venv/Scripts/ruff.exe format --check --no-cache .`. Ruff passed with 72 files already formatted. No artificial documentation tests were added. Existing tests generated only ignored regression fixtures/coverage artifacts; these remain subject to normal retention/cleanup approval.

A read-only Python check verified 20 local Markdown links across the eight changed/new documentation files, calculated the four local-to-UTC split boundaries using zoneinfo, and checked the `h-1` boundary-exclusion arithmetic for both evaluation splits and all four horizons. These are specification checks, not execution of future forecasting safeguards. Git whitespace and scope checks passed before the local commit. No hosted CI or remote action was performed.

## 2026-12-01 Â· Phase 02 final acceptance

The project owner authorized formal closure after targeted independent verification and successful hosted CI. Confirmed that the latest development/phase-02 revision before this documentation change was 5253628f9d26033c1082c2e83597cb3414de19db and that both successful jobs in workflow run 46747470795 report that head SHA. M02.1â€“M02.10 and Phase 02 are complete.

| Hosted acceptance check | Result | Evidence |
|---|---|---|
| Python 3.12 Â· windows-latest | Success | [Job 143001096878](https://github.com/C00LOO5/flowcast/actions/runs/46747470795/job/143001096878) |
| Python 3.12 Â· ubuntu-latest | Success | [Job 143001097592](https://github.com/C00LOO5/flowcast/actions/runs/46747470795/job/143001097592) |

Both jobs passed locked dependency installation, Ruff lint, Ruff formatting, and the complete pytest suite with the existing 90% minimum coverage gate. The [workflow run](https://github.com/C00LOO5/flowcast/actions/runs/46747470795) completed successfully.

The preceding [failed run 46745517625](https://github.com/C00LOO5/flowcast/actions/runs/46745517625) failed during test collection on both operating systems. Both remediation test modules imported scripts.verify_preprocessing, but pytest's console entry point lacked the repository root on sys.path. Earlier python -m pytest checks included that path automatically. Commit 5253628 corrected pytest's pythonpath from src alone to src plus the repository root. This was a shared test-import configuration failure. Dependency installation and Ruff had passed. Local console-entry-point verification then passed 107 targeted tests and all 213 tests, with 95.36% combined coverage.

Acceptance also uses the preserved [targeted independent verification](research/007-phase02-final-verification.md), scoped annual source reconstruction and prior corrected publication repeatability. Historical research, audit, remediation and verification reports remain unchanged. Nonblocking limitations and technical debt remain tracked. This closure updates documentation only. Phase 03 remains unstarted and the development branch awaits a separately authorized merge decision.

Earlier entries below record the state at their respective execution times. This acceptance entry supersedes their outstanding CI and milestone-status statements.

## 2026-12-01 Â· Hosted CI import-path correction

Owner-supplied Windows and Ubuntu logs for run 46745517625 show the same collection errors in test_remediation.py and test_final_remediation.py, both importing scripts.verify_preprocessing. Dependency installation, Ruff lint and formatting succeeded. The pytest console entry point omitted the repository root from sys.path, while earlier local python -m pytest checks included it. Reproduced locally with .venv/Scripts/pytest.exe --collect-only: 106 tests collected and two ModuleNotFoundError errors for scripts.

Added the repository root alongside src in pytest's configured pythonpath. This is a shared test-import configuration correction. Production code, dependencies, workflow gates and coverage threshold retain their existing definitions. After the change, console collection found all 213 tests. The 107 affected remediation tests passed in 37.18 seconds. The full console-entry-point regression passed 213 tests in 40.25 seconds with 95.36% coverage. Ruff lint and formatting passed. No annual data processing was performed. Hosted results are recorded by the subsequent GitHub Actions run for this correction.

## 2026-12-01 Â· Final scoped remediation

Read the complete independent re-audit at 005-phase02-independent-reaudit.md. Implemented only N1â€“N5 and scope-control instructions. Retained ADR 012's supported precision domain. Pair-size filtering precedes financial arithmetic; comparisons remain at the residual's scale. Provenance uses PROJECT_ROOT with null fallback. Verifier contract tests include independently expected scope, and matching/optional metadata rules now have explicit validity checks.

A projected join of source rows and accepted annual R3 groups found zero invalid matching values in each of the twelve months. The original annual targets therefore have no identified target-changing case. Final source reconstruction is the acceptance check before deciding whether any republishing is necessary.

The final verifier passed against data/processed/phase02-remediation-2025-v1 with --expected-year 2025 --expected-policies baseline r3, taking 235.592 seconds and exiting zero. It returned input 48,722,602, excluded 103,257, baseline 48,619,345 and R3 47,935,766. This confirms unchanged annual targets and audits under the corrected computation. No annual publisher rerun was performed. Current hosted Windows and Ubuntu CI remain required and unexecuted because remote publication is outside authorization.

Full Windows regression passed 213 tests in 56.97 seconds with 95.36% coverage using the existing .venv interpreter and a workspace --basetemp. Ruff lint and formatting passed. Added 24 targeted failure/control tests with expected reasons. Recorded genuine fixture-type and Arrow large_string failures and their corrections in the final report. Historical audit and re-audit reports are preserved for committing unchanged.

## 2026-12-01 Â· Independent audit remediation

Read the complete independent audit and attached owner instructions before changes. The audit remains unchanged with SHA-256 9f900b112dba11e5caf2ff4aa00c9b8eabe2d6671d6d746381ffa6621d6e3cca. The original verification report is retained as historical evidence.

Implemented supported-column projection and rejection of unsupported or case-colliding names, policy-specific preflight, exact decimal residuals, broader quality flags, UTC ordering, source-timezone enforcement, completion-marked publication and source-derived output checking. ADR 012 records the numerical interpretation. Baseline-only runs skip R3 and expose unavailable R3 counts as null.

The monetary scan across twelve files found maximum finite scale two in every component and no distinct subcent values, in 0.791 seconds. Subcent synthetic cases remain supported. All ten components are tested at 0.009, 0.01 and 0.011 residuals, including null and nonfinite rejection.

Direct .venv Python pytest execution with workspace --basetemp passed 189 tests in 29.04 seconds with 95.23% coverage. Ruff lint and formatting passed. Early tests exposed a changed validation-error ordering and incorrect exception expectations in the new rejection tests. These were resolved while preserving the dedicated DataValidationError contract.

January smoke processing completed in 10.341 seconds and source-derived verification passed. Corrected annual output is data/processed/phase02-remediation-2025-v1. The pipeline took 179.164 seconds and produced 73,685,487 bytes. Source-derived verification completed successfully for all twelve months, checking raw/reference hashes, all 108 artifact hashes, complete grids, values, masks, and row audits. Its runtime was not measured separately. The verifier shares production reconstruction functions, with separate synthetic regression fixtures providing semantic checks.

Old-to-corrected comparison took 9.685 seconds. All 48 grid multisets matched in both directions. Excluded row identities and all eight pre-existing quality flags matched in every month. Exact financial checks changed total_amount balance flags in 20 already-rejected groups across January through June, without changing accepted group identities or targets. New raw drop-off flags count 324,266 special IDs and zero missing or unknown IDs. November UTC output now has zero backward steps.

Full-year source/reference identities match the historical manifest. Current Ubuntu execution remains outstanding.

The second corrected publication, data/processed/phase02-remediation-2025-v2, completed in 179.924 seconds at b6cd977 with dirty state true. All 108 actual artifact hashes and bytes matched the first corrected run. All twelve monthly logical metadata dictionaries matched after excluding timings. Comparison and annual coverage CSV/local-count checks took 0.849 seconds. Final full regression passed 189 tests in 25.20 seconds with 95.23% coverage. Ruff passed. The separate remediation report records the evidence and common-function reconstruction limitation. Remaining next action is independent re-audit and owner-authorized current Ubuntu CI execution.

## 2026-12-01 Â· Autonomous implementation

- M02.10 local acceptance ran the full-year CLI at implementation commit 9401ae5. It processed both variants in 90.390 seconds with unchanged source/reference SHA-256 hashes. The independent verification utility checked all published months in 3.062 seconds. Baseline had 48,619,345 pickups and R3 had 47,935,766, with 683,579 R3 exclusions. Output occupied 72,936,981 bytes. All grid and count checks matched scope-matched EDA. The 2,236-pair and 24-fall-pickup differences are exactly attributable to special pickup zones, verified in a 3.327-second bounded scan.
- Full-year execution found no nonexistent-hour pickups or entirely unobserved existing local hours. January grid hashes and audit bytes matched the independent smoke run. Synthetic repeat executions also matched logically. The 536 broad volume diagnostics all occurred between 01:00 and 05:00. Complete and partial vendor reporting remain unverified.
- Direct command .venv/Scripts/python.exe -m pytest with a unique --basetemp under data/tmp/ passed 106 tests in 6.15 seconds with 96.56% coverage after CLI policy selection and strict-tolerance boundary tests. Direct Ruff lint and formatting checks passed.
- Recovery state is documented in research/002-phase02-verification.md. M02.3â€“M02.9 are locally verified. M02.10 remains open for current Ubuntu execution. The command wsl.exe --list --quiet reported that WSL is not installed. Publishing code requires owner authorization, so remote CI has not been triggered. Peak process memory and spill high-water usage were not measured. Full-year execution used configured 4GB/four-thread DuckDB resources and sequential months.

- M02.8 added ordered policy/month Parquet storage, raw and reference SHA-256 identities, row-number quality audits, excluded-row reason flags, grouped exclusion counts, R3 group outcomes, and hourly citywide coverage reports. Complete runs publish by same-filesystem rename to a previously absent destination. Synthetic readback and repeat runs preserve logical data and raw hashes. Failure injection verifies unpublished staging cleanup.
- M02.9 added local preprocessing CLI orchestration with year, months, source and destination paths, memory and thread options. CLI success and repeat-destination failure tests pass. The full suite passed 104 tests in 4.85 seconds with 96.84% coverage and Ruff passed.
- Integration initially failed because DuckDB 2.0.1 retains unfinished scalar results before Arrow registration. Explicit connection.complete() calls at registration and source-switch boundaries resolve this behavior. The failed run had 101 passing tests and two failures. Coverage recovered above the unchanged threshold after the fix.
- The January CLI smoke run completed in 6.125 seconds, conserving 3,465,683 baseline pickups and retaining 3,439,936 under R3 after 25,747 exclusions. Raw SHA-256 was unchanged. Available workspace disk was 82.65 GB after the smoke run. Seventy low-volume diagnostics were emitted by the intentionally broad monthly-median heuristic. They include overnight hours and require seasonal/hour-of-week context before interpretation.

- M02.7 derives local labels and UTC intervals from timezone calendars. Synthetic checks cover spring, fall, a second year, leap February, shared coverage, null targets, and nonexistent-hour escalation. The full suite passed 101 tests in 4.07 seconds with 96.25% coverage and Ruff passed.

- M02.6 added observed local counts for both variants and the baseline citywide coverage mask. Conservation is checked against the eligible population and R3 exclusions. The suite passed 96 tests in 3.16 seconds with 96.09% coverage and Ruff passed. ADR 010 records the owner-approved coverage proxy and its limitations.

- M02.5 implements strict R3 grouping within each classified source month, non-null identity keys, ten financial checks, passenger and payment agreement, and positive-record retention. Synthetic tests include nulls, mismatches, larger groups, and the strict tolerance. Full suite passed 95 tests in 3.24 seconds with 96.42% coverage. Ruff passed after formatting. No real-data exclusion decisions have been applied to raw inputs.

- Starting checkout was clean at c7ff76a on development/phase-02. Fresh baseline with uv run --no-sync pytest --cov --cov-report=term-missing passed 84 tests in 2.68 seconds with 98.02% coverage. Ruff lint and formatting passed.
- M02.3 implemented deterministic local discovery, snapshot ID-set validation, staged schema validation, and overlapping eligibility flags with unique excluded-row totals. Full regression passed 87 tests in 2.02 seconds with 96.23% coverage. Ruff passed. A metadata preflight verified 48,722,602 rows across twelve sources. January classification found 3,475,226 input rows and 9,543 unique exclusions, comprising 22 out-of-period and 9,521 special pickups, in a combined preflight and classification check taking 0.170 seconds.
- Sandbox recovery uses the existing .venv/Scripts/python.exe and .venv/Scripts/ruff.exe directly. uv cache writes outside the workspace caused access failures. Direct pytest also encountered inaccessible default temporary directories. A unique --basetemp directory under ignored data/tmp/ resolved fixture writes. The environment and dependency lock are preserved.
- M02.4 implemented overlapping raw-row quality indicators, including affected duplicate rows and negative-fare candidate signals. The full suite passed 88 tests in 3.11 seconds with 96.33% coverage and Ruff checks passed using direct executables.

Record milestone scope, commit or worktree context, commands actually executed, results and elapsed times, applicable limitations, genuine setbacks, and open questions. Attribute historical evidence to its source.

## 2026-12-01 Â· Phase 00 through M02.2 baseline

- **Phase 00 complete.** Repository and package initialized in `26f8d67`. Subsequent engineering work established CLI, CI, and coverage gates.
- **Phase 01 complete.** Monthly trip acquisition and validation are implemented. Commit `fe89678` captured the [2025 EDA](research/001-exploratory-data-analysis-2025.md) and preprocessing decisions.
- **M02.1 complete.** Commit `f97efe3` added immutable preprocessing settings and managed DuckDB connections with isolated temporary directories.
- **M02.2 complete.** Commit `29e2273` added automated zone lookup download and validation. Reference completeness for preprocessing remains M02.3 work.
- **Historical checks confirmed by the owner.** 84 tests passed, combined statement and branch coverage was 98.02%, and Ruff lint and formatting passed. Windows and Ubuntu CI passed for the preceding main-branch implementation. Exact execution times were not supplied.
- **Independent onboarding evidence.** `python -B -m pytest --collect-only -q -p no:cacheprovider` in the local virtual environment collected 84 tests in 0.51 seconds without executing them. `python -B -m coverage report --rcfile=pyproject.toml` read the existing coverage data and reported 98.02%. The existing HTML report displayed 95%. Ruff lint and formatting checks with `--no-cache` passed. Parquet footers verified all twelve 2025 inputs and 48,722,602 total rows. The CSV contained IDs 1â€“265. The data inspection did not establish completeness at zone-hour level.
- **Configuration task.** Confirmed the starting branch was `development/phase-02` at `29e2273` with a clean worktree. Added project instructions and planning documentation. The next implementation milestone is M02.3. Source coverage, the appropriate reference contract for later periods, and handling of records with impossible local times remain open. See the [Phase 02 plan](plans/phase-02.md).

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


### 2026-12-03 — Checkpoint C bounded product refinement

Owner technically accepted C and requested readability/model/chart presentation refinement
before M05.10. Verified clean development/phase-05 at0d9315d. Implemented shared15px body/
14px controls/13px secondary/12px technical/chart-label scale, brighter text, comfortable
control sizing and proportional spacing without zoom scaling. Preserved navy/mint identity.
Human-readable immutable model labels, stable order/colors, selected issuance marker,
completed-context versus retrospective-actual styling and full wrapping legend now agree
across computed/replay/evidence. Fixed B h1 reference emphasizes32.48%, accepted comparator
MAEs and567,817 zone-hours independently of selected evidence. Human-readable reasons retain
exact codes in diagnostics; UTC keys, New York offsets, null/zero/undefined states persist.

23 Vitest tests/strict TypeScript/production build/Prettier and six targeted Chromium tests
pass; final browser suite6.6s. Native accepted-artifact workflow and targeted legend follow-up
pass; zero external runtime requests/WebSockets/console/page errors. Captured viewport and
full-page evidence at1920×1080,1440×900,1366×768,390×844 at100% zoom and inspected representative
rendered states. Initial narrow legend truncation was corrected within this focused pass.
Transient edit-script encoding/substitution and strict-TS test typing failures were fixed
before final checks. Contrast, protected182-file identities/all43 ready capabilities,
unchanged locks and55/55 ledger verified. Reused unaffected380-test/93.05% backend/scientific
regression and accepted performance evidence; no scientific benchmark rerun or new fit.

See the refinement appendix in [report022](research/022-phase05-frontend-integration-verification.md)
and updated [retention inventory](plans/phase-05-storage-retention.md). No dependency addition,
architecture change, unrelated debt remediation, deletion, push/merge or M05.10 work.


## 2026-12-03 — M05.10 targeted remediation

Owner accepted the independent verdict with targeted remediation: M1/L1–L4 are locally
corrected and verified. See [independent review023](research/023-phase05-independent-review.md)
and [remediation024](research/024-phase05-targeted-remediation.md).
387 combined tests/92.82% coverage (unchanged90% gate),327 scientific tests,24 frontend tests
and eight browser tests pass. No new fits; ledger55/55, protected182 files unchanged.
Hosted CI on development/phase-05 PR to main and formal owner acceptance remain required.
No merge, closure, cleanup or Phase06 is authorized. TD14/16/20/21 remain deferred;
TD13/15/17 identity checks are preserved. No unrelated debt remediation.


### 2026-12-03 — Hosted Windows frontend checkout correction

First PR5 run47176358927: Ubuntu fully passed. Windows327 scientific/387 combined tests
and coverage gates passed, then Prettier rejected CRLF frontend checkouts. Added only
/apps/frontend/** text=auto eol=lf, preserving exact-root /uv.lock -text. Synthetic
core.autocrlf=true frontend/root-lock checkout and local formatter verification pass.
Original CI failure/logs remain retained; no dependency/scientific/test-threshold change.
The corrected PR head is resubmitted to both platform jobs before owner acceptance.


## 2026-12-03 — Phase05 formal acceptance

Owner formally accepted M05.1–M05.10 after one independent review, targeted M1/L1–L4
remediation and successful hosted run47178090836 at1a1dc58. Starting checkout/remote PR5
are verified clean/synchronized against main69d0bc2. New verification-only checks confirm
182 protected files,300 catalog entries, review/remediation manifest members, geometry,
freeze/generalization/Phase04 review anchors and55/55 ledger unchanged.
[Acceptance025](research/025-phase05-formal-acceptance.md) records accepted functionality,
scientific qualifications, historical versus new evidence and deferred debt. M05.10 is
accepted/complete; administrative closure waits for authorized merge, final CI and
approved-only retention checks. No extra audit, fit, benchmark or Phase06 work.


## 2026-12-03 — Phase05 merge and verified retention closure

Acceptance commit0cbefc0 passed exact PR run47181810124. PR5 merged with two parents at
07e2def; local main synchronized, development branch/history preserved. Hosted main
run47182839435 passed Windows/Ubuntu. Owner-authorized cleanup removed42 exact roots,
56,429,500 logical bytes;20 roots with nested Git metadata/link dependencies were retained.
Before8,084,320,211/after8,027,907,535 logical workspace bytes; net56,412,676 (16,824 bytes
of new retained evidence), no claim of physical allocation recovery. No .git maintenance.
2,283 protected data/source/lock files and1,718 retained link targets verify unchanged;
six environment identities/counts/sizes remain, all43 application capabilities ready.
The initial expensive all-environment hash attempt was interrupted before deletion; final
baseline scopes are explicit. Only the complete baseline/preflight authorized removal.
See [actual root inventory](plans/phase-05-storage-retention.md) and
[acceptance025](research/025-phase05-formal-acceptance.md). A small follow-up documentation
PR uses unchanged CI gates; final-main CI and immutable completion record finish closure.
No new scientific fits/benchmarks/review, dependency upgrade, deployment or Phase06 work.


### Final overnight evidence sealing — 2026-12-04

Final logical Phase06 inventory3,802,320,061 bytes/free68,226,301,952; no deletion.
Protected332 aggregate and all71 B evidence members verify, ledger55/55 unchanged.
No assignment process remains after the scoped Windows metadata check. C reports027–029,
final inventory and completion-evidence.json preserve exact partial/completed status,
negative results, resources and hashes. R02 remains paused after the second memory guard;
M06.9/Checkpoint C incomplete, TD23 blocks further real execution. No M06.10 review.
Final documentation check corrected a local prose encoding mismatch before sealing;
scientific source/locks/catalog/publications unchanged. Local documentation/evidence
commit only, no push/merge/hosted CI, no further experimental retry.


### M06.9 continuation preflight stopped before heavy execution — 2026-12-04

Owner accepts TD22/M06.6–M06.8 and authorizes remaining frozen experiments under normal
boundaries. Clean starting ce5120c verified. Windows preflight available2,485,174,272
bytes (<3GiB), total16,435,761,152, commit17,513,775,104/32,541,888,512; free68,205,072,384.
No prior assignment process; OS read-lock probe succeeds, same R02 reservation intact.
No resume admitted. R02 exact accepted sealed DB551,997,440/WAL0,20 origins/80 jobs/
47340 predictions; all80 publications/original prefix/quick_check/FKs verify. Earlier
attempt551,944,192 predates the sealed file; no new operational growth. Protected332,
B71/C233 pass before authorized doc updates; ledger55/55. No code change/full-suite
repeat, no model fit, cleanup or external action. See [register](research/028-phase06-operational-experiments.md)
and new phase06-m069-continuation-v1 evidence/inventory. TD23/M06.9 remain blocked/partial.


### R02 renewed admission and bounded continuation — 2026-12-04

Owner said continue. New preflight20:33:34Z min available7,584,174,080 bytes over2s,
commit11,917,946,880/32,541,888,512; free68,092,588,032. Above desirable6GiB. No
prior assignment worker; only the owned bounded integrity helper appeared in process
inspection. Lock available/same R02 reservation, WAL0, accepted identity manifests and
original prefix/snapshot/80 publications verify. Resume same4462215a1cc94d7f810a00546142bb5c
from20 origins, February2 01Z/phase0 for initial300s cooperative segment. Configuration,
7.75GiB/20GiB policy and all guards unchanged. No claim TD23 resolved from preflight.
Evidence phase06c-continuation-v2; driver retains exact segment manifest.


Initial300s segment safely paused February2 12Z/phase7:32/672 origins,128 jobs/75744
predictions,12 added in305.2316 runner seconds (25.436s/origin). Native631726080,
minimum available7037992960, spill0/cache7/8; resource alert verified resolved. DB586977280,
WALpeak8520192; all prior immutable identities preserved by runner. Forecast-only remaining
640 origins~16279s, excludes full-window monitoring overhead. Conservative measured growth
plus full805306368 monitoring/469762048 WAL allowance and2x=7455274325 <90% cap7489349222.
Frozen projection7276722508 retained; no ceiling change. Continue same run for3600s,
remeasure actual daily/full-window overhead and storage, no concurrent heavy work. TD23
environmental headroom is currently mitigated, not resolved by a short segment/software fix.

### Final bounded-correction verification

Standalone scientific327 passed150.70s/93.08% combined statement+branch coverage.
Full combined513 passed237.42s, one existing TD18 warning. Statement6875/7328=93.82%,
branch1928/2248=85.77%, combined8803/9576=91.93%; unchanged90% combined gate. All126
operational cases are included (collection confirms126/186 backend cases; no needless
second full operational execution). Focused12 tests pass13.12s. Ruff lint/format272
files, OpenAPI generated-bindings check, documentation/whitespace checks pass. No API,
frontend, scientific source or dependency/lock change; reuse accepted unaffected27
frontend units/10 browsers/TypeScript/build/lock evidence rather than claim fresh runs.

No experiment retry followed the new resource failure. Both TD23 memory and v5 storage
admission block continuation. Forecast-only/sustained warm-up estimate for541 remaining
origins is18305.95s (~5.09h) at33.8373s/completed origin; excludes unmeasured supported
full-window/finalization/drain cost and is not current execution admission. Crossing
populations in the latest h1 warm-up each have926/30245, with separate support identities;
raw/final pinball, macro/cohort/zone diagnostics remain in descriptive-monitoring.json/DB.
No observed statistical false-alert rate or missed-detection effectiveness can be inferred.

The scoped final inventory measures4,309,565,085 Phase06 bytes/free67,516,715,008;
subsequent small sealing additions excluded, no cleanup. Source/code/test correction is
limited to limits.py and two operational test modules. No full-month, remaining real
scenario, Checkpoint C or M06.10 completion claim. Owner resource-policy review is
required before any ceiling increase; none was made. Same R02 resumable checkpoint is
February6 16Z/phase0,131 origins/524 jobs; no worker/server/browser/observer remains.


### Prospective resource-constrained M06.9 protocol

Explicit owner overnight authority permits a bounded methodological amendment and its
execution. Protocol030/ADR030 select14 scored days plus19 auxiliary R02 origins to meet
first eligible-window finalization without changing birth config, clock/forecast schedule,
outcome deadlines or thresholds. Original28-day/full-seven-day requirements are explicitly
deferred, not silently claimed complete. Shared12h h1/h3+U01 real control/fault matrix and
minimal conditional2.5GiB fault caps are fixed before execution. Original R02 cap7.75GiB,
aggregate20GiB and all memory limits stay. No heavy revised execution before local commit.


### Bounded runtime preparation before revised heavy execution

Added persisted scope validation, explicit conservative continuation admission and
hard-stop finalization leaving original phase3 pending. Per-run config/policy remains
immutable; actual allocation plus remaining populations/allowances is checked in addition
to the component projection, including aggregate/free-space admission. Parking is limited
to completed bounded boundaries with no unfinished job. Versioned new-case event policies
bind amended fault parameters without changing legacy event/config definitions.
Targeted28 passed12.75s; parking4 passed1.65s; native operational145 passed61.44s. Ruff280
files pass. Initial restricted TestClient security test stalled; only verified owned test
PID18372 stopped, fixture retained; native identical test passed1.59s. No product defect
inferred or sandbox/global setting changed. First synthetic fixture tried to move a clock
backwards; corrected by creating a fresh fixture, preserving the invariant. Source
scientific code/locks/publications unchanged; no revised real execution yet.

### Resource-constrained execution: initial durable segment

After amendment commit bd8b443 and runtime commit 8b5b3b4, same R02 resumed from131
origins. Profiled attempt b7e70f078234485caf9ff6f460adfb46 ran23:08:07–23:13:33Z
on2026-12-04, adding7 origins to138; runner252.4458s, total326.0092s including setup,
profiling and settlement. Paused normally February6 22Z/phase7, not a resource stop.
Native peak895778816/minimum available5420806144 bytes, spill0/cache7of8;
settled DB963985408/WAL0, sampled WAL9307112. Original131 prediction/job/snapshot,
configuration and policy digests remain exact. Explicit healthy resume resolved resource
recurrence2 through the normal lifecycle; history retained, no manual alert erasure.

Three traced quiescent origins show about235.6→241MB Python traced allocations, with
~305.6MB traced peak. Disabling tracing is followed by lower working set; limited sample
does not establish unbounded retention or assign external memory pressure to FlowCast.
No speculative memory correction was made. Conservative bounded component projection
5953720124, observed-allocation projection6369510592 bytes, each includes2x and retains
all original monthly source/jobs/monitoring/evaluation/WAL allowances. Original7.75GiB
cap and20GiB aggregate unchanged. Following untraced3600s segment remains in progress;
these measurements do not establish primary/M06.9 completion or TD23 resolution.
Evidence: data/processed/phase06c-resource-constrained-v1/attempts and prefix proofs.

### Sustained bounded R02 checkpoint and regression

Untraced attempt adbe9bbb58954ec5a4904a85018666bc completed December5 00:17:01Z,
138→236 origins in3678.3264 runner seconds/3712.6779 total,37.53394s per origin including
daily monitoring. Paused normally February11 00Z/phase7. Retained558612 predictions,
944 jobs,238541 applied deliveries,122204 monitoring revisions; DB1353973760/WAL0 bytes.
Native peak1861275648/minimum available4488372224, spill0/cache7of8. No memory correction
or guard relaxation. TD23 mitigated in these segments, not resolved. All original131
fields/332 protected files/55of55 ledger and B71/other immutable evidence verify, with
authorized R02/log/docs progression separately listed. All944 job hashes and representative
original snapshots reconstruct exactly read-only after later arrivals.

E9/E10/E11 eligible windows remain provisional; first full finalization awaits C16.
108 feature/36 prediction episodes open under frozen persistence, no error/coverage
episode; both historical resource episodes resolved normally. Signals do not establish
model failure or a calibrated false-positive rate. Full numerical records retained.
Current bounded2x projection6504189704 passes7489349222 threshold;119 remaining origins
project4466.54s at measured throughput, not a completion estimate for unmeasured faults.

Scientific327 passed162.90s/93.08%. Combined532 passed238.81s, existing TD18 warning;
statement7048/7505=93.91%, branch1991/2314=86.04%, combined92.06%, unchanged90% gate.
Operational145 passed61.44s and are included in the combined suite. OpenAPI/Ruff284/
70 Markdown links/whitespace/parsed accepted-lock consistency pass. No frontend or
shared wire change; accepted frontend evidence reused. One focused implementation review,
not M06.10, corrected verifier/diagnostic labels before affected use. No accepted
scientific algorithm changed. R02 bounded primary and revised faults still incomplete.

### Managed sequential experiment supervisor

Added a fixed Windows operator supervisor around the approved individual runners, with
append-only fsynced progress, awaited child PIDs/exit codes/logs, no automatic resource
retry, and refusal to repeat an existing C12. It can wait for the already managed primary
segment, continue the same R02, verify its publication before parking, then execute C12
and each separate protocol030 fault with required comparisons. F06 exit73 resumes only
its original physical run. Failed/partial gates stop downstream admission. Planning uses
remaining supervisor wall time and measured C12 cost; original scientific periods/caps
are unchanged. Invalid wall-window/opaque-identity CLI checks reject before execution;
Ruff passes. Actual matrix execution/acceptance is still pending, not inferred from CLI
tests. The late-outcome verifier explicitly checks that all three >24h releases remain
history-ineligible while preserving their distinct outcome deadlines.

An initial read-only activation assertion incorrectly treated feature and P/E/U reference
activation as equal. Corrected against the frozen specification: F-full activates January1
05Z, January P/E/U February2 05Z. Runtime protocol/reference identities were already
correct; pre-activation P/E/U records are reference_not_active, all first supported
families occur at E9. No methodology/runtime-reference change or accepted artifact failure.
Exact evidence is in reference-activation-verification.json. No M06.10 work.

Compact final metric export now retains pooled/macro summaries and both distinct U01
crossing populations, while full per-zone evidence stays in SQLite. Read-only accepted
small-run check exports80 point summaries/four uncertainty summaries, no estimator call.
Invariant cases compare numeric metrics within accepted1e-6 tolerances, disclose exact
equality and require exact B05 own metrics. B05's frozen calendar_mean is history-independent,
so all B05 scientific rows are checked exactly even after data faults; changed ML/U01
rows remain descriptive rather than wrongly forced equal. No metric/reference/threshold
calculation changed. Protocol030 wording clarifies the already distinct F-full and
January P/E/U activation dates. Actual fault comparisons remain pending.

### Resource pause at308 and protected partial evidence

Same R02 attempted normal segment1160ffde307a4e9183e939530c6a952f at08:50:00Z December5,
adding72 origins in2975.001916 runner seconds/3017.620288 driver seconds. Available-memory
minimum2119958528 triggered the unchanged guard; native peak1802506240/spill0. Completed
current evaluation and paused February14 01Z/phase0 at308 origins/1232 jobs/729036 predictions.
DB1642622976/WAL0, sampled WAL15664272. Scope355 still requires47 origins; first full E9
window is not finalized. Six eligible windows E9–14 are provisional. All revised faults
remain unstarted; the awaited supervisor stopped on the resource gate without retry or
downstream admission. Open resource recurrence147 retains parent2/history; no manual reset.

Actual system-commit increase3057197056 versus worker-private470138880 at retained
snapshots does not establish sole FlowCast causation or a leak. Process enumeration in
the tool is restricted. First observed2s crossing to cooperative safe pause332.33s is a
limitation, not a hard latency promise. Post-exit available4.57GB/commit14.22GB did not
improve pre-segment5.78GB/12.98GB; no conditional additional resume was attempted.

Lightweight read-only follow-up: all1232 publication hashes, foreign keys, original131
fields, complete308-prefix seal and first/latest snapshot reconstruction pass. The latter
uses no estimator, native peak199168000 bytes.332 protected identities/55of55 ledger and
accepted immutable B/C/continuation members remain valid. Full regression already passed;
later changes are operator verification/supervision, not the tested package/test trees.
Current bounded2x6609905992 remains below7489349222; storage is not the stop cause.
[Report031](research/031-phase06-resource-constrained-continuation-results.md) records all
25 requested outcomes. TD23 remains unresolved; M06.9/Checkpoint C partial, no M06.10.

Final lightweight checks: Ruff lint/format286 Python files, actual OpenAPI contract drift,
86 local Markdown links and whitespace pass. Production scientific/backend and test Git
trees remain identical to8b5b3b4, the implementation exercised by full327/532 regressions;
later operator-only paths and their unexecuted real fault sequence are disclosed. Quiescent
all-root Phase06 inventory5212417435 bytes/free66604744704 at09:56:52Z excludes its own
output/later seal additions explicitly. No file deletion. Final evidence/source commit
identities and post-report preservation are sealed separately without rewriting older
manifests. No heavy retry, competing run or M06.10 was started after the guard crossing.

### Owner-freed memory and bounded retry authorization

Owner explicitly requests another attempt after freeing memory. Starting685ed779 clean,
main/origin c308 unchanged. Read-only4s preflight minimum6541692928 available/maximum
12907515904 committed, total16435761152/commit limit32541888512, free66603995136;
ownership available, same R02 paused308/WAL0. All96 sealed members and complete308
field seal verify before any advancement;332 protected/original131 checks also pass.
This is the permitted measured improvement, not a guard relaxation or software-fix claim.
Launch a managed300s same-run continuation; any repeated memory guard failure stops
heavy execution. No new source/code/dependency, fit, threshold/reference/period change.
Earlier308 report/seal remain historical; new proofs are in the retry-v1 evidence root.

Before supervised handoff, added a narrow resource-history gate: normal completion or
host_shutdown cannot override a recorded breach/minimum below3GiB; planned crashes use
their durable pre-exit measurements. Missing measurements fail closed. Five synthetic
tests pass0.09s, including exact threshold, completed-with-breach and healthy crash cases.
This changes orchestration admission only, not a memory algorithm, forecasting method,
resource ceiling or source data. Full final applicable regression follows execution.


### Initial bounded retry succeeded - 2026-12-05

Attempt0c23e8b10d5445bfa859800b15719144 completed308 to316 normally at12:27:06Z:
290.821303 runner seconds/333.598048 driver seconds, native peak630554624, minimum
available4714647552, DB1666310144/WAL0, spill0/cache7/8. Clock February14 08Z/phase7.
Verified healthy resume resolved resource episode147 without erasing its history.
Supervisor2abd5b06 then attempted further same-run continuation. This short success
did not resolve TD23 or establish full bounded protocol completion.

### Renewed system-memory crossing at332; no further heavy work - 2026-12-05

Awaited matrix2abd5b06e9a840ea9f48d9b25a71edf8 launched same-R02 attempt
ec451c19b3bf4544992aa344693ffb06 at12:27:24.943766Z, ended12:43:44.817235Z. Added16
origins in924.758830 durable runner seconds/979.824474 driver seconds. Native peak
1655197696, budget minimum available3031994368 (<3221225472), spill0/cache7/8.
Two-second observer minimum3061657600, maximum system commit17888649216; first observed
crossing to safe segment end332.142761s. Cooperative boundary completion is not a hard
latency guarantee. No attribution of all system pressure or demonstrated software leak.
Supervisor stopped before C12/fault admission; per recurrence rule no further heavy retry.

R02 paused February15 01Z/phase0,332/355 bounded (4 primary+19 auxiliary left),332/672
original.785844 predictions/1328 completed jobs and hashes/263789 accepted deliveries;
767697 matched/18147 pending outcomes. Seven E9-15 windows provisional, zero final full
windows.148 episodes/2023 transitions; old147 resolved by healthy resume,148 open parent147.
DB1738878976, WALpeak10580192/terminal0. Updated twofold bounded projection6645223944
fits7489349222 threshold; unchanged7.75GiB/20GiB ceilings. TD23 unresolved, not cured by
initial short success. Complete308 raw-field prefix and332 current prefix seals pass;
all1328 publications/FK checks and332 protected files/55 ledger verify. Old96-member
manifest remains immutable, source/docs/DB/log progression classified separately.

Supervisor safeguard bc2c333 adds5 meaningful tests, fresh targeted final5/0.11s pass.
Fresh full537/coverage not run after this operator correction under heavy-stop rule;
unaffected prior scientific327/combined532 (92.0562% combined statement+branch) and
frontend evidence reused. No M06.9 acceptance, M06.10, push/merge or cleanup.
[Report032](research/032-phase06-memory-retry-results.md) and retry-v1 evidence preserve
actual progress, negative resource result and all13 unstarted real cases.

Lightweight closing Ruff lint/288-file format and actual OpenAPI drift passed; final
local-link/scope/whitespace checks are retained in retry-v1. Production/scientific/frontend
and lock scope unchanged. Read-only host lock available; R02 reservation retained;
awaited child/supervisor exited1, no downstream child/server/browser. Closing available
5352734720, commit13473763328/free66435465216; recovery is not another retry authorization.
All-Phase06 inventory before output/final seal5312387968 logical bytes; no deletion.

Final post-commit diff exposed a Windows default-codepage conversion in three reporting
documents. Restored their original UTF-8 content from bc2c333 and reapplied only intended
status additions using explicit UTF-8. A separate corrective local commit preserves
history. No accepted scientific/operational artifact or protected identity was affected.


### Revised protocol completion assignment preflight - 2026-12-05

Owner authorized same-run332-origin recovery, bounded segments, exact13-case matrix and
fresh full regression. Clean08bc3fe/main c308 verified. Initial4s native minimum available
5659029504, maximum commit13283069952 of32541888512, physical total16435761152, free
66434625536. Lock free/R02 reserved;332 snapshots/1328 jobs/785844 predictions, DB1738878976,
WAL0. All45 sealed members/current332 raw-field prefix and332 protected artifacts/original
131 prefix/quick_check verify; ledger55 remains intact. Read-only storage helper initially
used incorrect RunConfig import, corrected to actual Configuration without database writes;
projection6645223944 below7489349222. Use300s bounded workers with shutdown measurements;
no guard/concurrency/cap or protocol amendment. New ignored evidence completion-v1.


### First bounded continuation checkpoint - 2026-12-05

Same R02 advanced332 to342/355, paused February15 10Z/phase7 by planned host_shutdown.
Attempt0bf72b2a70dd4e70ae8a2ee7c8207d0d added10 origins in287.742695 runner seconds/
344.418088 driver seconds. Native628891648/minimum available5307822080, spill0/cache7/8;
DB1768087552/WALpeak15779632/terminal0. No guard event; resource148 resolved by verified
healthy resume, full history retained. Post-worker4s minimum available5998628864; shutdown
coincided with restored headroom, not proof of sole causation/permanent TD23 resolution.
All1368 publications and original332-prefix fields/FKs verify. Updated twofold admission
6638143576 fits unchanged7489349222 threshold.13 bounded origins remain; start another
300s managed segment after fresh admission. Latest outcome association count807147 has
2367 newest predictions not yet associated until the next normal match phase; no discard.
Seven full windows still provisional; no derived-primary or M06.9 completion claim.


### Second planned segment and resource-aware verification interval - 2026-12-05

Attempta50904b14d9443bfa08c29c1fe159e4c advanced342 to351/355, paused February15 19Z/phase7
by planned host_shutdown, no guard.286.124325 runner seconds/327.582965 driver seconds;
native629940224/minimum available4065087488, spill0/cache7/8, DB1795235840, WAL10613152/
terminal0. All1404 publications and accepted332-prefix fields/FKs verify. Post-shutdown
4s minimum4149784576 (3.86GiB), much less than preferred6GiB; current2x projection
6633492384 still fits.4 auxiliary origins remain, then C16 proper finalization.
Use this interval for required fresh scientific regression before rechecking heavy
finalization admission; no idle retries or memory/cap changes. Observed shutdown
headroom improved strongly after first segment but only slightly after second; this
does not demonstrate permanent TD23 resolution or sole process causation.


### Fresh scientific gate and reduced system headroom - 2026-12-05

Fresh standalone scientific327 passed130.11s, coverage93.08189655% combined statement+
branch (3369/3550 statements,950/1090 branches), unchanged90% gate. Existing direct
scientific environment, unique ignored fixture/cache/coverage destinations; no fitting
experiment or accepted-publication regeneration. Ruff288/OpenAPI and40 shared lock
versions/12 direct requirements/frontend lock-manifest checks pass; accepted unchanged
frontend27 unit/10 browser/TypeScript/build evidence remains applicable.

After suite exit,3s native minimum available3340120064 (3.11GiB), maximum commit
15737892864/free66360180736. This is only118894592 bytes above3GiB, insufficient
headroom for the remaining worker/finalization's previously measured peak. No new
experiment admitted, no actual runtime guard event invented. Same R02 remains351/355
February15 19Z/phase7 with4 origins/finalization remaining. Combined537 and operational
150 gates are pending where resource conditions permit. Owner asked asynchronously
to prepare a memory window while lightweight integrity/documentation continues.
Neither planned segment failed, no unexpected-guard extra recovery allowance consumed.
TD23 remains unresolved shared pressure, not a software fix; no resource-limit change.


Owner-prepared resource window verified at completion-v1/owner-memory-window-check-01.json:
4s minimum available7163006976 (6.67GiB), maximum commit11478351872, free66359689216.
This materially restores comfortable headroom. Resume same351-origin R02 for final4
auxiliary origins and exact C16 finalization with existing300s cooperative operator;
no guard/cap/protocol change and no unexpected-guard retry allowance consumed.


### Bounded primary reached and verified - 2026-12-05

Third planned worker3b244fd80aea49c2be1d6c0ee99becb7 completed final4 origins and exact
C16 finalization:355/355 bounded, original355/672 (317 deferred), Paused February16
00Z/phase3/reason bounded_scope_complete. No original-month completion or new E16
statistical opportunity.233.030001 runner seconds/266.022529 driver seconds, native
1622085632/minimum available5665968128, spill0/cache7/8; DB1819197440, WAL13764952/
terminal0.1420 jobs/840285 predictions;270101 applied deliveries,824505 matched and
15780 pending outcomes.203582 monitoring rows/22 evaluation revisions/148 episodes/
2168 transitions. No guard event or extra recovery.

Windowed publication verifies all1420 hashes, representative original snapshots and
seven eligible daily windows E9-15; E9 final at C16, E10-15 provisional. Accepted332
raw-field prefix remains exact. Supplemental exact primary336 accounting:793208
matched/2104 pending out of795312; auxiliary19:31297 matched/13676 pending out of44973.
No matched outcome violates release availability or seven-day deadline. Current2x
projection6654139328 fits unchanged admission; post-worker4s min7172612096 available.
Publication retained at resource-constrained-v1/R02-P14-windowed-publication.json,
18,787,401 bytes; supplemental/prefix/resource proofs at completion-v1. This completes
the revised primary windowed evaluation, not M06.9: all13 real cases and remaining
current-source regression gates still pending. No M06.10 or resource-limit change.


### Fresh full regression gates complete; admit exact revised matrix - 2026-12-05

Current-source standalone scientific327 passed130.11s,3369/3550 statements94.9014%,
950/1090 branches87.1560%, combined93.08189655%. Combined537 passed179.03s:7046/7505
statements93.8841%,1989/2314 branches85.9551%, combined92.01548019%, above unchanged90%.
Dedicated operational150 passed46.61s (60 deselected); existing TD18 TestClient/httpx
deprecation warning retained, no dependency change. Full coverage JSONs/logs retained.
Ruff288/OpenAPI and40 shared lock versions/12 direct requirements pass; unchanged
frontend/shared HTTP contracts justify accepted27-unit/10-browser/TypeScript/build reuse.

Use existing managed matrix supervisor (maximum21600 wall seconds), exact frozen C12
then F01/F02/F03/F04/F06a/F06b/F06c/F06d/F08/F05/F07/F09c dependency order. Native
resource preflight is retained in matrix-resource-preflight.json; all case-specific
storage admissions remain mandatory. Supervisor verifies primary publication and parks
only its quiescent completed bound, preserving original paused R02 state/config/database.
No synthetic reruns, scope reduction or automatic fault retries. All case outcomes are
pending until actually executed/verified. No M06.9 completion or M06.10 yet.


### Bounded resource inventory correction and explicit C12 recovery - 2026-12-05

C12 actual initialization706.386883s; repeated resource inventories dominate drain
boundary overhead. Read-only quiescent comparison across all existing budget roots
returned identical5,938,089,745 bytes: prior9.055377s versus1.117979s with cached DirEntry
metadata. No stale aggregate cache, skipped root, changed threshold/cap, sampling change
or WAL/FULL weakening. Replace only resource size() enumeration internals; every check
still walks the live tree, excludes symlinks/junctions and counts logical bytes afresh.
This is a concrete bounded execution-cost correction, not a storage redesign or memory
algorithm fix. Existing prototyped real fixture also agreed exactly (0.529346s vs0.064313s).

Requested normal C12 pause with durable command phase06c-completion-planned-C12-inventory-
verification-pause. Worker exited0, supervisor stopped before F01 after observing
partial control; no resource breach or unexpected-guard recovery consumed. Same control
4480e1eaa8924dde8c98d2f719ee3bd5 paused February13 02Z/phase7 with12 origins/24 jobs/
15780 predictions/14728 matched/1052 outside-period outcomes, pending0, final window
still due February17 17Z. DB353464320/WAL0, native718958592/minimum available6338068480,
spill0/cache5/8; first attempt1583.807039 driver seconds/868.077386 runner seconds.
No shortening or omitted drain. Seal560153 raw rows across10 tables before correction,
including all observations, predictions, snapshots and existing window/monitor revisions.

Existing supervisor gains explicit --resume-control for the same planned-paused exact
C12 config/policy only, retaining the already parked R02 reservation history. Reject
completed, resource-paused, mismatched config/policy controls; no replacement or hidden
retry. Existing safeguards still gate every attempt and all later cases keep frozen order.
Targeted24 tests pass9.98s, including real file/directory links, fresh growth/missing
root handling and recovery rejections. An initial import-order lint issue corrected;
Ruff4-file lint/format pass. Full required gates rerun sequentially before real recovery.


Full post-correction gates pass: standalone327/103.69s,3367/3550 statements94.8451%,
948/1090 branches86.9725%, combined92.99568966%; combined547/177.01s,7050/7513
statements93.8373%,1990/2318 branches85.8499%, combined91.95402299%, unchanged90% gate.
Operational160/46.68s (60 deselected); existing TD18 warning only. Ruff290-file format
and lint/actual OpenAPI pass. Earlier547-minus10 and327 gates remain retained historical
measurements; no coverage tuning or test weakening. Native file/directory link tests pass
without skips. Current-source read-only inventories match every retained budget root
exactly. Resource preflight C12-corrected-recovery-preflight.json confirms admission.

Resume same paused4480e1eaa8924dde8c98d2f719ee3bd5 via explicit supervisor flag, complete
unchanged February17 17Z drain/finalization, verify its560153-row preserved prefix and
exact control comparisons, then frozen remaining12 faults. No replacement control, new
period, resource increase, unexpected-guard retry or M06.10. Initial old supervisor
remains honestly stopped at planned partial state; new identity/attempts retained.


### Matching C12 completed and exact primary comparison - 2026-12-05

Native supervisor55ed5e3904fe46658806602da9f3cfda resumed same4480e1eaa8924dde8c98d2f719ee3bd5
without reinitialization. C12 recovery completed February17 17Z/phase7 at the exact
seven-day drain deadline:12 origins/24 jobs/15780 prediction and outcome records;
14728 matched_on_time/1052 outside_period, pending0. All24 publications, original
snapshot reconstructions/causal cutoffs and15780 normalized scientific rows compare
exactly to R02 overlap (max difference0, B05 exact). Final window is explicitly
warmup_partial_window, zero alert episodes; no calibrated false-alert claim.

Recovery attempt2688957a4de44f4e90dc500396b22830 used193.865651 driver/185.739704 runner
seconds, native531853312/minimum available6651473920, spill0/cache1of8, DB359469056/
WALpeak4161232/terminal0. Earlier full forecast attempt remains retained; verification
14.13s and supervisor recovery+comparison215.156s. Planned offline verification pause
is not computation. Old560153-row prefix verification remains an explicit closing gate.

One prior corrected supervisor child exited before Python startup with Windows status
3221225480 (0xC0000008 invalid handle), empty log/no new attempt or run mutation. Normal
per-command native execution through tool approval succeeded; no global sandbox/settings
change, guard relaxation or blind repeat. Failure context and both supervisor logs kept.
Frozen F01 started only after C12 passed. Remaining12 faults are not yet completed.


### F01 duplicate invariance verified - 2026-12-05

F01 run94752d86dcc349c0999ea2c8d6d03913 completed all12 origins/24 jobs and exact
February17 17Z drain.179892 applied sources and325 identical duplicates (deterministic
10% selection probability; observed325/3156 ordinary sources),14728 matched/1052
outside-period outcomes. All15780 normalized scientific rows agree with C12 exactly
(max0); normalized outcomes and pooled/macro point/U01 metrics exact, B05 own metrics
exact.24 publications and original snapshot/causal cutoff checks pass. DB362233856.
Full corrected-case supervisor wall596.781s including verification, not an extrapolation.
F02 starts only after this gate; remaining11 faults incomplete. No forecast/metric
rounding, threshold tuning, changed period or new dataset. M06.9/Checkpoint C partial.


### Arrival-aware and outage cases verified - 2026-12-05

F02 run6e0fe7bba1bc4231b7edccf06e808294:78 source-order inversions,1294 matched_late/
13434 on-time/1052 outside-period outcomes, pending0.7101 required pre-fault/B05 rows
exact (max0);8480 post-fault other-model rows changed, availability changes0, largest
point change306.225951859.24 publications/original snapshots/causal cutoffs verify,
DB362270720; supervisor wall984.484s. Delivery alert opens at February10 08Z and stays
open: the bounded run supplies no later pair of eligible healthy deadline cohorts.
Late truth does not erase the old condition. No statistical effectiveness claim.

F03 run17ba5b2309744737860f5427f0fe7e20:12098 matched/2630 missing_final/1052 outside,
179366 applied sources.9468 required rows exact/B05 exact,6192 post-fault changes;
largest point change82.281618287, availability changes0. All-zone dropped observations
remain NaN/unavailable in reconstructed snapshots. U01 all-finite crossing210/3156
versus available-target133/2630, distinct support identities. Delivery alert first11Z,
resolved14Z after two healthy new cohorts; lost observations were not restored.
DB358629376, wall565.781s including verification.

F04 run0e1f2171454141f6960f17a0e94fa9b8:14683 matched/45 missing_final/1052 outside;
11046 required pre-fault/B05 rows exact,3633 post-fault changes, largest point change
68.329255207, availability changes0. Selected-zone missingness remains explicit.
Delivery warning at13Z escalates by frozen persistence, resolved17Z; DB359391232.
All cases preserve12 origins/24 publications/15780 rows, exact prescribed drain and
short-window warm-up status. Data faults can change ML predictions without changing
finite-publication availability; missing truth is never scored as zero.

C12,F01-F04 now verified; eight cases remain (four F06 crashes,F08,F05,F07,F09c).
Snapshot/publication/comparison JSONs and five-case progress summary retained. No
threshold/reference change, M06.9 completion or M06.10 review.


## Four owned crash boundaries verified - 2026-12-05

F06a/b/c/d each exited73 at its exact first-boundary injection, then recovered the same
physical run once. Every completed run has12 snapshots,24 completed jobs,15780 unique
prediction records,24 verified publication hashes and14728 on-time/1052 outside-period
outcomes. All normalized scientific values, outcome associations and pooled/macro
point/U01 metrics equal C12 with maximum difference0. No visible duplicate publication.
F06c retains one interrupted real computing attempt plus24 completed attempts; the lost
calculation was recomputed from its original snapshot, not fabricated. F06d preserves
the publication committed before exit. Parent case wall seconds including verification:
563.860/600.015/578.797/574.640. F06b pre-exit WAL359132192 plus DB326230016 remains
within its accepted envelope. These are deliberate contract failures, not unexpected
resource breaches. No extra memory-guard recovery consumed. All resource series and
same-ID proofs retained in the existing v1 root; nine-case summary in completion-v1.
F08 running, F05/F07/F09c unstarted. Final closing integrity checks still pending;
M06.9/Checkpoint C incomplete, no M06.10. No dependency/scientific methodology changes.


## Desktop-update interruption and same-F08 recovery - 2026-12-05

The desktop update interrupted native supervisor55ed5e3904fe46658806602da9f3cfda
and initial F08 worker after the last retained16:27:24Z sample. Nine cases were already
verified. No surviving FlowCast process was observed with native process diagnostics;
OS lock free and index still reserved the same F08. Exact old exit time/final100ms
extrema are unavailable; original running-attempt metadata and censored2s telemetry
remain untouched, not relabelled completed or resource-failed. No observed resource
crossing is asserted beyond the recorded samples.

At19:44:42Z five-sample preflight minimum5385744384 bytes available, free62312304640,
DB353861632/WAL98146672; read-only quick_check passes. Same F08 has12 snapshots,
24 jobs/15780 rows, source clock1771124400000000/phase0. Sealed all existing rows across
10 tables before normal recovery. The existing accepted driver resumed the same run
without regenerating forecasts. Required drain completed; F08 verification passed19:49:53Z:
263 typed ML03h3 failed rows and15517 unaffected scientific rows exact to C12, maximum0.
The real inference alert resolved after healthy jobs. Tail supervisor is managed/awaited,
uses only existing drivers and fixed cases F08 recovery,F05,F07,F09c. No new protocol,
orchestration architecture, cap increase or completed-case rerun. Raw progress in existing
v1/matrix-tail-desktop-update-v1.jsonl, helper/logs in completion-checks. F05 now running;
F07/F09c unstarted, M06.9/Checkpoint C still incomplete pending these and closing gates.


## Eleven revised cases verified - 2026-12-05

F08 same-ID desktop-update recovery completed and verified, retaining263 typed ML03h3
failure rows and15517 unaffected rows exact to C12. F05 completed17min17s wall time
including comparison:179890 applied/1 quarantined_conflict/3 rejected_invalid deliveries;
14718 matched/10 missing_final/1052 outside_period outcomes.12624 required scientific
rows exact,1116 post-fault rows legitimately changed, maximum point change61.6141157497.
Quality alert13Z to resolved15Z; invalid values never replaced truth. Peak native RSS
693370880; no observed resource guard. F07 admitted at5334306816 available/free62043922432;
initializing, F09c unstarted. Eleven-case summary retained. Closing integrity checks and
these two cases remain necessary; M06.9/Checkpoint C still incomplete, no M06.10.


## All13 revised executions verified; closing evidence corrections - 2026-12-05

F07 completed1194.515s including control verification; incumbent won, initialized loser
Stopped0 origins, native host lock refused the competing process; all15780 normalized
scientific/outcome/pooled-macro metric comparisons exact to C12. F09c completed1088.922s:
all3 late source events excluded from history;6 matched-late/3 beyond-deadline-unscored,
14719 on-time/1052 outside-period associations.7101 required rows exact,4737 legitimate
post-fault changes. Both sequential supervisors exited; no remaining revised experiment.
Closing helper first over-assumed24 successful F08 jobs (actual intended23+1 failed),
then required NULL index pointer although accepted activation permits replacing a
terminal completed pointer. All scientific/integrity/prefix assertions passed before
that final index assertion. Both helper source/failure records retained; no runtime or
index modification and no experimental rerun. Corrected coherent read-only closing
proof rerunning. Final seal/docs pending; no M06.9/Checkpoint C completion claimed yet.


## Revised M06.9 engineering completion - 2026-12-05

The revised protocol030 engineering criteria are satisfied: same R02 reached355/355
bounded origins and proper C16/E9 finalization; all13 separate control/fault cases completed
and verified. Original R02 stays parked Paused355/672;317 original origins/full-prefix
drain and original seven-day matrix remain deferred under the accepted amendment.
Seven selected windows: E9 final, E10-15 provisional/right-censored, not whole-prefix
final forecasting evidence. All1420 primary and24 hashes/case verify, original332/C12/F08
prefixes exact. No observed unexpected resource guard this assignment; desktop-update
interruption recovered same F08 without rerunning its forecasts. Limits unchanged.
Fresh current-source327 scientific/547 combined/160 operational gates pass; combined
91.95402299% (93.83734860% statements,85.84987058% branches), unchanged90% gate.
All332 protected identities/accepted seals and55/55 training ledger verify. No training,
dependencies, scientific methodology/reference/threshold/model, cleanup, push/merge or
hosted CI change. TD23 mitigated for this bounded workload through prepared headroom and
fresh workers; residual environmental constraint remains, no permanent memory-fix claim.
Checkpoint C ready for owner review; M06.10 not started and requires owner authorization.

| C12 | `4480e1eaa8924dde8c98d2f719ee3bd5` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F01 | `94752d86dcc349c0999ea2c8d6d03913` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F02 | `6e0fe7bba1bc4231b7edccf06e808294` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F03 | `17ba5b2309744737860f5427f0fe7e20` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F04 | `0e1f2171454141f6960f17a0e94fa9b8` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F06a | `c32479ac554b458b9b2f2dfebdcc00c2` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F06b | `5045b032d8f64efeb8b19e69e3072376` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F06c | `2fe672ac7193489e89b2e0ac4c8ebd3b` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F06d | `4538cb79e269428d8d3aa549aec50e0c` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F08 | `ae46ca34fc0c4c09831cc97c46667d51` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F05 | `080b1fc61c65489b8d3fa733ae4c003b` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F07 | `0692b770f9de49b99cd642264e6c6276` | Completed/verified12 origins,24 jobs,15780 records; final drain |
| F09c | `da2508e16dcc4d15a5cb9f01a74bc1a7` | Completed/verified12 origins,24 jobs,15780 records; final drain |

Full resource/negative/support results and local commit sequence: report033. No independent review or formal phase closure.


## 2026-12-07 — Phase 07 Checkpoint C integration

Owner accepted B/M07.2–6 and authorized additive API/dashboard plus conditionally admitted
final research. Implemented M07.7 and M07.8 using existing scientific policies, strict
lossless contracts, shared operational/decision admission, native cancellation ownership,
completed-only bounded retrieval and fifth offline dashboard. Actual browser rendering
at all four required sizes exposed a prelude/evaluation partition join bug; corrected it
with a dedicated test and second actual run requiring all seven physical metrics. Narrow
navigation overflow and the cancellation test's controlled-worker ordering were corrected.
Retained initial failures. Two explicit real browser computations consumed8 specialized,
6 baseline, zero MILP/LP; vectors and exact objectives match B. Compression pilot retains
all1176 vectors/evaluation/ledgers in1,389,435 versus20,222,907 bytes. Measured repeated
per-zone identity hashing was hoisted once/vector with identical rows; no algorithm change.
First full combined regression663 passed/92.54%; final current-source gates and execution
freeze follow in the C research report. No dependencies, scientific inputs, training, cleanup,
R02 continuation, push/merge or M07.10. See [report041](research/041-phase07-checkpoint-c-integration.md).


## 2026-12-07 — Frozen final decision research admission

Verified implementation commit248a63c9b81eb3527a342134f4804858da1002f8. Prepared immutable
freeze SHA cb02ef3157336f5e63aefbdcf3d03af345814ef899fbec95c25c5eacafa6fa82,
recorded before outcome evaluation in [report042](research/042-phase07-final-execution-freeze.md).
Fresh preparation minimum available5,803,307,008 bytes, native peak60,977,152, no breach;
free disk60,277,899,264 bytes. Twofold separate retained projection527,578,209 bytes fits1GiB;
projected guard charge13,971.256820266424s fits14,400s with accepted future margin.
Activation remains subject to fresh admission in the bounded worker; no final result claimed.


## 2026-12-07 — Checkpoint C stopped on fixed secondary verification

Committed freeze8b9f23c was activated unchanged. The first worker stopped on P06 D00
January10 midnight local secondary MILP status1 at5s, no incumbent (wrapper5.1079283s).
No retry, new LP, method/limit increase or subsequent final allocation. New research
865 specialized/651 baseline/37 primary/37 secondary; cumulative215/215/430 MILP and96
historical LP. Retained9 daily parts/216 epochs/1512 physical vectors plus4 cached unscored.
Independent exact reconstruction verifies1516 vectors and SQL outcome metrics1512 vectors.
Partial findings: proportional beats exact in realized J under B05/ML03; q90 below q50;
ML03 beats B05 under both methods. No full-quarter, sensitivity, q10 or H01 conclusion.
Conservative guard charge1152.591702s; no resource guard breach; blocker is mandatory
secondary verification. Protected durable artifacts/55-ledger/historical seals remain exact;
normal SQLite close removed empty index WAL/transient SHM, explicitly disclosed.
Final667 regression tests/92.5312% merged coverage,37 frontend/14 browser and all applicable
format/contracts pass. Retained initial test/check failures and all optimizer evidence.
Checkpoint C incomplete; M07.7–8 implemented/verified, M07.9 blocked; no M07.10.
See [report043](research/043-phase07-checkpoint-c-results.md) for all36 disposition items.

## 2026-12-08 — Targeted research continuation amendment

Owner accepts M07.7/M07.8; M07.9 remains incomplete. Starting clean84b5a53; verified all232
original C members/freeze and nine partitions unchanged. Exact budget shortfall1 secondary
was escalated under owner section5; explicit approval raises cumulative ceilings to798/799/
1597, zero new LP. Prepared controller ae347ba with read-only parent caches and byte-identical
partition inheritance into fresh v2 results, preserving the original sealed ledger/cache files.
Ten mocked controls pass; retained667/92.53% app/science evidence is not redundantly rerun.
Supplemental15s-secondary/2s-primary amendment SHA
e2cb3efdea2e71e13f99ae3415f292cef1d5a78fc32c90457fbd7078241542c0 is recorded before
retry. Revised projected guard13,598.63855917s/14,400, twofold retained463,728,760 bytes/1GiB;
fresh minimum available6,557,368,320, native peak56,614,912, no breach. Exact primary cache
reuse required; failed5s history preserved. No new solver/LP/allocation at amendment boundary.
See [report044](research/044-phase07-checkpoint-c-continuation.md). M07.10 remains excluded.


## 2026-12-08 — Continuation stopped on a different secondary reference failure

P06 authorized15s retry passed exact F/A/numerical/feasibility checks (native4.8401298s,
wrapper5.0311759s), zero primary rerun. No causal timing claim from limit increase. Resume
retains38 D00 daily parts/912 epochs,6384 outcome vectors plus7 unscored cached vectors;
all6391 vectors independently checked. Original C232 members/nine parts remain exact.
New123 primary/124 secondary,2787 specialized/2088 baseline; cumulative338/339/677 MILP,
96 historical LP; no new LP. Fixed P08/q90 target2026-02-08T05Z secondary reported status2
infeasible after valid primary. This was not a timeout. No further solve admitted. Canonical
witness is feasible, primary-lock residual9.09e-13 meets existing1e-7; no formulation/tolerance/
presolve change executed. Recovered3 unpublished completed cases from cache without native
calls, giving159 complete fixed cases, one blocked and460 untouched. New recovery would
need owner approval plus exactly1 additional secondary/total beyond current798/799/1597.
Guard2324.1582605s; no resource breach. External supervisor shim-RSS mistake disclosed;
inner native guards remained correct, fixed-tree sampling passed32MiB probe. Source-provenance
limitation retained. Planned clean-checkout pause was not executed: native failure stopped
worker4 first. Fresh10 controls pass; reuse accepted667/92.53%,37 frontend/14 browser.
Fresh protected pass44.748s preserves A/B/C/Phase06, locks/catalog and55-ledger. C incomplete;
no M07.10, cleanup or external Git action. [Report044](research/044-phase07-checkpoint-c-continuation.md).


## 2026-12-08 — P08 inspection stops the conditional retry

Owner approved one P08 secondary with presolve=false/15s and cumulative798/800/1598,
primary cached/2s unchanged. Verified clean48ce263, all305 continuation members and original
freeze/timeout amendment. Pre-retry actual-matrix replay used cached primary and forbidden
solver entry points: no native call. Independent full matrix/bounds/constraint check and
supporting-price certificate prove raw primary.fun lock443/2^52 below the submitted model's
integer cost floor. Canonical witness is scientific/base feasible and numerically within
1e-7, but no exact integer solution satisfies that equality. Owner Section3 concrete-defect
stop applies; presolve retry withheld. Bounded160-case arithmetic assessment:85 below-floor,
64 above,11 inconclusive;84 below-floor latest secondary statuses were numerical0. Prior
classifications/seals preserved; no result rewritten. Fresh10 pure arithmetic controls pass
0.32s, zero production allocation or solver calls. TD25 records confirmed reference construction
issue and required owner protocol disposition. Guard charge2344.0256946s including diagnostic
wall/reserve; counters remain338 primary/339 secondary/677 total,96 historical LP;55/55 fits.
New immutable recovery disposition9ac7c64ab6545155aed80f9a87d729411b69324e775d81afdfbf74cc33f2f02b
records approved-but-not-activated settings. [Report045](research/045-phase07-p08-objective-lock-inspection.md).
No science/application source fix, methodology change, cleanup, push/merge or M07.10.


## 2026-12-09 — Development-agent handoff, workspace verification and documentation correction

The owner onboards a new primary implementation agent and authorizes documentation
corrections plus development-environment readiness verification; no research execution.
Both registered worktrees were inspected non-destructively. The authoritative
implementation workspace is the original E:/github_projects/flowcast checkout on
development/phase-07: it holds the ignored datasets, evidence roots, locked
environments and node_modules. The T3 review worktree is a bare tracked checkout
without those artifacts and cannot verify evidence or resume research. No other
agent was active; no python/node process, backend server or simulation was
running, and the host lock is unheld.

The previous workflow's completed but uncommitted P08 pre-retry inspection was
found in the working tree and preserved verbatim in its own commit7b44768 after
its recorded checks were reviewed. It confirms TD25: the strict primary-objective
equality in numerical reference verification is unattainable in exact arithmetic,
443/2^52 below the certified integer cost floor of the submitted binary64 model,
so the owner-authorized P08 presolve-disabled retry was correctly withheld under
owner Section3. Approved ceilings798 primary/800 secondary/1598 total remain
unspent at338/339/677 actual MILPs and96 historical LPs; the withheld-recovery
disposition SHA 9ac7c64ab6545155aed80f9a87d729411b69324e775d81afdfbf74cc33f2f02b
and its owner authorization record verify.

This handoff then corrected agent instructions: AGENTS.md now records the authority
hierarchy, authoritative-workspace and worktree coordination rules, the three
locked environments, validation commands, resource safeguards and ignored-artifact
requirements without weakening any existing rule; README current-status statements
are reconciled with accepted phases00-06 and the actual Phase07 state; this log
records its append-newest ordering convention; the roadmap Phase07 row reflects
accepted M07.1-M07.8, incomplete M07.9 under TD25 and unauthorized M07.10.

Fresh verification used existing mechanisms: direct identity hashing confirms the
original freeze cb02ef3157336f5e63aefbdcf3d03af345814ef899fbec95c25c5eacafa6fa82,
timeout amendment e2cb3efdea2e71e13f99ae3415f292cef1d5a78fc32c90457fbd7078241542c0,
Checkpoint C manifest 34dc3f46b46dde415c9fbe213c2e4f57af292d3cc10e97f2dd1948577cecfc87/232
members, continuation manifest ab3636aa27cfe04d42a3ac528c52072d330740f9ff3198d59fa1a69a3ce72e06/305
members and the55/55 training ledger 293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d.
Documentation link/arithmetic/whitespace checks pass with a fresh output in
data/processed/phase07-handoff-v1/. The final post-commit protected identity
verification closes this handoff in that evidence root. No solver, training,
research, cleanup, push or merge occurred; the working tree and index are left
clean. M07.9/C remains incomplete under TD25 pending owner protocol disposition;
the P08 recovery stays withheld; M07.10 and Phase08 remain unauthorized.


## 2026-12-09 — TD25 correction investigation and proposal

Owner accepts the handoff, suspends the approved P08 presolve-disabled retry and
authorizes a bounded TD25 investigation, correction proposal and prospective
validation plan; no implementation, native MILP/LP call, research continuation,
training, cleanup, push or merge. Started clean9a4f885; main/origin-main unchanged
at1fcde7b. Required reading covered the accepted optimization/evaluation
specifications, plan, ADRs032-034, reports039-045, verification.py,
optimization.py, contracts/settings, the research and continuation scripts,
existing reference tests and retained solver evidence.

The mechanism is confirmed from the implementation: the secondary reference MILP
locks cost==primary.fun (verification.py line179); primary.fun is a binary64 image
of a certified exact integer floor that generally exceeds53 significand bits, so
the equality is exactly unattainable whenever rounding lands below the floor. The
achievable submitted cost set is the interval[F_floor,U_max]; the P08 lock lies
443/2^52 below the floor. A fresh read-only reconstruction from the captured NPZ
re-verified the exact certificate (floor-18607404160008330821/2^52, lock
-2271411640626017/2^39, price68454714336031539/2^56,791 rows exactly satisfied)
with zero solver entry points, recorded in
data/processed/phase07c-td25-protocol-v1/td25-reconstruction.json.

Impact classification (data/processed/phase07c-td25-protocol-v1/impact-assessment.json):
specialized allocation, exact proofs, enumeration, LP bounds, completed Checkpoint C
allocations/metrics and application computation are unaffected; primary and secondary
reference results carry explicit numerical qualifications (85 below-floor boundaries,
84 tolerance-absorbed status0, one blocked P08,11 certificate-inconclusive); no
accepted milestone is reopened and no affected claim is silently grandfathered.

Alternatives A(exact-boundary equality),C(new exact adjustment certificate),
D(weighted single objective) and E(integer-scaled coefficients) were assessed and
rejected or deferred with reasons; no universal positive objective gap is claimed.
The recommended correction is a narrow verification-layer change: one-sided lock at
the certified canonical cost, mandatory exact supporting-price certificate, demoted
primary.fun consistency role and exact artifact/falsification post-verification, with
an honest verified/inconclusive contract. Proposed validation:16 bounded cases,
8 new primary+16 new secondary MILPs, zero LP, revised ceilings806/816/1622; optional
95-case historical upgrade is a separate owner decision. The protocol amendment is
prepared but not activated (proposed-verification-protocol-amendment.json).

Resource projection: validation~125s plus certificate overhead~44s over620 cases
fits the conditional cumulative13153.6427775s/14400 allowance with unchanged guards.
The withheld-recovery evidence root phase07c-p08-recovery-v1 is sealed after this
report's commit; the activated execution freeze is untouched. TD25 remains open
pending owner disposition; the suspended P08 invocation stays unspent; M07.9/C
remains incomplete; no M07.10 or Phase08. See
[report046](research/046-phase07-td25-reference-protocol-correction.md).


## 2026-12-10 — TD25 implementation, protocol amendment and overnight validation boundary

Owner accepts the TD25 correction and authorizes autonomous overnight execution:
implement the one-sided primary-preservation protocol, validate it, recover the
blocked P08 case, resume and complete the frozen M07.9 workload, reconstruct
metrics and leave Checkpoint C ready for owner acceptance. Started clean
7a8f14d; main/origin-main remain1fcde7b.

The correction is implemented exactly as approved: verification.py replaces the
unattainable cost==primary.fun equality with a one-sided lock at the smallest
binary64 value not below the canonical allocation's exact submitted cost,
promotes the solver-free supporting-price certificate into the reference layer
with explicit certified/inconclusive semantics, demotes primary.fun to
numerical-consistency evidence, and classifies secondary outcomes as verified,
counterexample, numerical artifact or unresolved. The runner and continuation
controllers carry the corrected contract with a new reference-native-v2
secondary cache domain (primaries stay reusable under v1), the owner-approved
secondary limit15s and counterexample/artifact gates. Canonical scientific
objectives, the specialized algorithm, scenarios and evaluation are unchanged;
no weighted formulation, epsilon relaxation or integer-scaled objective was
introduced. Commits b5fa802 (protocol implementation, 17 new synthetic exact and
mocked controls,102 decision tests passing) and6ab81ee (overnight controller
with amendment, validation, admission and supervised segments,7 further
controls,109 decision tests passing).

The immutable protocol amendment is published before any corrected-protocol
native invocation: SHA-256
7985c22546e03de76feaab68f382f4b2829741e9eaf026e233f99fe6e743075c at corrected
source commit6ab81ee, superseding the frozen pins of verification.py and
run_decision_research.py, recording ceilings806 primary/816 secondary/1622
total with historical338/339/677 consumed and96 LP unchanged, validation
limits8 primary/16 secondary, research limits460/461 secondary plus14688
specialized/14301 baseline, the superseded presolve-disabled P08 retry
disposition and a measured remaining projection of6432.2s guard
(cumulative8776.2s of14400). Historical evidence keeps the report046
qualifications; the optional95-case historical native upgrade is not executed.

The first amendment publication7985c225 bound a controller whose validation
lookup misread the cached decision record shape; the defect was corrected and
committed before any activation or native call. A revision publication
a72f7a4bfc9a8a3bd44c876d295c2e6c6359a3c261da6e8f6203e1b62bda1f74 at commit
f3622a8 supersedes the unactivated first publication, preserves it untouched
and records the same ceilings, identities and measured projection.

Next at that boundary: the approved sixteen-case native validation matrix
(fixed blocked P08 case, three below-floor cases including the recovered P06,
two above-floor, two certificate-inconclusive and eight synthetic
exact-arithmetic cases with enumeration cross-checks), all historical
primaries reused from cache. No M07.9 continuation, M07.10, Phase08, training,
cleanup, push or merge.

## 2026-12-10 — Corrected-protocol native validation and section18 stop

The approved sixteen-case validation matrix began native execution after the
amendment identity was committed. Thirteen native MILPs were consumed, every
one status0, within limits and without any guard breach (peak RSS197193728,
minimum available7252361216, cumulative guard charge2351.3142s including the
historical carry). The previously blocked P08 case3dbc130d is recovered and
verified under the corrected protocol with its cached primary reused
(secondary0.395s, certified floor, exact F and minimum-adjustment equality);
the recovered P06 case and four further representative historical cases
verify end-to-end with certified floors and exact reconstructions.

The matrix stopped incomplete under the assignment's section18 rule at
certificate-inconclusive historical case54ffb976: its corrected secondary
returned a lower-cost-point allocation with canonical-equal adjustment that is
exactly primary-suboptimal, so exact post-verification classified a numerical
artifact and verification is inconclusive. Its historical equality-era status0
is thereby demonstrated to have been a tolerance artifact, confirming the
report046 class5 qualification; expectations were not modified after observing
the result, no retry was executed, and the second inconclusive historical case
plus the eight synthetic controls remain unexecuted. A disclosed driver
defect consumed six fresh historical primaries that should have been reused
from the original Checkpoint C cache root (all status0, counted, never reset;
the layering now includes both prior roots, commit fbe1f95); actual cumulative
native execution is344 primary/346 secondary/690 total MILPs with96 LPs
against ceilings806/816/1622.

The frozen M07.9 research was correctly not admitted: the section18 gate is
unsatisfied, so resource admission, the supervisor pause on a real worker,
research continuation, metric reconstruction and final publication remain
unexecuted, and the restart boundary is preserved exactly (912 D00 epochs,
159 qualified complete cases,460 untouched,313 incomplete jobs,1247 unscored
hours). An offline disposition record reconstructs all executed cases from
retained cached evidence with zero native calls. The artifact-inconclusive
disposition, matrix completion and the amended research acceptance contract
require owner decisions; TD25 remains open with the implementation defect
corrected. See
[report047](research/047-phase07-corrected-protocol-validation-disposition.md)
and data/processed/phase07c-overnight-v1/. No M07.10, Phase08, training,
cleanup, push or merge.


## 2026-12-10 — Revised reference dispositions and validation-matrix completion authorization

The owner accepts the overnight report, the TD25 correction, the corrected-protocol
P08 recovery, the honest artifact classification and the six permanently counted
defect-consumed primaries, and amends the validation gate prospectively: the
native reference solver is independent adversarial verification, not an
operational dependency, so correctly classified numerical artifacts, inconclusive
certificates, native timeouts, witnessed numerical infeasibility and numerical
adjustment mismatches are non-blocking honest dispositions; genuine exact
contradictions and implementation defects remain mandatory hard stops.

The controller applies the revised dispositions (commit2acbf48): a
case-disposition layer classifies every reference outcome as verified,
verified-secondary-primary-qualified, numerical-artifact inconclusive,
adjustment-mismatch inconclusive, native timeout, witnessed numerical
infeasibility or native failure, and blocks only genuine counterexamples with
preserved evidence. Twelve mocked controller controls cover each disposition,
the hard stop, budget exhaustion and dual-root cache reuse;114 decision tests
pass. The immutable disposition amendment is published before further native
execution: SHA-256
234f628e8678a73a952f94f967ae97a2a8c86d0c17aab0f177cb1253a8e0969d at commit
2acbf48, binding ceilings806/816/1622 with actual344/346/690 and96 LPs,
validation journal limits14/16 over the six/seven consumed, research limits
454 primary/461 secondary/14688 specialized/14301 baseline, and the owner
dispositions A-H unchanged in mathematical formulation, tolerances and solver
settings.

Mandatory workload reconciliation before execution: the remaining matrix needs
eight primary and nine secondary invocations and the remaining frozen research
needs460 primary and460 secondary, totaling468/469/937 against remaining
authorization462/470/932 — an exact shortfall of six primary and five total,
precisely the six permanently counted defect-consumed primaries. The shortfall
is reported before any further native execution; the budget is not increased;
execution proceeds only to the maximum authorized extent and the final research
publication will record any unexecuted cases as an explicitly incomplete
disposition at primary exhaustion. Projected cumulative guard8725.87s of14400.
Next: complete the remaining validation matrix from its exact stopped boundary,
then admit and resume the frozen research workload. No M07.10, Phase08,
training, cleanup, push or merge.


## 2026-12-10 — Revised-disposition validation completion and environmental research stop

The remaining validation matrix completed from its exact stopped boundary:
sixteen cases, **14 verified and 2 numerical-artifact-inconclusive, zero
counterexamples, zero classifier surprises**. The previously blocked P08 case
remains recovered-verified with its cached primary reused, the second
certificate-inconclusive historical case verified natively, and the designed
artifact-guard synthetic correctly classified its designed tolerance-admitted
point. Amendment234f628e bound the execution with the exact six-primary
shortfall reported before any further native call.

Research admission passed on measured bases (carried guard8982.27s, projected
cumulative13368.96s of14400, conservative retained519.7MB). Four
execution-control defect classes were diagnosed and corrected autonomously
with full disclosure: the launcher environment split, publication-configuration
ordering, the guard-delegation defect that published the first research run's
new reference rows as unresolved (that publication, phase07-final-v3, is
superseded and retained as negative evidence; its scientific allocations and
evaluations remain valid cached evidence), and cache layering/naming that
re-executed the P08 secondary once. A fully delegating guard view, four-root
layered caches and the validation cache naming are corrected and unit
controlled;117 decision tests pass.

The successor republish worker was terminated correctly by the external guard
at0.24GiB available memory under a concurrent3.4GiB game session — TD23
environmental pressure in its documented form. The launcher now admits workers
only above the three-gigabyte floor; per the mandatory admission rule, heavy
execution stops with the boundary durable and resumable at the next segment
number. Cumulative actual is352 primary/359 secondary/711 total MILPs with96
LPs against ceilings806/816/1622, leaving454/457/911 for the460 untouched
research cases (six-primary shortfall as reconciled, the P08 repeat and three
boundary secondaries disclosed and counted). See
[report048](research/048-phase07-revised-dispositions-execution.md) and
data/processed/phase07c-final-execution-v1/. No M07.10, Phase08, training,
cleanup, push or merge.


## 2026-12-10 — Final resumption budget reconciliation and activation

The owner accepts the continuation report, retains the superseded
phase07-final-v3 publication as negative execution evidence with its valid
cached scientific allocations and evaluations reusable, and authorizes
continuous completion of M07.9 under revised cumulative ceilings
**812 primary/819 secondary/1631 total with96 LPs**. Environmental admission
recovers: the concurrent game session is closed, available memory is
3.53GiB above the unchanged floor, no competing workers remain.

An independent read-only reconciliation from the persistent ledgers and caches
(budget-reconciliation.json, zero native calls) confirms: actual cumulative
352/359/711 with96 LPs;160 attempted fixed cases with primary evidence;460
untouched reference cases; remaining authorization exactly460 primary and460
secondary — an **exact fit with zero surplus**, so no invocation can be
consumed unnecessarily. Reusable layered caches hold34,410 allocation and
7,372 evaluation entries across the three prior output roots.

The immutable budget amendment revision is published before any further native
execution: SHA-256
88f312e77816cf297ba6b703f9180705b4e6cea33c856f915371f461b4d5d16f at commit
fca606d, superseding the unactivated first publication bff6d8e9 (preserved
with its conservative stale projection disclosed), binding the revised
ceilings, successor journal limits460 primary/460 secondary/970 specialized
after predecessor consumption, unchanged formulation, tolerances, time limits
and the3GiB environmental floor, with a measured projection of cumulative
13066.28s of14400. Next: fresh admission and resumption at the next derived
segment number. No M07.10, Phase08, training, cleanup, push or merge.


## 2026-12-10 — Final resumption: complete Q1 primary evaluation and projection stop

Environmental admission passed (3.53GiB, game closed). Eight supervised
segments consumed314 primary and318 secondary MILPs with zero guard breaches,
completing the D00 group (93 partitions, the complete Q1 primary evaluation),
D01 and D02 and publishing3 D03 partitions; every scientific allocation and
evaluation was reused from the layered caches. Two further execution-control
defects were remediated with zero native waste (carry double-count, publication
identity instability across budget revisions).

The launcher stopped at the accepted projection of14,567.33s against the14,400
allowance — an exact167.33s shortfall dominated by the accepted independent
metric-reconstruction allowance; no limit was increased or projection refined
to force a fit. The completed work was then independently reconstructed: all
138 published partitions verified (exact feasibility, conservation, rational
objectives on20,503 decisions, SQL outcome cross-checks), charged to
11,413.18s of14,400.

**Complete-quarter primary results (D00, 2159 epochs, 11,059,964 exact
denominator): ML03 exceeds B05 under the exact algorithm by61,842 served and
56,841.7 realized J; proportional exceeds exact realized utility under both
forecast sources (B05 -72,714.6 J, ML03 -30,527.1 J), confirming the partial
negative finding on complete support; q50 exceeds q90 by82,598 served and
83,862.9 J.** Reference dispositions across the reconstructed partitions:
305 corrected-protocol verified,156 historical qualified,12
artifact-inconclusive,1 witnessed numerical infeasibility. Cumulative native
execution is666 primary/677 secondary/1343 total MILPs with96 LPs against
ceilings812/819/1631, leaving146 untouched cases (D03 remainder, D04-D07, S01,
H01) durably resumable pending an owner runtime disposition. See
[report049](research/049-phase07-final-resumption-complete-quarter.md). No
M07.10, Phase08, training, cleanup, push or merge.


## 2026-12-10 — Supplemental runtime ceiling amendment and invocation reconciliation

The owner accepts the partial Checkpoint C final-resumption report (complete
D00 primary Q1 evaluation, D01, D02, 3 D03 partitions, all 138 independently
reconstructed partitions and 20,503 rational objective reconstructions) and
prospectively authorizes a revised cumulative runtime ceiling of **15,300
seconds** (preserving the original 14,400-second limit, the 11,413.18s
recorded charge, the 14,567.33s projection and the 167.33s stop record
unchanged).

Per-journal reconciliation (`runtime-reconciliation.json`, zero native calls)
corrects a four-secondary double-count in the prior report: the four segment-20
boundary secondaries were already counted inside the successor journal's 318
secondaries. True cumulative execution is **666 primary / 673 secondary /
1,339 total MILPs with 96 LPs** against unchanged ceilings 812/819/1631,
leaving **146 primary / 146 secondary / 292 total** — an exact fit for the
146 untouched reference cases with zero surplus.

Controller and test updates pass Ruff lint/formatting and 120 decision tests
at commit `4bd189f`. The immutable supplemental runtime amendment is published
before heavy execution: SHA-256
`c17af0548ffb74e3b1dffa668fc8cdcb54cc798b7c308e3bf0fffaba450e59b4` in
`data/processed/phase07c-completion-v1/verification-protocol-runtime-amendment.json`,
binding the freeze (`cb02ef31...`), budget amendment (`88f312e7...`),
disposition amendment (`234f628e...`) and 264-member resumption seal
(`90f79034...`), and directing new execution evidence into
`data/processed/phase07c-completion-v1/`. Next: fresh environmental admission
and resumption from segment 33. No M07.10, Phase08, training, cleanup, push or
merge.


## 2026-12-10 — Final completion partial progress: D03 and D04 completed, segment 35 projection stop

Fresh environmental admission passed (`11,414.18s` carried charge,
`14,968.41s < 15,300s`, `4.507 GiB` available). Two supervised segments (33
and 34, exit `0`, zero guard breaches, minimum available `4.22 GiB`)
consumed `12` primary and `12` secondary MILPs, completing **D03** (capacity
6,938, budget 1,734; 21/21 partitions) and **D04** (capacity 4,163, budget 0;
21/21 partitions) and publishing 3 of 21 **D05** partitions (`180/351` total
partitions published).

Segment 35 stopped at `launcher-admission-block-035.json` when the unchanged
`measured_projection` reached **15,360.11s >= 15,300s** (actual cumulative
guard charge `11,833.54s`). Under the accepted projection formula, `metric_remaining`
(`2,024.10s`) and the `600s` reserve remain static rather than decrementing as
partitions are reconstructed, while each segment's ~208s of DuckDB/Parquet I/O
adds directly to `charged_seconds` without a corresponding reduction in
`nested`. Per the owner rule prohibiting projection refinement merely to force
admission, `measured_projection` was left unchanged and heavy execution stopped
at the durable boundary.

Independent exact metric reconstruction (`verify-completion-metrics.py`, zero
solver calls) verified all 138 previously reconstructed partition hashes
without repetition and reconstructed the 42 newly published partitions (`180`
total, `25,533` exact rational objective reconstructions, journal now at
`11,929.00s` of `15,300s`). In **D01** (capacity 2,775), exact optimization
exceeds proportional in realized utility under ML03 (`+2,204.3 J`) while
proportional remains higher under B05 (`-3,188.8 J`); in **D02** (5,550) and
**D03** (6,938), ML03 beats B05 (`+31,078.0 J` and `+31,641.4 J`) and
proportional beats exact under both sources; in **D04** (budget 0), all
policies produce zero differences (`0 served / 0 J`). Reference dispositions
across all 180 reconstructed partitions: `317` corrected-protocol verified,
`156` historical qualified, `12` numerical-artifact inconclusive, `1` witnessed
numerical infeasibility, `0` genuine counterexamples.

Cumulative native execution is **678 primary / 685 secondary / 1,363 total
MILPs with 96 LPs**, leaving **134 primary / 134 secondary / 268 total** for
the `134` untouched fixed cases (`D05` remainder, `D06`, `D07`, `S01`, `H01`).
Protected verification passes with zero failures, including the 264-member
resumption seal (`90f79034...`) and `55/55` training ledger. Remaining work is
blocked by the static admission-projection gate and requires owner direction
(e.g., an approved progress-adjusted projection or pre-segment projection waiver
preserving the hard `15,300s` runtime allowance). No M07.10, Phase 08, training,
cleanup, push or merge.


## 2026-12-10 — Progress-aware projection correction and honest admission stop

Per owner authorization (Option 1), `measured_projection` was investigated
and corrected at commit `2fa6050` (`122` decision tests and Ruff clean).

### Defect analysis and corrected formula

1. **Static reconstruction allowance:** The prior formula held
   `metric_remaining = 2,024.10s` fixed regardless of completed reconstruction.
   Measured reconstruction across all `180` verified partitions in `v4` is
   `485.53s` (`2.6974s/partition`), leaving `461.26s` for the `171` remaining
   unreconstructed partitions (down from `608.25s` at segment 35 for `213`).
2. **Omitted publication & DuckDB I/O:** Completed segments `25`–`34` show
   `1,753.21s` of pure non-solver publication/DuckDB I/O across `3,331`
   newly published forecast epochs (`0.52633s/epoch`), while `v3` `H01`-only
   segments (`16`–`18`) show `596.16s` across `1,628` epochs (`0.36619s/epoch`).
   Unfinished I/O is `1,021.08s` (`1,940` forecast epochs in `D05`–`S01`) +
   `790.61s` (`2,159` `H01` epochs) = `1,811.69s`.
3. **Nested journal billing:** `Journal` sums both enclosing `segment` wall
   duration and inner `milp_primary`/`milp_secondary`/`specialized` calls, so
   with pure I/O separated, remaining inner calls (`197.13s`) count `2x`
   (`394.26s`).
4. **Preserved reserve and margin:** The `600s` reserve and `1.25x` admission
   multiplier remain unchanged; zero remaining work produces `0.0s`
   workload-dependent cost (`750.0s` reserve).

### Old vs corrected projections and amendment

- **Segment 35 (`11,833.54s` charged, `213` unreconstructed):** old
  `15,360.11s` vs corrected `16,101.29s` (`+801.29s` over `15,300s`).
- **Current boundary (`11,929.00s` charged, `171` unreconstructed):**
  corrected `16,013.00s` (`+713.00s` over `15,300s`). Reconstruction of the `42`
  newly published partitions lowered the cumulative projection by `88.29s`.
- **Immutable projection amendment:** SHA-256
  `c2a3c5a3a661c06918a723eb3c08183427260e5af42dc72a8913ef46553a181b` in
  `data/processed/phase07c-completion-v1/verification-protocol-projection-amendment.json`.

Fresh admission (`--admit`) under the unchanged `15,300s` ceiling and `600s` /
`1.25x` margin honestly blocks at `16,013.00s >= 15,300s` (`713.00s`
projected shortfall) and is preserved without tuning the estimator. Remaining
groups (`D05` remainder, `D06`, `D07`, `S01`, `H01`; `171` partitions, `134`
fixed reference cases matching `134/134` remaining MILPs) await owner
disposition on the runtime ceiling (`15,300s`) vs admission margin.


## 2026-12-10 — Final 18,000-second runtime ceiling amendment and activation

The owner accepts the progress-aware projection correction (`123` decision
tests and Ruff clean at commit `b805216`) and prospectively authorizes a
revised cumulative runtime ceiling of **18,000 seconds (5 hours)**, preserving
all prior seals, `14,400s`/`15,300s` stop and admission-block records, the
`600s` reserve, `1.25x` multiplier, `11,929.00s` charge, and unchanged
invocation ceilings `812/819/1,631` (`134/134/268` remaining for the `134`
untouched fixed reference cases).

Immutable supplemental runtime amendment revision 1 is published at commit
`b805216`: SHA-256
`8d12ddde538cfb0eb459eb085976e44d4de1c31cee3063da9a574bd819180801` in
`data/processed/phase07c-completion-v1/verification-protocol-runtime-amendment-revision-1.json`,
binding the freeze (`cb02ef31...`), budget amendment (`88f312e7...`),
projection amendment (`c2a3c5a3...`), previous runtime amendment
(`c17af054...`), 264-member resumption seal (`90f79034...`), and
`admission-blocked-02.json`. Next: fresh admission and uninterrupted resumption
from segment 35 through `D05`–`H01` and independent reconstruction.


## 2026-12-10 — Segment 35 TD23 environmental memory stop

Fresh admission under the `18,000s` runtime ceiling (`8d12ddde...`) passed at
`3.684 GiB` available RAM (`11,930.00s` carried, `16,014.00s` projected
cumulative). Segment 35 published 5 additional `D05` partitions (`185/351`
total, `8/21` `D05`; all 8 `D05` partitions verified intact) and consumed `2`
primary and `2` secondary MILPs (`680` primary / `687` secondary / `1,367`
total MILPs + `96` LPs; `132/132` remaining for `132` untouched fixed cases),
then was terminated cleanly by `external_worker_resource_guard` at `84.08s`
when host available memory dipped to `2.944 GiB` (`3,161,157,632` bytes <
`3.0 GiB` floor; worker tree peak RSS `395.3 MB`, concurrent host processes
including browsers/chat).

Current recorded charge in `v4/workload.jsonl` is `11,934.07s` (plus
`300s` unclosed-segment `interruption_reserve` applied automatically on next
journal open -> `12,234.07s`, projected cumulative `~16,194.52s < 18,000s`).
Host available memory remains near the floor (`3.11–3.33 GiB`), so heavy
execution is paused cleanly at the durable boundary pending TD23 host memory
headroom; resume from segment 36 once available RAM recovers comfortably
above `3.5+ GiB`.


## 2026-12-10 — Complete M07.9 research and Checkpoint C seal

Host memory recovered (`5.769 GiB` available); fresh admission passed
(`11,935.07s` carried, `15,895.52s < 18,000s`). Segment 36 exited in `11.56s`
with `FileExistsError` on the uncompleted `D05/day-20260203-00` staging
directory left by segment 35's guard termination; `cleanup_interrupted_partitions`
(`9643e4a`, `124` decision tests, `95.36%` branch coverage, Ruff clean)
cleared interrupted staging cleanly without consuming any native invocation.
Segments `37`–`44` then completed `D05`–`D07`, `S01`, and `H01` with zero guard
breaches (`minimum_available >= 5.26 GiB`, peak tree RSS `412.1 MB`), reaching
**351/351** partitions across all 10 frozen groups and **812 primary / 819
secondary / 1,631 total MILPs with 96 LPs** (`0/0` remaining).

Independent reconstruction (`verify-completion-metrics.py 3` and
`consolidate-final-metrics.py`, zero solver calls) verified all `138` prior
partition hashes without repetition and reconstructed all `213` remaining
partitions (`351` total, `35,380` exact rational objectives, final cumulative
charge **`13,941.07s` of `18,000s`**). Key completed findings:
- **Sensitivity (`D01`–`D07`):** `ML03` beats `B05` across every nonzero-budget
  scenario; proportional beats exact under `penalty = 0.0` (`D06`) and `0.1`
  (`D00`, `D02`, `D03`, `D05`), whereas exact beats proportional in realized
  utility under scarce capacity with `ML03` (`D01`: `+2,204.3 J`) and across
  both sources under high penalty (`D07`: `+78,945.5 J` B05, `+95,212.0 J` ML03).
- **`q10`/`q50`/`q90` (503-epoch support):** `q50` (`1,602,263.1 J`) > `q10`
  (`1,586,941.8 J`) > `q90` (`1,579,849.8 J`).
- **Hindsight (`H01`) & regret:** `7,087,468` served (`64.0822%`, `7,029,455.4 J`)
  on full support (`P03` lowest regret `230,865.6 J`); `115/115` fixed `H01`
  reference cases independently verified (`P03` lowest subset regret `15,402.9 J`).
- **620-case reference census:** `451` verified, `156` historical qualified,
  `12` artifact-inconclusive, `1` witnessed numerical infeasibility, `0` counterexamples.

Protected verification (`completion-protected.json`, zero failures), `124`
decision tests (`95.36%` coverage), Ruff, and documentation checks pass.
M07.9 and Checkpoint C are complete and sealed under
`data/processed/phase07c-completion-v1/completion-manifest.json`; see
[report050](research/050-phase07-checkpoint-c-completion.md). Ready for separate
owner-authorized M07.10 independent verification; no Phase 08, training,
cleanup, push or merge.


## 2026-12-10 — Checkpoint D remediation (H1, L1, L2) and M07.10 acceptance

Owner approved Checkpoint D Recommendation B (accept after narrowly scoped
material remediation), targeting H1, L1, and immediate L2 documentation updates,
followed by M07.10 acceptance, regression/hosted CI, `main` merge, conservative
cleanup, and closure manifest publication under strict scope freeze:
- **H1 (`phase07-final-v4/` publication paths):** Updated `Decisions.publications`
  in `apps/backend/src/flowcast_app/decision_service.py` from
  `data/processed/phase07-final-v1/` to `data/processed/phase07-final-v4/`. Added
  `test_default_final_publications_resolve_phase07_final_v4_and_handle_incomplete`
  in `apps/backend/tests/test_decision_api.py`. Verified all 12 experiments
  (`development`, `dst-control`, `final-D00`..`final-D07`, `final-S01`, `final-H01`;
  `35,380` final physical decisions) return HTTP 200 through the loopback
  FastAPI app and render on `/decisions` in headless Chromium with zero page or
  console errors (`final-D00`: 270 rows, `final-D01`: 268 rows, `final-H01`:
  264 rows).
- **L1 (Witnessed infeasibility timestamp):** Verified `D00/independent-metrics/`
  contains `day-20260315-00` `P08 2026-03-15T04:00:00+00:00` (`d041769f...`) as
  the sole status-2 case; corrected
  [report050](research/050-phase07-checkpoint-c-completion.md) from
  `2026-02-08T05Z` to `2026-03-15T04:00:00Z` without altering
  `phase07c-completion-v1/completion-manifest.json` (280 members, `490b9b7a...`).
- **L2 (Immediate status and application documentation):** Updated root
  [README](../README.md), [backend guide](../apps/backend/README.md),
  [roadmap](roadmap.md), [Phase 07 plan](plans/phase-07.md),
  [technical debt](technical-debt.md), and this log to remove active claims that
  TD25 still blocks Phase 07 and to document `/decisions` startup and retrieval.

Recorded in [remediation051](research/051-phase07-checkpoint-d-remediation.md).
Local full-gate verification passed before push: `451` scientific (`93.52%`
branch coverage), `257` backend, `708` combined (`92.52%` branch coverage),
Ruff (`350` files), offline lock checks, OpenAPI export, Prettier, `37` Vitest,
strict TypeScript/Vite build, `14` Playwright browser tests, and documentation
checks (`115` files, `658` links). Next: commit and push `development/phase-07`,
open the Phase 07 PR to `main`, verify hosted Windows/Ubuntu CI, merge, execute
conservative storage cleanup, and seal formal closure.


## 2026-12-10 — Formal M07.10 acceptance, PR #9 merge, cleanup, and Phase 07 closure

- **Commit & hosted CI integration:** Committed remediation at `4f3ddcd`, isolated
  controller tests from gitignored local seals/locks on hosted CI at `055b88f`,
  and mocked `disk_usage` in `tests/decision/test_resources.py` for GitHub
  Windows runners at `eb78d1e` (`development/phase-07` preserved at `eb78d1e`).
  Hosted PR #9 CI (`48639140574`) passed on Windows (`450 passed, 1 skipped`,
  `93.62%` / `707 passed, 1 skipped`, `92.52%`, `37` Vitest) and Ubuntu (`450`
  / `707`, `92.94%` / `92.15%`, `37` Vitest, `14` Playwright). PR #9 regularly
  merged into `main` at `0d38f33`; merged-main CI (`48641070315`) passed on both
  platforms (`92.40%` Windows, `92.17%` Ubuntu combined branch coverage).
- **Conservative cleanup & protected integrity:** Removed `99` clearly disposable
  Phase 07 temp/pytest/cache roots (`11,327` files, `101,508,391` logical bytes,
  `1,740` link-only pytest symlinks unlinked safely); skipped `6` synthetic
  `.git`-fixture roots and retained all scripts, environments, databases, and
  `data/processed/` byte-identically (`3,024,310,697` bytes). All `280/280`
  Checkpoint C, `264/264` resumption, `9` Phase 07 manifests, and `55/55` fit
  ledgers verified exact pre/post cleanup (`cleanup-record.json`).
- **Closure documentation:** Published
  [formal acceptance052](research/052-phase07-formal-acceptance.md), updated
  [roadmap](roadmap.md), [Phase 07 plan](plans/phase-07.md),
  [retention plan](plans/phase-07-storage-retention.md), and
  [technical debt](technical-debt.md); closure-record PR CI and final
  `completion-manifest.json` follow.


## 2026-12-11 — Phase 08 final completion and portfolio release (M08.1–M08.5)

Branched `development/phase-08` from synchronized clean `main` (`6ebc52f1e0f4f649abecdcfa177f2d21f5b442c3`), verified Phase 07 closure manifest `2afdc00f...` (`19` members) and `55/55` fit ledgers (`293c1177...`), and completed M08.1–M08.5 under scope freeze:
- **Tracked portable scripts (M08.3):** Copied and parameterized `scripts/verify_decision_metrics.py`, `scripts/consolidate_decision_metrics.py`, and `scripts/check_documentation.py` while keeping original sealed copies under `data/processed/phase07c-*/` byte-identical.
- **Portfolio captures & figures (M08.4/M08.5):** Captured 5 live Chromium screenshots of all dashboard views against the running loopback FastAPI backend + retained artifacts (`docs/assets/screenshots/01-explore.png`–`05-decision-allocation.png`, zero page/console errors) and retained 3 summary figures under `docs/assets/figures/`.
- **Documentation & closure records (M08.1–M08.5):** Authored public [README](../README.md), [architecture-and-methodology-guide.md](architecture-and-methodology-guide.md), [reproduction-guide.md](reproduction-guide.md), [portfolio-and-interview-guide.md](portfolio-and-interview-guide.md), [consolidated final report 053](research/053-flowcast-consolidated-final-report.md), and [Phase 08 plan](plans/phase-08.md); updated [roadmap](roadmap.md) and [technical debt](technical-debt.md) marking FlowCast complete without Phase 09.
