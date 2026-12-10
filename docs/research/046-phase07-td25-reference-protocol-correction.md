# Phase 07 TD25 reference verification protocol correction proposal

Date: 2026-12-09. Owner disposition: the handoff is accepted, T3 is the primary
implementation agent, the suspended P08 presolve-disabled retry is **not** to be
consumed, and this assignment authorizes a bounded investigation, correction
proposal and prospective validation plan only. **No correction implementation,
native MILP/LP call, P08 retry, M07.9 continuation, M07.10 or Phase08 occurred.**
M07.1–M07.8 remain accepted subject to the targeted reassessment in section 4.

Started clean `development/phase-07` HEAD `9a4f8854e251b31ac7f3c7cf9f79168fcf381e4f`;
main and local origin/main remain `1fcde7b3f70ad9dff40db1b39d60e884efcc00e8`.
Evidence root: `data/processed/phase07c-td25-protocol-v1/`. The withheld-recovery
evidence root `data/processed/phase07c-p08-recovery-v1/` is sealed by a completion
manifest published after this report's commit; historical evidence is unchanged.

## 1. Confirmed root cause

The intended problem is lexicographic over integer capacity allocations x
(nonnegative, exact conservation sum x=K, adjustment A(x)=sum|x_i-b_i|/2 within
budget): first maximize the exact primary utility
F=served(x)-penalty*A(x) with exact penalty 1/10 and binary64-preserving
forecast demands d; then minimize exact A among F-maximal allocations. The
specialized marginal algorithm computes this optimum exactly in
standard-library rational arithmetic and is unaffected by this defect.

The numerical reference layer ([verification.py](../../src/flowcast/decision/verification.py))
independently cross-checks it with SciPy1.18.1/HiGHS MILP. `_matrix` submits
variables (x,s,z): x integer, s served, z deviation, with rows s_i<=x_i,
z_i>=|x_i-b_i|, sum x=K, sum z<=2*budget, and cost vector
c=(0,-1,q), q=float(1/10)/2=3602879701896397/2^56. The primary MILP minimizes
c·v and returns `primary.fun`, a binary64 value. Line 179 then constrains the
secondary (minimum sum z/2) with the strict equality
`LinearConstraint(c, primary.fun, primary.fun)`, plus the incumbent tightening
row sum(z)/2 <= A(primary incumbent).

Exact semantics: for fixed integer x the continuous (s,z) make the achievable
submitted cost a continuum, so the achievable set over all integer x is the
interval [F_floor, U_max], where
F_floor=min_x(-sum(min(x_i,d_i))+q*sum|x_i-b_i|) is the certified integer cost
floor of the submitted binary64-coefficient model. `primary.fun` is a rounded
binary64 image of that floor; the floor is a dyadic rational whose significant
bits (up to 2^52-scale demand denominators times q's 2^56 denominator against
magnitude ~4*10^3) generally exceed the 53-bit significand. When rounding lands
below the floor the equality row is **exactly unattainable**: no integer-feasible
(x,s,z) has cost below F_floor.

Fresh reconstruction from the retained captured P08 matrix
(`reconstruct-td25-certificate.py`, zero native calls): the actual 789-variable
CSC matrix equals an independently rebuilt specification row-for-row; the
791 base rows, bounds, integrality, incumbent tightening (A=312) and capacity
4163/budget1040 are exactly satisfied by the canonical witness; the supporting
price p=68454714336031539/2^56 certifies the floor
**-18607404160008330821/2^52**; the locked `primary.fun` is
**-2271411640626017/2^39**, exactly **443/2^52** below the floor. The equality
row is therefore mathematically infeasible, and adding budget or tightening rows
cannot lower that floor.

The four required distinctions:

| Concept | Status in the retained P08 evidence |
|---|---|
| Mathematically infeasible submitted constraint | Yes: locked cost < certified floor by 443/2^52. |
| Numerically tolerated violation | The witness's row residual is 9.094947017729282e-13, far inside the native 1e-7 row tolerance. 84 other below-floor cases were absorbed the same way and returned status 0. |
| Native solver success | Status 0 certifies only a tolerance-relaxed incumbent, not exact feasibility of the raw equality; the P08 attempt returned status 2. Which behavior occurs is unspecified solver-internal behavior on an exactly-infeasible submitted model. Presolve is not established as the cause of the original failure. |
| Independently verified exact optimality | Only the solver-free supporting-price certificate plus exact rational reconstruction establish exact claims; no native result does. |

## 2. Historical affected population (verified from retained evidence)

160 retained primary boundaries (`data/processed/phase07c-p08-recovery-v1/existing-boundary-assessment.json`):
64 above their certified floors, **85 below** (84 with latest secondary status 0,
one the blocked P08 case), 11 inconclusive under the sufficient point-price
certificate. The recovered P06 case 44868b93 (original 5s timeout, 15s retry
passed) was itself below-floor, confirming the same unspecified-behavior pattern.
159 fixed cases have complete two-stage evidence; 460 remain untouched; the
suspended P08 invocation stays unspent at cumulative actual 338 primary/339
secondary/677 total MILPs and 96 historical LPs against ceilings 798/800/1598.

## 3. Evidence impact classification

| Evidence | Class | Justification |
|---|---|---|
| Specialized allocation, exact proof, exhaustive enumeration | 1 | Exact, solver-free; independent of the reference MILP. |
| Primary reference MILP results | 2 | Valid numerical optimum evidence; primary.fun is a rounded image of a generally unrepresentable floor; six P05 stages returned exactly-unequal candidates, already disclosed. |
| Secondary results, 64 above-floor | 2 | Row attainable but the searched face is displaced from the optimal face by sub-ulp-scale gaps; tightening and exact reconstruction bound the conclusion. |
| Secondary results, 84 below-floor status 0 | 2 | Raw equality exactly unattainable; the tolerance-relaxed searched set contains the true optimal face, so the no-better-adjustment conclusion held conditionally on unspecified solver behavior. Not silently grandfathered; eligible for optional re-verification. |
| Blocked P08 case | 5 | Unresolved pending the corrected protocol. |
| 11 certificate-inconclusive cases | 5 | Exact floor claims unresolved under the sufficient point-price certificate; numerical status 0 retained. |
| Exact objective reconstruction (313/319 F, 319 A) | 1 | Exact rational recomputation from returned allocations; the six exactly-unequal P05 stages remain disclosed exceptions. |
| Numerical objective agreement (319) | 1 | A numerical claim, valid as stated. |
| LP relaxation evidence (96 LPs) | 1 | lp_bound uses the base matrix only; no lock row. |
| Checkpoint B accepted evidence | 2 | Core acceptance (exact algorithm, contracts, enumeration) unaffected; reference sub-claims carry the qualifications above. This report is the targeted reassessment; no milestone reopening is required. |
| Completed Checkpoint C allocations and outcome metrics | 1 | Produced by the exact algorithm and exact evaluation; per-case reference records carry the class 2/5 qualifications. |
| Application API/dashboard computation | 1 | Uses the exact specialized engine; no MILP lock. |

Full record with the binary64(1/10) representational divergence disclosure
(bounded by (1/(5*2^55))*1040 < 5.8e-15, never observed in population):
`data/processed/phase07c-td25-protocol-v1/impact-assessment.json`.

## 4. Correction alternatives considered

- **A. Equality lock at the exact rational floor.** Rejected as primary: the
  floor is generally not binary64-representable, so the submitted row bound is
  still a rounded value; face-shift and unspecified solver behavior remain, in
  both directions. Non-equivalent in the strict sense.
- **B. One-sided lock at the certified canonical cost (recommended).** See
  section 5.
- **C. New exact minimum-adjustment certificate replacing the float secondary.**
  Rejected as disproportionate: an independent exact method for minimum
  adjustment over the optimal face would duplicate the proven tie-stream stage
  of the specialized algorithm and add substantial new mathematics for no
  additional accepted guarantee.
- **D. Weighted single-objective formulation.** Rejected: exact objective values
  are dyadic rationals with no proved positive universal gap over the accepted
  input domain, so no safe weight exists; lexicographic equivalence cannot be
  established. No arbitrary epsilon relaxation is used anywhere.
- **E. Integer-scaled cost vector (0,-10,+5).** Optional refinement: it
  represents exactly ten times the intended utility, eliminating the
  binary64(1/10) coefficient divergence entirely, but it changes the submitted
  matrix identity relative to all retained reference evidence and does not fix
  the lock defect. Not required for the correction.

No floating-point formulation can guarantee exact lexicographic equivalence over
the complete accepted input domain, because the exact boundary values are
dyadic rationals exceeding binary64 precision. That limitation is stated
explicitly; the recommended contract therefore separates mathematical
certificates, exact post-verification and numerical solver evidence instead of
claiming equivalence.

## 5. Recommended correction (pending owner approval)

A narrow change to the reference-verification layer only
([verification.py](../../src/flowcast/decision/verification.py)):

1. Replace line 179's equality with the one-sided row
   `LinearConstraint(c, -inf, lock_bound)`, where `lock_bound` is the smallest
   binary64 value >= F_canonical, the exact rational cost of the canonical
   allocation under the submitted coefficients. The canonical allocation
   attains F_canonical exactly, so the row is always exactly satisfiable and no
   unattainable boundary can be constructed. The searched set {cost <=
   F_canonical} contains the primary-optimal face exactly; any exactly-feasible
   point stays within native row tolerance of the rounded bound, so solver
   optimality over the relaxed superset preserves the adversarial
   no-better-adjustment conclusion in the sound direction.
2. Keep the incumbent tightening row unchanged.
3. Promote the retained supporting-price certificate into the verification
   layer as a mandatory per-case exact check (certified floor, floor-minus-lock
   gap, certified/uncertified status), solver-free.
4. Extend secondary post-verification: a returned adjustment below the
   incumbent is re-assessed exactly; exact cost above F_canonical classifies the
   result a numerical artifact (inconclusive), at or below F_canonical is a
   genuine falsification finding to be reported, never hidden.
5. Demote `primary.fun` from lock source to numerical-consistency evidence
   within the existing 1e-6+1e-9*|F| tolerance; the exact objective claim moves
   to the certificate plus exact reconstruction.

Honest verification contract:
`verified := certificate(certified) AND secondary(status 0, adjustment equal to
canonical, exact reconstruction passes) AND primary numerical agreement`.
Certificate-inconclusive, artifact, timeout and native-failure paths are
recorded as inconclusive and never counted as verified. Alternative optima
remain accepted (allocation identity stays non-mandatory). The specialized
algorithm, scientific objectives, scenarios, evaluation, policies, aliasing and
the application layer are unchanged. No new dependency or solver.

Independence: the certificate is a direct exact-arithmetic proof from the
submitted matrix and the retained allocation, not an execution of the
specialized algorithm; the MILP keeps an adversarial role (search for any
allocation at least as good with smaller adjustment) rather than serving as an
oracle for the algorithm's own output.

## 6. Prospective targeted validation (not executed)

`data/processed/phase07c-td25-protocol-v1/validation-matrix.json`
defines sixteen bounded cases: the fixed blocked P08 case; three representative
below-floor cases including the recovered P06 case; two above-floor cases; two
certificate-inconclusive cases; synthetic tiny-positive-marginal-gain,
exact-tie/alternative-optimum, zero-adjustment, binding-restriction, ulp
representation-boundary and relaxed-row artifact-guard cases; plus mocked
failure/timeout accounting, restart/cache identity and certificate unit controls.
Eight synthetic primaries and sixteen secondaries are requested; all historical
primaries are reused from cache. Every synthetic case is cross-checked against
exhaustive enumeration. No unrestricted historical rerun is proposed; the
optional upgrade (84 below-floor status-0 plus 11 inconclusive cases, cached
primaries, 95 secondaries) is a separate owner decision.

## 7. Solver accounting and proposed ceilings

Current actual: 338/339/677 MILPs, 96 LPs. Current ceilings: 798/800/1598 with
exactly 460/461/921 remaining, earmarked for the 460 untouched frozen cases plus
the suspended P08 invocation. The proposal requires 8 new primary and 16 new
secondary MILPs, 0 LP, giving proposed ceilings **806/816/1622**; the optional
historical upgrade would give 806/911/1717. Every actual invocation, successful
or not, is counted; historical budgets are not reset; no invocation is assumed
approved or executed by this proposal.

## 8. Resource implications

Corrected-row secondaries have the same matrix dimensions (one inequality
replaces one equality), so native cost is comparable to the measured p95
(secondary 2.8713246s, primary 0.5140513s). Validation guard estimate ~125s;
certificate overhead ~0.07s per case (~44s over 620 cases). Current charge
2344.0256946s; remaining frozen projection 10809.6170829s; conditional
cumulative 13153.6427775s against the unchanged 14400s allowance, so the
correction fits with ~1100s residual margin and the accepted 25% margin intact.
These are estimates, not guarantees; fresh admission and unchanged
runtime/memory/storage guards remain mandatory, and the clean-checkout
supervisor gate remains an operational gate before any subsequent research
worker.

## 9. Preserved research boundary and remaining limitations

912 completed D00 epochs, 239,856 keys per logical policy, 3,652 specialized
calls, 38 immutable partitions, 6,391/6,384 checked vectors, all solver records,
manifests, the fixed Q1/sensitivity matrix, P04/P06 aliasing and all negative
partial findings are unchanged; no allocation or evaluation is repeated. The
restart boundary remains one blocked P08 secondary, 460 untouched cases, 313
incomplete jobs and 1,247 unscored D00 hours. Limitations retained: no floating
formulation guarantees exact equivalence (section 4); 11 certificate-inconclusive
boundaries stay numerical-only unless a stronger exact certificate is later
justified; the binary64(1/10) coefficient divergence remains bounded and
disclosed (alternative E would eliminate it at the cost of a changed matrix
identity); native solver behavior on tolerance-relaxed rows remains unspecified
and is therefore never used as an exact claim.

## 10. Owner decisions required

1. Approve, amend or reject the recommended one-sided-lock protocol (section 5).
2. Approve the validation budget and proposed ceilings 806/816/1622, or a subset.
3. Decide the optional 95-case historical re-verification upgrade separately.
4. Decide whether the suspended presolve-disabled P08 invocation stays
   earmarked, is superseded by the corrected protocol's ordinary P08 secondary,
   or is explicitly released.
5. A fresh immutable execution amendment must be published and committed before
   any corrected-protocol invocation; nothing in this report activates it.

TD25 remains **open**: the defect is confirmed, its evidence impact is
classified, and a proportionate correction is proposed; resolution requires the
owner decisions above, then implementation and validation under a separate
authorization. No M07.10, Phase08, training, recalibration, cleanup, push or
merge. Stop after this proposal.
