# Phase 07 Checkpoint B completion review and accepted budget exception

**Date:** 2026-12-07. **Disposition:** M07.2-M07.6 implementation and bounded technical
verification are complete for owner acceptance. The owner accepts the one-time retrospective
LP exception. TD24 no longer blocks B on that ground. This report does not constitute
owner acceptance of B, authority for Checkpoint C or activation of the final experiment freeze.
No additional real LP, primary MILP or secondary MILP was executed for this review.

The original [report039](039-phase07-checkpoint-b-verification.md), its 189-member seal and
all members are preserved byte-for-byte. Its incomplete-at-publication status is historical.
This supplement records the later owner disposition rather than rewriting that evidence.

## 1. Repository and evidence identities

Started clean on development/phase-07 at e12767350109743353c9167a724cfcfb0ad9fbb5.
Implementation commit aa7201c3cc4cb8c01e41ef4944bb72b3ee1707d9 is unchanged. The new
documentation commit and clean final status are recorded in the supplemental completion
manifest and delivered with this report. Main/local origin remain
1fcde7b3f70ad9dff40db1b39d60e884efcc00e8; no live remote retry, push, merge or hosted CI.

Original seal: data/processed/phase07b-verification-v1/completion-manifest.json,
189 members, SHA-256
`a19f1ce3b2577ed05786c532eeb526694a443b36f00b052bbbfa2ebae4ef3261`.
All 189 member hashes and sizes verified. The owner's attachment transcribes a 62-character
digest ending eb4ef3261; the actual 64-character digest matches the original delivered seal.
Neither manifest nor member bytes were changed to accommodate that transcription error.

Supplemental evidence: data/processed/phase07b-completion-review-v1/. It contains retained
evidence analysis, LP identity reconstruction, mock recovery tests, current protected checks,
storage accounting and an inactive prospective budget proposal. No historical file is replaced.

## 2. LP exception: case identities, invocations and cause

| Quantity | Count |
|---|---:|
| Original authorized LP invocation budget | 72 |
| Scheduled unique verification case identities | 72: 48 fixture IDs + 24 epoch/policy IDs |
| Original real development cases | 24: first six epochs x four inputs |
| Additional executions of those same 24 cases during recovery | 24 |
| Actual LP invocations | 96: 48 synthetic + 48 real |
| Historical overrun | 24, or 33.333...% of the original 72 |
| New LP allowance from the exception | 0 |

Case identities are scheduled fixture/epoch/policy keys; they do not assert that every
synthetic fixture defines a distinct mathematical problem. An invocation means an actual
solver call, including repetitions, failures and interrupted starts. These are not cache reads.

The interrupted first-day pilot accumulated its LP results in memory until partition
publication. A later secondary MILP timeout aborted that operation before publication.
Recovery reused retained MILP checks but its loop again invoked all first-six-hour LPs:
there was no durable per-case LP cache/admission limit on that path. This caused the 24
repetitions; the secondary timeout itself did not require rerunning those LPs.

Read-only reconstruction now matches all 24 recovered LP cache keys against the accepted
forecasts, reference and scenario. Original/resumed source snapshots have identical forecast
projection, LP matrix and LP solve/acceptance function syntax trees; package/lock identities
match. The LP settings remain HiGHS, two seconds, identical constraints and tolerances.
Changes between those snapshots add zone validation and the separately approved secondary
MILP amendment; they do not change these valid LP inputs or settings.

All 96 ledger calls completed, all 48 synthetic LP results and the 24 repeated real results
pass the upper-bound checks. The original 24 real calls passed their checks before the later
timeout, as shown by their completed ledger events and the original source's check inside
the charged call. However, the aborted run never published its in-memory detailed bound
list. **Exact original-versus-repeat bound equality cannot be independently established.**
No original numeric bounds are invented or reconstructed by a new solve. Both executions
support the same upper-bound conclusion, and this exception changes no exact objective,
minimum-adjustment conclusion, canonical allocation or evaluation result.

The owner accepts this historical exception once. The original budget remains 72; actual
history remains 96. This neither authorizes additional LPs nor changes later experiment budgets.

## 3. Targeted recovery controls

The corrected retained_lp path publishes successful bounds durably under an identity binding
forecast epoch/version/source/values/provenance/metadata and reference/budget/penalty.
Completed reads require a valid retained bound. The ledger appends and fsyncs a started event
before invocation; a new Ledger instance rereads it on recovery. Failed and interrupted
starts consume admission budget. The 24-real-call guard rejects admission before invoking
the LP wrapper. There is no automatic replenishment after failure or process recovery.

Fresh targeted verification: **17 passed in 7.51 seconds**. Fifteen supplemental controls
plus the existing cache and ledger controls use mocked solver results or bounded synthetic
objects. Native linprog/milp entry points are forbidden in the supplemental controls.
They cover durable recovery, changed values/epoch/source/provenance/reference/budget/
penalty/metadata/quantile identities, exceptions, interruption, invalid bounds, unfinished
starts, exhausted admission and a completed call without a published cache result.
A crash after a solver call but before cache publication does not fabricate completion
or free budget: a missing cache requires an otherwise admissible invocation, or stops.
Corrupt retained bounds are rejected by the existing cache test. No production code change
was needed. No complete regression suite was repeated for this documentation review.

## 4. Individual implementation dispositions

| Milestone | Implemented and verified behavior | Disposition |
|---|---|---|
| M07.2 | Frozen validated inputs, scenarios, saved-reference adapters and retained forecast SQL; provenance/version/time/zone gates | Technical criteria complete |
| M07.3 | Static P01, Hamilton P02/P03 and constrained transfers, conservation/budgets/ties/zero cases | Technical criteria complete |
| M07.4 | Exact specialized optimization, independent enumeration, sparse MILP/LP, numerical/exact distinctions and deterministic repetition | Technical criteria complete; numerical limits disclosed |
| M07.5 | P07/P08 q50/q90 and S01 q10 via rearranged complete quantile triples; crossing/clipping/missingness metadata | Technical criteria complete; final sensitivity remains unexecuted |
| M07.6 | Separate outcomes/H01, support/metrics, alias-aware lossless publication and recovery | Technical criteria complete; historical LP exception accepted |

Root scientific modules are separate from the catalog-only application adapter. No API,
dashboard, operational runner integration, forecasting fit or dependency change is included.

## 5. Exact algorithm and arithmetic

The implementation merges bounded recipient gain streams descending and donor loss streams
ascending, with zone-ID/depth ties. It takes only the exact strictly positive net-gain
prefix. Its correspondence to the accepted proof is the upper-bound/attainment construction:
the streams have non-increasing net marginals and the accepted prefix cannot use a zone on
both sides. This attains exact primary F with minimum actual adjustment; final allocation
feasibility and F/A are recomputed independently from x. Complexity is O(n+R log n)
comparisons/O(n) live storage, apart from rational bit cost. There is no epsilon objective.

Binary64 forecasts become exact binary rational Fractions, decimal scenario strings exact
decimal rationals. Capacity half-up rounding, Hamilton remainders/ties, R, F and A are exact.
Canonical comparison tolerance is zero. D00 original C=4050/R=1012/lambda=1/10; training-only
full-2025 preflight C=4163/R=1040. No Q1 outcome was inspected to select those values.

## 6. Enumeration and reference results, including negative evidence

The 48 prospectively fixed fixtures comprise 32 analytical/adversarial and 16 seed42 cases,
n<=4/C<=8. Direct exhaustive compositions, independent of production marginal streams,
match exact canonical F and minimum A in all 48. At most 165 capacity compositions per case.

Actual ledger totals are **178 primary and 178 secondary MILPs**, including one diagnostic
pair and every failed/repeated attempt. All primary native terminations are optimal;
176 secondary native terminations are optimal and two are original two-second timeouts.
Native optimality alone is not exact rational equality. No timeout or feasible incumbent
counts as verified optimality. The failed original repetition's first 14 per-case successes
retain ledger status/timing but lost their in-memory detailed result list; the full fresh
repetition provides structured comparisons. A universal 178-row exact-objective claim is
therefore not made.

Synthetic reference population: 96 stages, all independently feasible and numerically
agreeing, 94 exact objective equalities, 88 allocation identities. The two exact mismatches
are the deliberate sub-tolerance tiny-positive case, not alternative exact optima. Exhaustive
enumeration independently supplies its exact answer. Real completed fixed repetition:
16 cases plus 16 deliberate repeats, 64 stages; all 64 exact F/minimum-A equalities but
zero canonical-vector identities. The pilot's fixed reference checks also pass after the
authorized retries and recovery. Alternatives are never substituted for canonical vectors.
Among 32 fixed reference alternatives scored on the same development outcomes, 29 change
realized utility, with deltas -34 to +33. Planning equality does not imply realized equality.

Numerical independent tolerances remain integrality/constraint residual1e-7 and objective
1e-6+1e-9*abs(F). A worse exact secondary objective is not an equally optimal tie. Secondary
minimum-A verification uses a separate solve on the represented primary face and a valid
total adjustment upper bound from the independently checked primary incumbent. There is
no per-zone restriction or changed scientific objective.

| Original affected secondary | Revised primary seconds | Revised secondary seconds | Single authorized retry |
|---|---:|---:|---|
| P08 target 2025-11-03T11:00Z | 0.289694 | 1.922611 | Exact F/minimum A pass |
| P05 target 2025-11-04T03:00Z | 0.512185 | 2.999351 | Exact F/minimum A pass |

Primary remains two seconds; secondary alone is five seconds. No five-second timeout occurred.
The earlier incumbent-tightening diagnostic used another case; it is not misrepresented
as a retry of the original timed-out input. Original failures and all later calls remain.

## 7. Policies, causality, missingness and publication

Static P01 and constrained Hamilton P02/P03 pass hand examples, conservation, capacity,
budget, tie, zero and full-development controls. P04 and P06 are explicit logical aliases
of one physical vector/decision, verified in publications. U01 uses complete raw/clipped/
rearranged triples with crossing, availability and provenance retained in identity; q50/q90
were evaluated on development only, q10 has synthetic verification but no final experiment.

Forecast readers explicitly exclude actuals/target masks. Frozen model-version/h1/zone/time
and artifact identities are enforced; outcome objects enter only after immutable decisions
and target completion. Future-outcome mutation cannot change decisions. H01 is a separate
noncausal path with nontrivial synthetic regret/violation tests; no real final H01 run.
Autumn DST preserves 25 scheduled elapsed hours, scores 23 complete epochs, retains the
two ambiguous UTC outcomes as unavailable and never zero-fills them. Cross-year gates,
unavailable forecasts/targets and paired/complete support are verified.

Allocations are int64 Parquet and exact rational metadata lossless JSON. Exclusive reservations,
configuration identity, per-part completion markers, duplicate rejection, hash/readback,
interruption/restart and manifest-last publication pass. Reused partitions do not create
duplicate physical decisions. Independent DuckDB reconstruction passes 7,056 exact metric
aggregate checks over all 1,176 development decisions and checks geographical totals.

## 8. Measured development and resource pilot

First24h attempt stopped at the secondary timeout after62.620s. Revised recovery completed
in57.523s, all24 epochs scoreable, reusing16 completed prelude optimizer decisions. It did
not erase the first attempt. The other six daily workers took22.647,23.111,22.780,22.673,
23.986 and71.624s; the last includes full publication readback, not an isolated closure time.
All168 development hours are complete common support, 1,176 physical decisions/309,288
rows versus1,344 logical policy epochs. Denominator994,592 proxy requests, capacity680,400.

| Logical policy | Served proxy | Pooled coverage | Realized utility | Adjustment |
|---|---:|---:|---:|---:|
| P01 | 523795 | 0.526643086 | 523795.0 | 0 |
| P02 | 550623 | 0.553616961 | 539172.0 | 114510 |
| P03 | 552196 | 0.555198514 | 540965.3 | 112307 |
| P04/P06 | 541918 | 0.544864628 | 538950.9 | 29671 |
| P05 | 543939 | 0.546896617 | 540318.1 | 36209 |
| P07 | 541703 | 0.544648459 | 538697.5 | 30055 |
| P08 | 534604 | 0.537510859 | 531673.3 | 29307 |

Negative results remain: ML03 proportional beats ML03 exact by10,278 served proxies and
2,014.4 realized utility; B05 exact beats ML03 exact by1,367.2 utility; q90 trails q50.
No dates, scenarios, objectives or quantiles were tuned. No additional trips, latent demand,
physical fleet, demographic fairness or causal effect is established.

| Measured population | Median seconds | p95 seconds | Maximum seconds |
|---|---:|---:|---:|
| 881 real specialized calls, including repeats/diagnostic | 0.0056222 | 0.0250265 | 0.0482699 |
| 177 primary MILPs, excluding one separate diagnostic | 0.1759482 | 0.4927196 | 0.8089218 |
| 177 secondary MILPs, excluding one separate diagnostic | 0.2188763 | 1.6936746 | 2.9818274 |
| 48 real LP invocations, including recovery repetitions | 0.0104270 | 0.0149360 | 0.6211121 |

p95 is nearest-rank. Solver-wrapper ledger timings differ from ReferenceResult wall time
because validation/setup sit outside the native call; the retry table uses ReferenceResult.
The separate diagnostic primary/secondary times are0.263602/1.218303s. Actual specialized
total929 =48 synthetic+772 scheduled development/DST+16 planned repeats+93 incidental
recovery/repetition/diagnostic invocations. No calls are relabelled as cached reads.

Bounded optimizer pilots have maximum native worker peak236,937,216 bytes, minimum system
available6,343,766,016 bytes, no observed RAM/storage breach. Current-source scientific
regression native peak421,773,312/tree sampled516,124,672/minimum available6,315,442,176;
backend native peak790,253,568/tree sampled772,747,264/minimum available5,898,903,552 bytes.
Sampling may miss transients; tree RSS can double-count shared pages. TD23 remains unresolved.

Development output20,222,907 bytes; DST output2,652,528 bytes (175 decisions/46,025 rows).
Original B seal contains29,994,159 member bytes plus42,352 manifest bytes,30,036,511 total.
Review inventory measures30,246,315 retained Phase07 bytes and97,566,835 temporary bytes,
including earlier tests and failures; isolated data/tmp/phase07 spill is0 after closure.
These are point-in-time logical sizes before final small supplemental records, not continuous
spill/temp peak measurements. A continuous temporary peak series was not retained.
Exact named paths/sizes are in storage-and-admission.json; no deletion, net savings0.

## 9. Failed and interrupted attempts and regression reuse

Retain both original two-second secondary timeouts, their two failed outer optimizer
segments, the diagnostic, all repeats, retries, source snapshots and ledger events.
The initial combined and backend-only sandbox regressions hit their300s segment limits
with healthy sampled memory. Minimal Windows asyncio loop creation hangs inside that
sandbox and succeeds natively in0.254s, before app code. Only two owned diagnostic
processes were stopped. Native bounded backend verification then passed. No failure is
reclassified as successful, and no new full suite or actual solver call was run here.

Existing current-source scientific406/backend237 tests give643 total and92.5268187145%
combined statement+branch coverage (94.2451154529% statements/87.0468277946% branches),
unchanged90% gate. Science pytest140.49s/supervised141.846s; backend119.21s/121.621s.
Intermediate shard --cov-fail-under=0 values are not acceptance substitutes: original
coverage data are retained and combined under the unchanged gate. Scientific/production
code and dependencies remain unchanged, so these results remain applicable. The17 new
mock controls supplement, rather than replace or inflate, that643-test evidence population.

## 10. Prospective execution matrix and consumed budgets

Nothing in this section is activated. Unique scheduled mathematical-case identities,
planned repeats and actual calls must remain separate:

| Reference accounting | Primary | Secondary |
|---|---:|---:|
| Distinct scheduled case identities completed:48 fixtures+96 development slots | 144 | 144 slots |
| Prospectively planned repeated checks completed | 16 | 16 slots |
| Incidental attempts above those160 fixed slots | 18 | 18 |
| Actual historical invocations | 178 | 178 |
| Remaining under original780-primary/1560-total ceiling | 602 primary | 1204 total calls shared |
| Proposed remaining fixed calls | 620 | at most620 |
| Proposed cumulative total after fixed matrix | 798 | at most798 |

The historical144 count is scheduled identities, not a claim that all fixture mathematical
inputs differ. The18 incidental pairs comprise15 aborted-repeat pairs, one diagnostic
pair and two owner-authorized retry pairs. The fixed remaining620 comprise460 D00 final
cases+42 sensitivity D01-D07 point cases+3 S01 q10 cases+115 complete-outcome H01 cases.
Missing cases remain explicit and are never replaced with easier inputs.

**Proposed new prospective budgets:**620 primary, at most620 secondary, total at most1240
MILP calls, zero LP calls and zero unallocated retry calls. Combined with history this is
798 primary/at most1596 total,18 primary/36 total beyond the original cumulative envelope.
Owner approval is required; the accepted LP exception does not approve that increase.
Under the original cumulative envelope the full remaining matrix does not fit the call
budget. Preserve its cases and present this proposal rather than silently resetting usage.

The research matrix remains2,159 Q1 target epochs and503 fixed sensitivity epochs,
18,340 prospective specialized calls,35,380 physical policy epochs/9,304,940 physical rows.
Eight logical primary policies use seven physical decisions through P04/P06 aliasing.
Historical929 plus prospective18,340 gives19,269 actual/proposed specialized invocations.
No historical result is reused as a Q1 outcome. Dates, D00-D07, models, quantiles and
support rules remain fixed. Final freeze must bind exact source/configuration/reference
keys before execution; no new final LPs are needed.

## 11. Projected fit and remaining uncertainty

Measured prior optimizer segments399.6846505s include failed segments and repeats; nested
call durations must not be added again as elapsed wall time. The existing ledger guard
nevertheless charges them conservatively:520.2673159s, distinct from measured elapsed wall.
Carry that consumed counter forward, plus43.8016333s independent metric verification and
4.8302664s of this review's read-only identity reconstruction:568.8992156s known charge,
leaving13,831.1007844s under the unchanged14,400s cumulative allowance. The corresponding
known verification wall time is448.3165502s. Tests/documentation/integrity hashing are
separately recorded; they are not labelled optimizer research wall time.

The original retained projection estimates8,705.255 future research seconds, or11,281.253s
with25% future margin and optimizer segments alone. Including the two additional known
verification segments gives11,329.885s projected elapsed wall. To assess the conservative
guard counter too, add1,827.357s projected nested-call charges (all18,340 specialized calls
at measured real p95 scaled by4163/4050, plus620 primary/secondary p95 pairs). This deliberately
double-counts work already inside outer segments: with25% margin and known prior charge,
projected guard consumption is13,734.664s, below14,400s but with only665.336s remaining.
These are extrapolations from original-model development, not Q1 measurements, native-solver
worst-case guarantees or permission to restart the cumulative counter. Carry any further
actual research charge and stop before exhaustion.

Estimated new retained output/evidence675,515,708 bytes includes64MiB evidence reserve;
current retained plus projection705,762,023 bytes fits1GiB. Twofold remaining reserve is
conservatively1,351,031,417 bytes. Current retained+temporary+twofold remaining is about
1,478,844,567 bytes, below90% of3GiB (2,899,102,924.8 bytes). Reserving the full1GiB
temporary allowance instead of present temporary usage gives about2,455,019,556 bytes,
also below that aggregate threshold. Fresh free disk60,451,524,608 bytes exceeds30GiB.
All numbers are pre-final-small-record snapshots; remeasure before admission.

**Projected fit is conditional, not a completion guarantee.** The protocol/guard applies
the twofold margin to aggregate admission; retained and temporary each separately remain
capped at1GiB. If retained output itself doubles, it exceeds its separate1GiB ceiling even
though aggregate reserve fits. Stop before inadmissible next work, do not raise that cap.
Likewise p95 solver timings cannot guarantee all future cases finish within two/five seconds
or the four-hour total. Fresh headroom>=3GiB, RSS admission<4GiB/running<=6GiB, one worker,
300s segments,1GiB retained/1GiB temporary/3GiB aggregate and30/20GiB disk reserves remain.
A five-second secondary timeout, guard breach or exhausted budget is a blocker to report,
not an automatic retry or limit increase. The inactive proposal can fit the measured-envelope
projection, but requires owner budget/freeze approval and continuous resource admission.

## 12. Protected state and completion boundary

Fresh targeted protected pass35.120s:660/663 snapshot files remain exact; three authorized
historical documentation revisions verify from original Git identities. Phase06 retains
256 current+5 versioned-original members,261/261; M07.1 has5 current source+8 authorized
historical documentation identities and all11 evidence members unchanged. Closure SHA
`452b1a80558bed6150fadad44acbed208274da2dd0f7049b8dbeee09eb860a56` and M07.1 SHA
`fe9208c7c058c22b2f12605c850cb00359f59b3258402cf229c3dd5d28b203d8` are unchanged.
Training ledger remains55/55 at
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
Locks, catalog, models/statistics, accepted geography/inputs, operational DBs and parked
R02 remain protected. Original B members are rechecked again when sealing the supplement.

Remaining limitations are numeric-reference tolerance, incomplete original per-case diagnostic
detail, lack of original LP bound-list equality evidence, shared-system memory pressure,
unmeasured Q1 runtime/output variation and the separate retained-output ceiling. None is
hidden by the accepted exception. No additional confirmed correctness defect was found in
this targeted work. B is ready for owner completion acceptance; C requires separate explicit
authorization. Prospective620/620 reference allowance and the final freeze need approval.
No API/dashboard, final Q1/sensitivity run, training/recalibration, R02 continuation,
dependency/resource-limit change, cleanup or external Git action occurred. All assignment
jobs are collected before the supplemental seal; no remaining worker is intentionally left.
