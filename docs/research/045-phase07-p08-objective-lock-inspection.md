# Phase 07 P08 pre-retry inspection — unattainable objective lock

Date: 2026-12-08. **Checkpoint C/M07.9 remains incomplete. The authorized P08 retry was
withheld under owner Section 3 because inspection identified a concrete reference
constraint-construction defect.** No new MILP, LP, primary rerun, specialized allocation,
forecast, outcome evaluation, training or recalibration occurred. Presolve was not changed.
M07.7/M07.8 remain accepted. M07.10 and Phase08 were not started.

Starting clean `development/phase-07` HEAD:
`48ce263cc2a474e5f882669e42ac410b798f0364`. Local main/origin-main remain
`1fcde7b3f70ad9dff40db1b39d60e884efcc00e8`; live remote verification remains outstanding.
The final descriptive local report commit and clean state are recorded in the new seal.

## 1. Authorization, immutable history and execution boundary

The owner authorizes exactly one P08 secondary retry with presolve disabled,15s unchanged,
cached primary reused, identical formulation/inputs/scenario/primary preservation/minimum
adjustment/tolerances. Other cases retain presolve enabled. Revised cumulative ceilings:
798 primary/800 secondary/1598 total; no new LP. The extra secondary slot is earmarked for
P08. Section 3 explicitly requires stopping before the retry if a concrete formulation or
constraint-construction defect is found. That condition was met, so no recovery invocation
or amended solver setting was activated. The unused authority is not silently spent elsewhere.

Verified previous305-member continuation seal:
`ab3636aa27cfe04d42a3ac528c52072d330740f9ff3198d59fa1a69a3ce72e06`.
Original freeze:
`cb02ef3157336f5e63aefbdcf3d03af345814ef899fbec95c25c5eacafa6fa82`.
Prior timeout amendment:
`e2cb3efdea2e71e13f99ae3415f292cef1d5a78fc32c90457fbd7078241542c0`.
All previous freeze artifacts, failures, retries/settings and scientific source remain intact.

Fresh evidence: `data/processed/phase07c-p08-recovery-v1/`.
Immutable `p08-recovery-disposition.json` records the approval, previous identities, actual
matrix/certificate hashes, revised ceilings and **not activated** boundary. SHA-256:
`9ac7c64ab6545155aed80f9a87d729411b69324e775d81afdfbf74cc33f2f02b`.
This is a withheld-recovery disposition, not a claim that presolve-disabled execution ran.

## 2. Actual submitted constraints inspected without a solver

Fixed D00 P08/q90 case: origin2026-02-08T04Z, target2026-02-08T05Z (February8 midnight
New York). Case SHA:
`3dbc130d4b967b948e94877a3f6d4c8b22b63071e48a295679ae8022c2a7bb9e`.
Decision SHA:
`9f3deda40af6ae5e58c196d2311f65ab19d9a622251d273c5eacee4a736b38dc`.
Forecast/reference identities match the sealed failed case. Its existing primary returned
status0 and passed the previous numerical/exact reconstruction checks; its secondary
reported status2 infeasible, not timeout. Those historical statuses are not changed.

The original reference constructor was replayed with a callback returning the bit-exact
cached primary response and the retained secondary status. Both real `milp` and `linprog`
entry points were replaced by failure guards. This was cached constructor replay, **zero
native solver calls**, not a primary rerun. The continuation wrapper had changed only
secondary time_limit5→15; its retained options confirm presolve=true/mip_rel_gap=0.

Captured actual CSC matrix, bounds, integrality, both cost vectors, primary-lock row,
incumbent-tightening row and witness are in `submitted-secondary-matrix.npz`. A separate
implementation reconstructed the expected matrix and compared every entry/bound exactly.
Actual dimensions:789 variables,791 base rows plus two secondary rows,793 total.

| Requirement | Actual construction and independent result |
|---|---|
| Capacity | sum x=4163, exact conservation. |
| Integer/nonnegative | All263 x are nonnegative integers; served/deviation variables continuous, as specified. |
| Served proxy | 0<=s_i<=min(x_i,d_i), with submitted binary64 demand bounds; exact witness satisfies all. |
| Absolute deviation | z_i>=x_i-b_i and z_i>=b_i-x_i; witness uses exact absolute differences. |
| Adjustment budget | sum z<=2080, equivalent A<=1040; witness A=312. |
| Bounds | x<=4163; z<=2080; served bounds as captured; all satisfied exactly. |
| Tightening | sum z/2<=312 from retained primary allocation; witness satisfies equality. |
| Secondary objective | min sum z/2, unchanged. |
| Primary preservation | Exact equality c·(x,s,z)=primary.fun; this row is unattainable exactly. |

All791 base rows, all bounds, capacity and tightening pass exact arithmetic. The usual
floating row computation gives primary-lock residual9.094947017729282e-13, within the
unchanged1e-7 numerical threshold. This does **not** make the equality exact. The previous
report044 correctly described a tolerance-feasible witness but did not yet establish exact
feasibility of the submitted floating-coefficient formulation. This inspection resolves
that distinction without rewriting the earlier evidence.

## 3. Exact certificate: no integer allocation can attain the locked cost

Interpret each submitted binary64 coefficient as its exact rational value. The primary
matrix cost is `-sum(s)+q*sum(z)`, where

`q = 3602879701896397 / 72057594037927936`.

For any feasible integer allocation x, the served/deviation constraints imply its cost is
at least `h(x) = -sum(min(x_i,d_i)) + q*sum(abs(x_i-b_i))`. Let
`u_i(k)=min(k,d_i)-q*abs(k-b_i)`. These are discretely concave functions. At the retained
integer allocation, independent exact arithmetic finds:

`maximum next-unit gain = minimum last-unit loss`

`= 68454714336031539 / 72057594037927936`.

This common supporting price p proves global optimality over every nonnegative integer
allocation with the same capacity: concavity gives
`sum(u_i(y_i)-u_i(x_i)) <= p*sum(y_i-x_i) = 0`.
Thus the primary cost cannot fall below the certified floor. Restricting adjustment or
adding the incumbent tightening cannot lower this floor; the witness already meets both.
No optimizer, enumeration solver, LP or MILP was called to obtain this real-case certificate.

| Exact quantity | Value |
|---|---|
| Certified minimum submitted-model integer cost | −18607404160008330821 / 4503599627370496 |
| Locked cached primary.fun | −2271411640626017 / 549755813888 |
| Minimum cost minus lock | **443 / 4503599627370496 = 443/2^52 >0** |

The equality demands a cost approximately9.836575998e-14 below the certified integer
minimum. Therefore the exact submitted binary64-coefficient secondary model has no
integer-feasible solution, although the accepted scientific problem is feasible and a
witness is feasible within numerical tolerances. The cached primary's near-integer native
vector does not provide an exactly integer-feasible point on this objective boundary.

Concrete source: [verification.py](../../src/flowcast/decision/verification.py), line179:
`LinearConstraint(c.reshape(1, -1), primary.fun, primary.fun)`.
Using the approximate native primary objective as a strict equality is not guaranteed
to preserve any integer-feasible primary optimum. Presolve-only changes leave this row
in place. This finding does not identify a particular HiGHS internal presolve code path
or claim that every earlier timeout had this cause. No epsilon, rounding, objective-lock,
bound, solver setting or tolerance correction was applied under this authorization.

## 4. Bounded assessment of the existing reference protocol

Only the160 retained primary cases were inspected, using existing forecasts, allocations
and raw results, with no new cases, outcomes or solver calls. Exact coefficient-based
supporting-price certificates yielded:

| Classification | Cases |
|---|---:|
| Lock strictly below certified integer floor |85|
| Lock above certified floor |64|
| This sufficient certificate inconclusive |11|
| Below-floor cases whose latest secondary returned native status0 |84|

The85 includes the failed P08 case. The84 numerical successes are not reclassified or
erased: a solver may accept a small row residual within tolerance. The new finding is
that numerical success does not establish exact feasibility of that raw equality model.
No infeasibility claim is made for the11 inconclusive cases, and above-floor classification
alone is not a full feasibility certificate. This is a demonstrated systematic numerical
formulation limitation in the existing evidence, not a frequency forecast for unseen cases.
Past exact objective/A/allocation reconstruction statistics remain as originally measured.

Ten fresh synthetic arithmetic controls passed in0.32s: direct checks over all small
two-zone vectors validate every issued supporting-price bound; additional cases cover
sub-tolerance but exact equality failure, nonoptimal-witness rejection, zero capacity and
invalid domains. They use no production allocator or solver. The actual captured matrix
also passed the independent full-entry/constraint/certificate check.

## 5. Preserved work, budgets and resource projections

No new workload was admitted. Preserved totals:912 completed D00 epochs,239856 keys per
logical policy,3652 specialized research calls, eight earlier application-verification
calls,38 immutable parts,6384 outcome vectors and6391 checked allocation vectors. The
seven cached unscored vectors, original and continuation seals, all completed reference
records and fixed Q1/sensitivity/alias/support contracts remain intact. Historical
159 completed fixed-case verifications retain their prior numerical-contract classification;
this report does not silently recertify them under a revised protocol.

Current cumulative actual:338 primary/339 secondary/677 total MILPs;96 historical LP,
zero new LP. Approved ceilings798/800/1598 leave460 primary/461 secondary/921 total;
one unused secondary slot remains reserved for P08. Primary2s, secondary15s and other
cases' presolve-enabled settings are unchanged. No additional budget request is made.
There is no new retry result to accept or reject: the pre-retry correctness gate stopped it.

Remaining scientific population/work stays one blocked secondary,460 untouched fixed
cases,313 incomplete jobs,14688 specialized/14301 baseline calls and28996 vectors to publish
(including seven cached),7,625,948 physical rows. D00 has1247 unscored scheduled hours;
D01–D07, q10 and H01 were not reached. Prior negative partial comparisons remain partial:
ML03 utility above B05, proportional above exact realized utility, q90 below q50. No new
comparative result or verified regret is reported; see [report044](044-phase07-checkpoint-c-continuation.md).

Diagnostic monitored wall10.8674341s plus explicit9s startup/close reserve raises the
conservative cumulative charge from2324.1582605 to2344.025694600212s. Known monitored
wall cumulative1761.4067931s is a separate counter. Tests/docs/integrity hashing remain
separately recorded under accepted accounting. No sealed historical journal was appended.
Diagnostic native peak274,526,208 bytes, minimum available6,046,937,088; no guard breach.

Conditional remaining-resource projection uses all existing completed costs, native p95
primary0.5140513s/secondary2.8713246s,24 secondary cases exposed to full15s, measured
metric throughput,600s publication/restart/analysis reserve and unchanged25% margin.
Remaining projected guard10809.6170829s; conditional cumulative13153.6427775s/14400.
This is not admission or a guarantee: correction/reverification costs are not established.
Correctness stops execution despite projected resource fit.

Phase07 snapshot83,427,941 retained/244,672,525 temporary bytes; free disk60,234,186,752.
Measured retained publication growth projects191,996,497 remaining bytes including64MiB
evidence; current+twofold remaining467,420,935 bytes fits separate1GiB. Adding full1GiB
temporary reserve gives1,541,162,759 bytes, below90% of3GiB. All original guards/reserves
remain; no environmental setting, unrelated process, raw data, dependency or cleanup change.

## 6. Required disposition and reproducibility

The precise blocker is the unattainable primary-objective equality in mandatory secondary
reference verification, now tracked as TD25. Owner review of a corrected primary-preservation
and numerical/exact verification protocol is needed before implementing a formulation change
or spending the reserved retry. Any proposed correction must preserve the mathematical
objective, minimum adjustment, input/case population and independent exact reconstruction,
with a justified feasibility/error argument. This authorization did not permit such a change.
No isolated retry or automatic timeout/budget increase is requested.

Production scientific/application source is unchanged. Reuse accepted667 combined tests/
92.53% coverage,37 frontend tests,14 browser tests and four-size Chromium evidence; do not
repeat application implementation. Fresh10 certificate controls, exact matrix/constraint
verification, frozen identities, Ruff/format, docs links and whitespace checks are retained.
The90% coverage gate remains unchanged. Training ledger remains55/55 with original digest.

Evidence includes the full captured NPZ, source scripts, certificate,160-case assessment,
resource/budget record, approval/disposition and protected verification. Commands actually
used are retained in command logs: backend Python `-B inspect-submitted-matrix.py`, root
Python `-B verify-certificate.py`, backend Python `-B assess-existing-boundaries.py`, and
root pytest on `test_exact_lock_certificate.py` with unique ignored basetemp. Reproduction
requires identical accepted local inputs/source and a fresh output version; original
destinations are exclusive and must not be overwritten. Solver entry points remain forbidden
throughout these inspection scripts. Final protected/storage/static checks and the evidence
seal close this incomplete-status handoff. No final experiment manifest is published.

Stop after this report. M07.9/C remains incomplete and Checkpoint D is not ready.
