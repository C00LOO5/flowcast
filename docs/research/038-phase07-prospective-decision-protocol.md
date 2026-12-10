# Phase 07 prospective decision protocol

## Completion-review supplement - 2026-12-07

Owner accepts the historical24-call LP recovery exception once (72 authorized/96 actual),
without changing the original budget or granting more calls. [Report040](040-phase07-checkpoint-b-completion-review.md)
reconciles144 scheduled completed reference identities+16 planned repetitions+18 incidental
pairs=178 actual primary/178 secondary invocations. Remaining fixed620/620 would produce
798/1596 cumulative, requiring separate approval; remaining under original caps is602
primary/1204 total, new LP allowance0. The dates/scenarios/case definitions below remain
historical prospective commitments. No final freeze, Q1 run or Checkpoint C is activated.

## Owner-accepted Checkpoint B execution supplement - 2026-12-06

M07.1 is accepted; owner authorizes core M07.2-M07.6 and the fixed bounded pilots only.
P04/P06 aliasing and reduced physical matrix are approved in principle. Final Q1 and503h
sensitivity experiments remain unexecuted and require a separately approved final freeze.
The original prospective definitions below retain their exact M07.1 identity in its sealed
completion manifest; mutable implementation-status additions do not silently change a
pilot's logical configuration. Execution source/dependency/amendment identities are separate.

After two real secondary MILPs timed out at2s, owner explicitly permits5s **secondary only**.
Primary and LP limits remain2s; other memory/concurrency/storage/300s/4h controls unchanged.
Retry each affected case once under5s; do not treat timeout/incumbent as optimal or
automatically raise the cap again. Both affected retries passed; original events remain.
Reference secondary constraints may validly cap total adjustment by the already verified
primary incumbent, without restricting any better secondary solution or any zone choices.

Report039 records actual execution and the LP recovery overrun:96 actual LPs versus72
allowed, including24 unintended repetitions. No prospective population or result is
changed to conceal it. All calls remain counted; a per-case cache and budget admission
check prevent further solves. Owner review of this scope exception is required before
Checkpoint B acceptance. Reference/future workload projections include failed/repeated
attempts separately; the original unique-case matrix is not an unlimited retry allowance.

**Version:** phase07-protocol-draft-v1. **Date:** 2026-12-06.
**Status:** M07.1 prospective specification, not an experiment freeze or execution record.
Owner approved periods/scenarios; the exact-algorithm assessment leads to the proposed
reduced physical matrix below. That matrix and final freeze require owner approval before
final experiments. Only Checkpoint A is currently authorized; no pilot or solver was run.

## 1. Question and fixed periods

Under fixed synthetic capacity and adjustment constraints, how do forecast source,
allocation algorithm and marginal-quantile planning affect realized service-proxy coverage
and net simulated utility? Historical pickups are fixed proxies, not latent/unmet demand
or counterfactual real operations. All periods are exposed historical evidence.

| Population | Half-open New York local bounds | UTC bounds | Epochs |
|---|---|---|---:|
| Development | 2025-11-03 to 2025-11-10 | 2025-11-03T05Z to 2025-11-10T05Z | 168 |
| First resource pilot | 2025-11-03 to 2025-11-04 | 2025-11-03T05Z to 2025-11-04T05Z | 24 |
| Autumn DST correctness | 2025-11-02 to 2025-11-03 | 2025-11-02T04Z to 2025-11-03T05Z | 25 |
| Final comparison | 2026-01-01 to 2026-04-01 | 2026-01-01T05Z to 2026-04-01T04Z | 2,159 |
| January sensitivity week | 2026-01-05 to 2026-01-12 | 2026-01-05T05Z to 2026-01-12T05Z | 168 |
| February sensitivity week | 2026-02-02 to 2026-02-09 | 2026-02-02T05Z to 2026-02-09T05Z | 168 |
| March sensitivity week | 2026-03-02 to 2026-03-09 | 2026-03-02T05Z to 2026-03-09T04Z | 167 |

Final schedule has 567,817 zone-hour keys per logical policy. Sensitivity support schedules
503 epochs, including spring DST. An epoch is target start t, origin=t-1h, issuance=t and
outcome release=t+1h. Preserve original models/statistics in development/DST and full-2025
models/statistics in Q1. Use accepted retained h1 forecasts as primary inputs; no training,
recalibration, raw reconstruction or new data. Later bounded fresh inference is only for
approved parity checks and explicit application requests. Record logical and wall times.

## 2. Scenarios and comparisons

Primary D00: (rho,beta,lambda)=(0.75,0.25,0.10). D01-D07 change one parameter only:

| ID | rho | beta | lambda |
|---|---:|---:|---:|
| D01 | 0.50 | 0.25 | 0.10 |
| D02 | 1.00 | 0.25 | 0.10 |
| D03 | 1.25 | 0.25 | 0.10 |
| D04 | 0.75 | 0 | 0.10 |
| D05 | 0.75 | 0.50 | 0.10 |
| D06 | 0.75 | 0.25 | 0 |
| D07 | 0.75 | 0.25 | 0.50 |

Each scenario independently derives C,b,R from its model-version training means using
the exact rules in the [optimization specification](../decision-optimization-specification.md).
Changing rho can change C,b,R; changing beta changes R; changing lambda preserves C,b,R.
All policies inside a scenario share exactly those constraints and cost definition.

Primary logical comparison P01-P08 retains eight approved labels, with P04=P06 aliases.
Execute seven unique policies; publish a separate six-label/five-unique point comparison
P01-P06. For each D01-D07 sensitivity, use those point policies on the fixed 503 epochs.
S01 q10 uses D00 and the same 503 epochs; reuse retained D00 P07/P08 for q50/q90 comparison.
H01 is a separate hindsight benchmark on D00 final support; never count it as causal.

Forecast effect: P03 versus P02, and P06 versus P05. Algorithm effect: P06 versus P03,
P05 versus P02. P04/P06 equality is an alias/proof consequence, not another empirical
algorithm comparison. Quantile posture: P08 versus P07; estimator difference: P07 versus
P06, separately labelled. Report negative results and simple-policy advantages. Do not
select dates, scenario assumptions, quantiles or support after inspecting outcomes.

## 3. Proposed reduced execution matrix

The original 18,340 full-workload MILP calls become **18,340 exact specialized allocation
calls**, not measured completed work. Physical allocation rows are reduced by aliases:

| Work | Physical policy epochs | Specialized calls |
|---|---:|---:|
| Seven unique primary causal policies x 2,159 | 15,113 | 4 x 2,159 = 8,636 |
| Five unique point policies x seven scenarios x 503 | 17,605 | 2 x 7 x 503 = 7,042 |
| S01 q10 on fixed sensitivity weeks | 503 | 503 |
| Separate H01 hindsight | 2,159 | 2,159 |
| Total research matrix | 35,380 | 18,340 |

At 263 zones this is **9,304,940 physical allocation rows**, versus 10,798,780 if aliases
were duplicated. Logical-policy views may expand aliases but storage/runtime counts must
identify unique work. Static B01 vectors can be stored once per scenario and referenced;
the row count above is an upper bound before that additional normalization. Keep scheduled
status/support keys even when outcomes are unavailable. H01 is evaluated only on complete
outcomes; skipped reference cases remain visible and are not replaced with nicer epochs.

## 4. Fixed reference MILP/LP and enumeration cases

Select cases by calendar/identity, never observed objectives or forecast errors:

1. D00 final epochs: first target epoch of each New York date (90), last target epoch of
   each local month (3), and all 23 target epochs of March8 local day. Their union has
   115 epochs (the March8 first epoch overlaps). For each, reference P05/P06/P07/P08:
   **460 primary MILP calls**.
2. Initial 24 development hours, same four optimization inputs: **96 calls**.
3. Development pilot offsets 0,6,12,18 elapsed hours, same four inputs, one additional
   deterministic repetition per case: **16 calls**.
4. First epoch of each of the three sensitivity weeks, D01-D07 and P05/P06: **42 calls**.
5. Same three first epochs, S01 q10: **3 calls**.
6. H01 at the 115 fixed final reference epochs, only after complete outcomes: **115 calls**.

Total real reference: **732 primary calls**. Reference secondary minimum-adjustment
verification adds at most one MILP call per primary case, never a 263-call lexicographic
sequence. Missing cases keep reasons and are not substituted. No runtime guarantee follows
from this count.

Synthetic pilot: exactly **48 fixtures** frozen before execution. Use 32 analytical/adversarial
fixtures with n=1..4 and C=0..8, covering zero C/R/d/lambda, fractional marginal equality, tiny positive differences,
binding budgets, alternative optima, single active zone, one-zone universe, all-zero inputs
and malformed inputs handled outside solving; include 16 deterministic generated valid
fixtures with n=2..4, C=0..8, R<=C, half-integer forecasts 0..8, decimal lambda in
{0,0.10,0.50,1}, seed42. Publish their exact vectors, generation algorithm and expected
case counts before pilot execution. Invalid fixtures are rejection checks, not solver
attempts; conservatively reserve 48 primary MILP calls for valid fixtures.

Enumerate every feasible integer allocation for each valid small fixture; at n=4,C=8
there are at most binomial(11,3)=165 capacity compositions before adjustment filtering.
Use independently written objective/constraint calculations, not production marginals.
Check primary maximum and minimum A against canonical output; separately check documented
zone tie streams. Allow reference alternative vectors, never infer vector equality from F.

Upper envelope: **780 primary MILP calls**, **1,560 including all secondary calls**.
LP relaxation: 48 synthetic plus the first six development epochs x four inputs = at
most **72 LP calls**. General malformed/timeout/failure tests use tiny synthetic fixtures
and mocks as appropriate; retain actual attempts separately, without treating this envelope
as unrestricted experiment authority. Freeze exact fixture inventory before admission.

## 5. Pilot gates and measurements

No pilots execute during M07.1. Later Checkpoint B must perform, in order:

- Analytical/48-fixture enumeration and reference verification: exact canonical F/A,
  feasible integers, independent objective, stated numerical-reference statuses, LP bounds,
  no hidden worse-primary tie selection. Improvement over baselines is irrelevant.
- Missing/wrong data, all-zero forecast, no future-input access, U01 invalid triple,
  unexpected infeasibility, nonfinite solver output, false-success, timeout and failed
  publication controls. Near-tolerance numerical agreement is not exact primary equality.
- First24h development resource pilot: seven unique policies, 96 specialized calls,
  at most96 primary/96 secondary reference calls. Record actual matrices/iterations/gaps,
  worker PID/native peak RSS, 100ms system headroom/RSS samples, spill/output peaks,
  total/median/p95/max wall times, package/OS/thread identities and every failure.
- Four fixed-epoch repeats (16 additional reference/specialized cases) and identical
  canonical allocation/digests; reference alternative-optimum differences disclosed.
- Bounded168h development execution only after pilot projection fits resources. Reuse
  completed24h partitions: 672 specialized calls total, not 672+96; retain complete causal
  comparisons and resource evidence. Autumn25h case adds at most100 specialized calls,
  retains ambiguous-outcome exclusions and never zero-fills them. No extra real MILP
  reference population is added by the week/DST cases.

Together development week, repeats and DST add at most788 specialized calls to the research
matrix (19,128 before synthetic fixtures). Small verification counts remain separate.
Resource admission is based on actual per-capacity rational-comparison cost, not just
789-variable MILP dimensions. If correctness or resources fail, remediate within scope;
do not silently weaken the protocol. Final execution freeze follows successful pilots and
owner approval of this revised matrix; no fixed performance improvement is required.

## 6. Resource and storage admission

One heavy operation globally, sequential CPU-only, initial worker segments<=300s,
solver limit2s/call and cumulative research allowance4h before escalation. Reference
options/settings must be verified against installed SciPy, recorded and bounded; no
unsupported thread-option assumption. Existing native inference threads remain unchanged;
avoid nested work. A cooperative pause waits for admitted native work; do not claim hard
cancellation. Record exhausted/failed attempts, retain evidence, stop on a retained breach.

At least3GiB system available before and during admission/work. Preserve existing running
RSS safeguards: admission/resume RSS<4GiB, cooperative running breach above6GiB; target
<2GiB remains an unmeasured estimate, not a new cap. Do not attribute TD23 to a software
leak, lower guards, close unrelated apps or change Windows settings.

Retained decision results<=1GiB, active temporary spill<=1GiB, aggregate additional
Phase07<=3GiB including pilots/tests/logs/failed evidence. Check projected aggregate below
90% of the approved ceiling with the existing twofold projection margin; separate spill
ceiling still applies. Require free disk>=30GiB before large admission and>=20GiB during,
preserving the stricter existing large-workload free-space safeguards. Project all remaining
partitions plus evidence and require reserve throughout; stop before an inadmissible next
segment, no automatic ceiling increases. Use one managed DuckDB connection per bounded
operation, initial1GB/two threads, isolated data/tmp/phase07/<operation-id>/ spill. DuckDB
memory_limit is not process RSS. Close connections on success/failure; no broad stale-path
cleanup. No GPU or new infrastructure.

Planning estimates only: O(n+R log n) exact comparisons/solve, O(n) algorithm memory;
rational overhead and native solver performance unmeasured. Expected retained compressed
rows100-500MiB and end-to-end0.5-3h are hypotheses, not admission evidence. Twofold storage
projection must fit even if those estimates fail. Do not repeat dense matrices or forecast
publications. Retain per-case actual timing/resource evidence and prospectively revise
infeasible estimates through owner approval before larger work.

## 7. Reporting and freeze boundary

Use complete-epoch supports, metrics/null rules and separate outcome interfaces from the
[evaluation specification](../decision-evaluation-specification.md). Report own/paired support,
all failures, negative results, alias counts, numerical-reference limitations, monthly/
geographical distribution and dependence on synthetic assumptions. Hindsight stays separate.
No demographic fairness, calibrated citywide uncertainty, live deployment or causal claims.

Freeze later configuration, exact fixture inventory, reference-case keys, hashes, dependency/
source identities, supports, scenarios and resource projection before final decision runs.
No outcome-driven amendment or final experiment is authorized by this draft. Preserve
accepted files, locks, 55/55 training ledger, parked R02 and the Phase06 closure seal.
