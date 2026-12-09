# Phase 07 corrected-protocol implementation and stopped validation disposition

Date: 2026-12-10. Owner-authorized overnight autonomous execution. **Status:
TD25 correction implemented and partially validated; the approved validation
matrix stopped incomplete at a mandatory case that failed independent
verification; frozen research resumption is correctly withheld pending owner
disposition.** No M07.10, Phase08, training, cleanup, push or merge occurred.

Started clean `development/phase-07` HEAD `7a8f14dfd5fafadf0768727c891ebcd15953e47f`;
main and local origin/main remain `1fcde7b3f70ad9dff40db1b39d60e884efcc00e8`.
Evidence root: `data/processed/phase07c-overnight-v1/`.

## 1. Implementation of the approved correction

Commit `b5fa802` implements Option B exactly as approved in report046:
[verification.py](../../src/flowcast/decision/verification.py) replaces the
unattainable `cost == primary.fun` equality with the one-sided row
`cost <= lock_bound`, where `lock_bound` is the smallest binary64 value not
below the canonical allocation's exact submitted cost (`_ceil_binary64`); the
solver-free supporting-price certificate (`certify_floor`) is promoted into the
reference layer with explicit certified/inconclusive semantics; `primary.fun`
is demoted to numerical-consistency evidence; exact post-verification
classifies every secondary outcome as verified, counterexample, numerical
artifact, adjustment mismatch or unresolved. The scientific problem, canonical
penalty representation, specialized algorithm, scenarios and evaluation are
unchanged. No epsilon relaxation, weighted formulation or integer-scaled
objective was introduced. The runner and continuation controllers
(commits `b5fa802`, `790940f`) carry the corrected contract: secondaries use a
new `reference-native-v2` cache domain so equality-era secondary responses are
never reused, primaries remain reusable under `reference-native-v1`, the
owner-approved secondary limit is 15s, and counterexample/artifact outcomes
block and preserve evidence.

Seventeen new synthetic exact and mocked controls
([test_reference_protocol.py](../../tests/decision/test_reference_protocol.py))
cover tiny positive gains, exact ties with enumeration cross-checks,
alternative optima, zero adjustment, binding budgets, ulp representation
boundaries, the defective-low-objective guard, artifact and counterexample
classifications, native timeout/infeasible/failure paths and certificate
independence from the specialized optimizer. One structural fact is now
test-recorded: with binary64-preserved demands, an exact canonical objective
tie between allocations with different adjustments is impossible, so the
minimum-adjustment counterexample branch is defensive for the accepted input
domain. Commits `6ab81ee`, `f3622a8`, `8f45270` and `fbe1f95` add the
overnight controller (amendment, validation, admission, supervised segments
with corrected full-process-tree sampling) with seven further mocked controls.

## 2. Immutable protocol amendment

Published before any corrected-protocol native invocation. The first
publication `7985c225...` bound a controller whose validation lookup misread
the cached decision record shape; the defect was corrected and committed
before activation with zero native consumption, and the publication is
preserved untouched. The activating revision
`a72f7a4bfc9a8a3bd44c876d295c2e6c6359a3c261da6e8f6203e1b62bda1f74` (commit
`f3622a8`) records the same contract: ceilings **806 primary / 816 secondary /
1,622 total MILPs** with historical 338/339/677 consumed and 96 LPs
unchanged, validation limits 8 primary/16 secondary, research limits
460/461 secondary plus 14,688 specialized/14,301 baseline, the superseded
presolve-disabled P08 retry, cache identity versioning and a measured
remaining projection of 6,432.2s guard (cumulative 8,776.2s of 14,400). The
amendment identity is committed in the development log (`a229ba0`).

## 3. Validation execution and the recovery of the blocked P08 case

Thirteen native MILPs were consumed, every one status 0, all within limits
(peak native RSS 197,193,728 bytes, minimum available 7,252,361,216, no guard
breach, cumulative guard charge 2,351.3142s including the historical carry):

| Case | Outcome under the corrected protocol |
|---|---|
| Blocked P08 `3dbc130d...` (2026-02-08T05Z) | **Recovered and verified**: cached primary reused, corrected secondary status 0 in 0.395s; certified floor, exact F equality, minimum-adjustment equality, alternative-optimum allocation (identity false as always). The historically infeasible case is closed under the corrected contract. |
| Recovered P06 `44868b93...` | Verified end-to-end (fresh primary 0.243s, secondary 2.554s). |
| Smallest-gap P06 `4fdde9d8...` | Verified (0.203s primary, 0.839s secondary). |
| Largest-gap P07 `68069fc0...` | Verified (0.056s primary, 0.211s secondary). |
| Above-floor P05 `2d7cf6a3...` | Verified (0.214s primary, 0.376s secondary). |
| Above-floor P05 `0571c546...` | Verified (0.189s primary, 0.532s secondary). |
| Certificate-inconclusive P05 `54ffb976...` | **Stopped the matrix**: primary returned a numerically agreeing but exactly-unequal candidate; the corrected secondary returned a lower-cost-point allocation with canonical-equal adjustment that is exactly primary-suboptimal, classified a numerical artifact. Verification is inconclusive. |
| Certificate-inconclusive P07 `d6277d57...` | Not executed (matrix stopped first). |
| Eight synthetic cases | Not executed (matrix stopped first). |

## 4. The stopping finding and its interpretation

Case `54ffb976...` is one of the eleven point-price-inconclusive boundaries
classified class 5 in report046. Under the corrected protocol its relaxed
search found no point with adjustment below the canonical adjustment — the
returned point has exactly the canonical adjustment — but the point sits
slightly off the primary-optimal face, so the honest contract cannot stamp the
case verified: its historical equality-era status-0 "verification" was a
tolerance artifact. This is the corrected protocol working exactly as
designed: numerical artifacts are detected, classified and gated rather than
misclassified as exact evidence. It is also direct evidence that at least one
of the eleven certificate-inconclusive historical cases cannot be natively
verified under the corrected contract, reinforcing the report046
qualification.

Per assignment section 18, a mandatory native validation case failing
independent verification stops further native execution, and section 17
prohibits expanding the matrix or modifying expectations after observing
results. Native execution therefore stopped with the matrix incomplete: six
historical cases verified including the previously blocked P08 case, one
historical case honestly inconclusive, one historical and eight synthetic
cases unexecuted. The frozen M07.9 research workload was not admitted and
remains exactly preserved at its recorded boundary: 912 completed D00 epochs,
159 complete qualified historical cases, 460 untouched reference cases, 313
incomplete jobs and 1,247 unscored D00 hours.

## 5. Disclosed driver defect

The validation driver's reference cache initially layered only the
continuation root, so six historical primaries that existed in the original
Checkpoint C root were re-executed fresh instead of being reused (0.056-0.243s
each, all status 0, all now cached and reusable). These six primary
invocations are counted, never reset, and remain within the approved 806
primary ceiling; actual cumulative native execution is now **344 primary /
346 secondary / 690 total MILPs, 96 LPs**. The layering defect is corrected
and committed (`fbe1f95`, both prior roots now layered) for any owner-authorized
future execution; no rerun was performed under this assignment.

## 6. Offline disposition record

`data/processed/phase07c-overnight-v1/validation-disposition.json`
(reconstructed by `validation-disposition.py` with zero native calls from the
retained cached responses, journals and exact arithmetic) records the full
per-case evidence above: six verified cases with certified floors, exact F
equality and minimum-adjustment equality; the artifact case's exact floor
-36449190722641975359/2^53, lock bound -4046.6730769230767 and classifications;
consumed counters; and the stop rule. The historical roots, both prior
completion manifests, the withheld-recovery seal, the activated freeze and all
protected identities remain byte-identical; the historical `phase07-final-v1`
blocker record was never touched.

## 7. Remaining owner decisions

1. **Artifact-inconclusive disposition.** Under the current gates an artifact
   case blocks the research it belongs to. The owner must decide whether
   numerical-artifact cases among the remaining 460 (frequency unknown; the
   historical sample correlates with certificate-inconclusive structure) block
   M07.9 completion, or whether an amended contract records them as explicit
   verification-inconclusive outcomes that do not block, with per-case
   publication of the classification. The second inconclusive historical case
   and the eight unexecuted synthetic controls belong to the same decision.
2. **Completion of the validation matrix** under an owner-approved revision,
   including whether the six verified historical cases plus the recovered P08
   case already establish the protocol sufficiently for admission.
3. **Budget reconciliation.** 344/346/690 actual against 806/816/1622 leaves
   462/470/932; the six defect-consumed primaries are disclosed and counted.
4. **Supervisor verification.** The corrected full-process-tree launcher is
   implemented and unit-controlled but was never exercised on a research
   worker because research was not admitted; the clean-checkout pause gate is
   active and unit-tested.

TD25's constraint-construction defect is corrected and the corrected protocol
is implemented with its acceptance machinery working end-to-end on seven real
cases; the assignment's remaining stages are blocked by the section 18 stop,
not by any implementation failure. Stop here and await owner disposition.
