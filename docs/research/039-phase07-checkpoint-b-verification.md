# Phase 07 Checkpoint B implementation and bounded verification

**Date:** 2026-12-06. **Authority:** owner accepts M07.1 and authorizes M07.2-M07.6,
fixed synthetic/development pilots and local commits only. The owner additionally permits
5s secondary MILPs only, with one revised-limit retry per affected case. No final Q1/
503h sensitivity experiment, API/dashboard, independent review, push, merge or cleanup.

**Disposition:** implementation and bounded technical evidence are complete for review,
subject to final verification records below. Checkpoint B acceptance remains **incomplete
pending owner disposition of TD-24**: an interrupted-pilot recovery bug repeated24 LP
checks, reaching96 actual against the approved72-call limit. The overrun is not erased
by its cache/budget fix. No correctness or benchmark improvement requirement is relaxed.

## 1. Starting identities and protected scope

Started clean development/phase-07 at9a034b908f491366de0bb9a193463085a3520b78;
main/local origin remain1fcde7b3f70ad9dff40db1b39d60e884efcc00e8. Live remote identity
remains unverified under the accepted DNS limitation; no external Git action occurred.
M07.1 completion SHAfe9208c7c058c22b2f12605c850cb00359f59b3258402cf229c3dd5d28b203d8 and
all24 applicable members verified before changes. Phase06 seal remains
452b1a80558bed6150fadad44acbed208274da2dd0f7049b8dbeee09eb860a56,261 members under its
versioned-source contract. Training ledger remains55/55 at
293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d.

Pre-edit snapshot663 files includes the prior protected651 and all M07.1 evidence files;
hash pass26.970s. Final verification accounts for authorized documentation through original
Git identities, never by rewriting historical manifests. Source/test additions do not alter
accepted forecasting modules, models, reference/geometry, catalog, raw/canonical inputs,
operational databases or parked R02. Locks and saved statistics remain unchanged.

## 2. Implemented architecture and milestone dispositions

| Milestone | Implemented capability | Technical disposition |
|---|---|---|
| M07.2 | Frozen validated scenarios/references/epochs/forecasts/outcomes/provenance; retained SQL projections and saved B01 adapter | Synthetic mutation/malformed/version/zone/time tests and real development/DST reads pass |
| M07.3 | P01 static, P02/P03 Hamilton targets and constrained largest-surplus/deficit transfers | Hand examples, conservation/budgets/ties/zero behavior and full development execution verified |
| M07.4 | Lazy exact streams, final-vector recomputation, independent enumeration and sparse SciPy MILP/LP | Proof correspondence and numerical/exact distinctions verified; original timeouts retained; revised-limit retries pass |
| M07.5 | P07/P08 rearranged q50/q90 and S01 q10 sensitivity through the same engine | Complete-triple/clipping/crossing/availability tests; real q50/q90 development evidence; no final q10 matrix |
| M07.6 | Separate outcomes/H01, complete support, exact metrics, aliases and immutable partition publication/restart | Unit/readback and bounded real publication evidence; TD24 scope exception requires owner review |

Modules under src/flowcast/decision: contracts/settings, inputs, policies/optimization,
verification/fixtures, simulation/evaluation, artifacts/resources. The application adds
only flowcast_app.decision.decision_sources, a catalog adapter; no endpoints or runner
integration. Existing frozen inference is not duplicated or called to train. Root science
needs no FastAPI/Pydantic; catalog-oriented pilots use the already installed isolated backend
environment. SciPy1.18.1 is accessed lazily and explicitly, with bundled **HiGHS1.12.0**.
No package or dependency-lock change.

## 3. Exact arithmetic and algorithm correspondence

Forecast binary64 values become exact Fraction values; scenario decimal strings remain
exact decimal rationals. Saved means are summed without floating reduction. Half-up C,
Hamilton remainders/ties and R are exact. Original reference C=4050,R=1012,lambda=1/10.
Training-only full-2025 preflight gives C=4163,R=1040; no Q1 decision or outcome was evaluated.

Two bounded heaps lazily merge recipient gains descending and donor losses ascending,
then zone ID and stream depth. Only exact strictly positive net gains are accepted.
No accepted recipient becomes a donor. Independent final-vector checks enforce int64
integers, conservation, nonnegativity, adjustment and exact served/objective values.
Canonical comparison tolerance is zero. Complexity remains O(n+R log n) comparisons/O(n)
live storage, separate from rational bit cost. No per-unit dense matrices or premature
forecast rounding. P04 and P06 share one physical decision/vector and explicit aliases.

Final real canonical population881 calls has median5.6222ms, p95 25.0265ms and maximum
48.2699ms; exact values/timing populations belong to the workload ledger and final analysis.
These are measured original-model development calls, not Q1 runtime guarantees.

## 4. Independent synthetic and solver verification

Fixtures.json was written before execution:32 analytical/adversarial and16 seeded cases,
48 total, n<=4,C<=8. Direct composition enumeration uses no production marginal streams.
Every case matches canonical primary objective and minimum adjustment exactly. Tests cover
zeros, binding/nonbinding budgets, fractional/very large/tiny forecasts, tied recipients/
donors, alternative optima, invalid inputs and deterministic repetition. There are at most
165 capacity compositions per largest fixture before adjustment filtering.

The recorded synthetic run executes48 primary MILPs,48 secondary MILPs and48 LP relaxations.
All96 MILP stages are independently feasible/numerically agreeing, all48 LP bounds pass.
Exact objectives match94/96; allocation identity88/96. The two exact-objective mismatches
are the intended sub-tolerance tiny-positive case, not equivalent exact optima. Other
alternative vectors are not substituted into canonical results. Oracle equality establishes
the exact answer independently of float solver status. Malformed/false-success/nonfinite/
fractional/constraint/exception/time-limit cases are tested without extra real solver calls.

Sparse reference dimensions for263 zones:789 variables/263 integer,791 matrix rows with
forecast bounds,1,054 logical constraints. Bounds s<=min(d,C) are equivalent because s<=x<=C;
this avoids enormous redundant float bounds for valid extreme forecasts. Actual adjustment
never comes from a. Independent numeric residual/integrality tolerance1e-7 and objective
agreement1e-6+1e-9*abs(F) remain unchanged. LP primal constraints/objective are checked too.

## 5. Real reference failures, amendment and recovery

The original fixed repetition attempt timed out in a secondary at2s. Primary exact F/A
matched canonical but x differed. A justified refinement caps secondary total adjustment
by its independently verified primary incumbent; a better secondary solution cannot
require more adjustment. It does not constrain individual zones or perturb the objective.
A first-development B05 diagnostic and the full repeated population then passed. This
diagnostic was not the same input as the first timed-out q90 case; both actual records stay.

The first24h pilot later encountered a different2s secondary timeout. Later pilots stopped.
After explicit owner approval, primary remains2s and secondary becomes5s. Exactly one
revised-limit retry per affected input was executed:

| Affected policy/target | Primary seconds | Secondary seconds | Result |
|---|---:|---:|---|
| P08,2025-11-03T11:00Z |0.289694|1.922611|Verified optimal, exact F/minimum A match |
| P05,2025-11-04T03:00Z |0.512185|2.999351|Verified optimal, exact F/minimum A match |

No timeout/feasible incumbent is accepted as verified optimality. No5s timeout occurred.
The successful repetition publication contains16 fixed cases plus16 deliberate repeats,
64 reference stages:64 exact objectives/adjustments,0 canonical-vector identities.
This shows why solver alternative vectors are not a canonical allocation convention.

Recovery binds73 retained pilot reference records to fixed chronological epoch/policy
slots, exact forecast/scenario identities and recomputed canonical vectors; each identity
must match. The failed slot is replaced only by its explicit owner-authorized retry result.
The original reference-attempts-before-retries.jsonl and recovery basis hash remain.
Completed prelude allocations are read rather than recomputed/stored twice. Unpublished
partial allocations were recomputed and counted as actual calls, not cached reads.
Earlier failed repetition's per-case successes retain ledger statuses; its in-memory
partial diagnostic list was not published. The complete repeated population supplies fresh
structured checks; this limitation does not erase the original attempts.

## 6. LP scope exception and correction

The resumed pilot erroneously reran the already-completed24 real LP checks. Actual LP
count is96 (48 synthetic+48 real), **24 above the approved72-call limit**. They were real
calls, not cached reads, and remain in the ledger. This is a process/scope defect, not
evidence of an altered optimum or a reason to reinterpret the approved budget retroactively.

The completed24 unique real LP results now have a per-case cache bound to exact forecast/
scenario identity. A pre-call budget check counts every started call, including failed/
interrupted calls; exhausted budget rejects work before invoking a solver. A test proves
repeat reads do not invoke LP again and bad cached bounds are rejected. No further LP
calls are made. TD24 records the fixed implementation and outstanding owner disposition.

## 7. Causality, masks, hindsight and publication

Forecast SQL explicitly projects no actual/target mask fields from retained evaluation
files. Artifact digests/size/mtime signatures, version gates, h1 identity, all263 zones,
baseline policy and finite/missing semantics are validated. Saved statistics are never fit.
Native/fallback/bundle metadata is preserved; U01 raw/constrained/final values, crossing
and availability are retained as lossless metadata and bound into input identities.
Underlying accepted forecast publications are referenced, not duplicated.

Outcomes are separate frozen objects and join only after immutable decisions and target
completion. Future-outcome mutation cannot change decisions. Fall DST uses25 scheduled
hours,23 complete scored epochs; two ambiguous UTC hours retain null outcomes. No zero
imputation, compression of elapsed time or hindsight-selected zone subset. Cross-year
logical gates and missing forecasts/targets are tested. H01 has a separate noncausal entry
point; synthetic nontrivial regret and violation checks pass. No real final H01 experiment.

Allocations are int64 Parquet; epochs preserve rational numerator/denominator strings;
evaluation/support and ledger metadata are lossless JSON. Exclusive reservations and
partition completion markers precede a manifest-last publication. Hash/readback, exact
decision identity, aliases, duplicate detection, interruption and configuration-mismatch
tests pass. No mutable decision database. Pilot publications bind the original M07.1
protocol identity; owner amendments and actual execution source snapshots are separate.

## 8. Bounded resource pilot and development results

The first24h attempt was incomplete after62.620s because of the secondary timeout; no
completed day publication was claimed. After the approved retry/cache recovery the pilot
completed in57.523s, all24 epochs scoreable, with16 completed optimizer allocations reused
from the fixed prelude. The original failed attempt remains. Worker native peak during the
failed pilot236,089,344 bytes, minimum available6,343,766,016; no memory/storage guard breach.

The remaining six days executed in fresh bounded sequential workers:22.647,23.111,22.780,
22.673,23.986 and71.624 seconds respectively. The last includes full publication completion/
readback. All168 development epochs are common-support scoreable. There are1,176 physical
decisions/309,288 allocation rows versus1,344 logical policy epochs. Development publication
size20,222,907 bytes; DST publication2,652,528 bytes. Sampling may miss transients; native
worker peaks and regression process-tree samples are separately retained. TD23 is not fixed.

| Logical policy | Served proxy | Pooled coverage | Realized utility | Adjustment units |
|---|---:|---:|---:|---:|
| P01 static |523795|0.526643086|523795.0|0|
| P02 B05 proportional |550623|0.553616961|539172.0|114510|
| P03 ML03 proportional |552196|0.555198514|540965.3|112307|
| P04/P06 ML03 exact (one physical policy) |541918|0.544864628|538950.9|29671|
| P05 B05 exact |543939|0.546896617|540318.1|36209|
| P07 q50 exact |541703|0.544648459|538697.5|30055|
| P08 q90 exact |534604|0.537510859|531673.3|29307|

Denominator994,592 observed proxy requests; allocated capacity680,400 over168 hours.
ML03 proportional outperforms ML03 exact by10,278 served proxies and2,014.4 realized utility.
B05 exact exceeds ML03 exact utility by1,367.2. q90 underperforms q50. These negative results
are retained without tuning dates/scenarios/quantiles. Exact optimization of planning F
does not guarantee best realized J. No real unmet-demand, additional-trip or causal claim.

## 9. Execution accounting, projections and final-freeze boundary

The workload journal distinguishes segments, canonical calls, repeats, enumeration,
primary/secondary MILPs, diagnostics and LPs. Actual verification:929 specialized calls,
48 enumeration calls,178 primary MILPs,178 secondary MILPs and96 LPs. Two secondaries timed
out under2s; their owner-authorized5s retries passed. Failed/interrupted regression jobs
are separate from optimizer calls. Unit-test operations are synthetic regression evidence,
not extra research candidates or forecasting fits. No training ledger charge is allocated.

The future unique research matrix remains18,340 specialized calls/9,304,940 physical rows.
Preserving fixed cases after actual verification repetitions implies a proposed cumulative
reference envelope798 primary/1,596 total MILPs,18 primary pairs above780/1,560. This
proposal requires owner approval in the final freeze; no fixed cases are dropped. Unique
LP population remains72 with24 historical extra repeats and no new final LP requirement.

Original-week timings/storage are extrapolation inputs, not Q1 measurements. Full-2025
capacity/budget are about2.8% higher; forecast shape/native solver work can differ. The
proposed final freeze must retain all periods/scenarios/policies/reference keys, account
for actual prior wall time, use sequential300s workers and unchanged3GiB headroom/RSS/
1GiB retained/1GiB spill/3GiB aggregate/30-20GiB disk/4h controls. Larger runs are not
admitted merely because simple projected arrays fit. Projections and final numerical
budgets are retained as a **proposal**, not activated configuration. No Q1 outcome was used
to tune or select a scenario, and no final decision outcome was generated.

## 10. Regression, integrity and completion records

Fresh root scientific regression before the secondary amendment:404 passed/93.72% combined
statement+branch coverage/138.532s supervised. Current-source scientific shard in the
backend environment:406 passed/140.49s pytest,141.846s supervised. Targeted tests separately
verify the amended limit, LP cache/budget and nontrivial quantile/hindsight behavior.

The initial combined and backend-only sandbox runs each hit300s. A minimal Windows asyncio
event-loop creation hangs inside the sandbox and succeeds outside it in0.254s, before app
code. Only the two identified owned diagnostic processes were stopped. Backend verification
therefore runs natively outside that restriction with the same resource/time limits.
The full scientific/backend population is combined for the unchanged90% coverage gate;
interim shard percentages are not acceptance substitutes. No frontend or wire-schema
implementation changed; browser/frontend reruns and hosted CI are not claimed.

Final native backend/shard-combined coverage, independent metric checks, exact protected
proofs, storage inventory, local commit identities and completion seal are recorded in the
closing subsection and ignored completion manifest after execution. No historical evidence
is overwritten, no cleanup occurs, and no active job is left intentionally running.

### Closing verification

Native backend237 tests pass in119.21s pytest/121.6205s supervised; scientific406 tests
pass in140.49s pytest/141.846s supervised. Combined643 tests meet the unchanged90% gate
at92.5268187145% (94.2451154529% statements,87.0468277946% branches). Both coverage
shards and their original data are retained. The independent metrics reconstruction
passes7056 exact aggregate checks across1176 decisions and verifies geographic totals.
Among32 fixed reference alternatives,29 change realized utility, ranging from-34 to+33;
primary planning equality does not imply realized-outcome equivalence.

The retained final-freeze proposal estimates8705.255 research seconds, or11281.253 seconds
including25% margin and399.685 seconds of prior recorded optimizer segments. These are
extrapolations, not measured Q1 wall time; nested call durations are not added as if they
were independent elapsed segments. Estimated retained publication/evidence675515708 bytes,
twofold projection1351031417 bytes. It remains inactive and requires owner approval of
the proposed798/1596 cumulative MILP envelope and disposition of the LP scope exception.

Final protected pass35.632s:660/663 snapshot files remain byte-exact; three authorized
historical documentation revisions verify from original Git checkout identities. M07.1
has5 current source identities+8 authorized historical documents and all11 evidence members
unchanged. Phase06 retains256 current+5 versioned-original members,261/261; neither seal
is rewritten. Training ledger remains55/55 with its original SHA. Lockfiles, catalog,
saved models/statistics, geography, accepted inputs, operational databases and R02 match.

Storage inventory34.212s measures19266014493 logical bytes/114297 regular files, excluding
7935 links/junctions without following them; no errors. data/tmp4050020176,
data/processed2751737969, data/operations8273146650, data/raw1020725312,
data/reference4901331, root environment683082759, apps737089056, Git1665075912 bytes.
Free disk60452143104 bytes. This is a point-in-time inventory before final small reports/
commits, not a physical-disk allocation claim. No deletion candidates, no cleanup,
estimated/actual recovered space0 bytes. Exact inventory is storage-inventory-final.json.

Reproduction entry points are scripts/verify_decision_checkpoint.py with fixed stages
synthetic, repeat, dst, pilot and week --day 1 through6. The retained source snapshots,
commands, input identities and ledger are authoritative for original attempts. Regeneration
requires a fresh configured destination and owner authorization; this is not an implicit
retry or permission to overwrite evidence. Regression used existing root/backend
environments, unique ignored basetemp directories and retained run-regression.py supervisor.
Final Ruff check/format pass327 files. All tool jobs have exited; completion sealing also
checks the existing host ownership lock. Local commit identities and the completion
manifest member count/SHA are delivered with this report; no Checkpoint C work starts.

Implementation milestone commit: aa7201c (Implement exact capacity decisions and bounded
verification). The final documentation commit is recorded in the completion manifest.
Closing lock probe succeeds without DB writes; all assignment tool sessions have exited.
Training ledger charges recompute as3+52=55. New Checkpoint B evidence before final seal
is29988148 bytes; final manifest reports its exact inventory rather than this earlier size.
Documentation checks cover103 Markdown files/553 relative links with no broken targets.

Checkpoint C is **not authorized or started**. Core technical evidence is available for
owner review, but B remains incomplete because of TD24's historical LP overrun. Required
owner decisions are disposition of that exception, B acceptance/C authorization, and later
approval of the final execution freeze. No timeout or feasible incumbent closes a gate.
