# FlowCast operational monitoring specification

## Phase 06 acceptance and closure record — 2026-12-06

The owner accepts independent verdict **A — Accept**, all six resolved findings and
M06.1–M06.10 technical evidence. Primary [PR7](https://github.com/C00LOO5/flowcast/pull/7)
merged regularly at `b2ba1c484ab2eaa0f9111a5623efcb14cf14ba09`. Exact PR run47645254213
and merged-main run47645934624 passed both platforms and the required frontend, OpenAPI,
lock and Linux browser gates. The 90% combined coverage gate is unchanged.

Controlled retention verification removed only 83 approved cache/empty paths,1,171,132
logical bytes; 106 other roots, all Git internals and all accepted evidence stay.
Protected332, B71, C318 with historical-source provenance, review133, remediation154,
focused44, all13 case databases and R02 prefixes131/308/332 verify. Ledger remains55/55.
Original R02 stays parked355/355 bounded and355/672 original,840285 predictions/1420 hashes
at C16 phase3; E9 final, E10–E15 provisional. Original317 origins/full-prefix drain and
original seven-day requirements remain deferred. No accepted experiment was resumed.
TD22 is mitigated for this workload; TD23's underlying memory pressure remains unresolved.
Separate-WAL power-loss and historical neutral-observation audit limitations remain.

Final administrative closure is attested by the write-once
`data/processed/phase06-closure-v1/completion-manifest.json` **only after** the small
closure-record PR and its final-main CI pass. Exact closing PR/head/merge/run identities
belong to that seal; this source record does not substitute for those checks. No Phase07
work is authorized; await the owner's next decision after closure.

[Independent acceptance036](research/036-phase06-independent-remediation-verification.md); [formal acceptance037](research/037-phase06-formal-acceptance.md).

Earlier dated checkpoints below retain their historical scope.

## Current status - M06.10 targeted remediation, not formal acceptance

The owner accepted the independent verdict C (reject pending material correction).
H1 and M1-M4 are under the authorized targeted-remediation gate; Phase06 is not formally
accepted. Revised M06.9 execution remains complete under protocol030: R02 is parked at
355/672 original origins (355/355 bounded),840285 records,1420 hashes, C16/phase3.
E9 is finalized; E10-E15 remain provisional. All13 revised cases completed; original
317 origins/full-prefix drain and original seven-day requirements remain deferred.
No R02 resume, experiment rerun or methodology/threshold/reference change is authorized.
TD22's accepted lossless refinement/envelope remains; TD23 is residual shared-headroom
debt, mitigated for the executed scope, not permanently resolved. See
[review034](research/034-phase06-independent-review.md) and
[remediation035](research/035-phase06-targeted-remediation.md).

## Historical partial checkpoint - 2026-12-05 (superseded)

Protocol030's partial R02 now supplies six eligible E9–14 provisional seven-day windows;
required complete E9 finalization at C16 has not occurred. Observed108 feature/36 prediction
episodes are open, with no error/coverage episode; these correlated control signals do
not calibrate false-positive probability or establish model failure. Activity-zero/EWR
cohort conditions remain explicitly insufficient_support. All references, activation
times, bins, weighting, support rules, thresholds and lifecycle definitions below remain
unchanged. F-full activates January1 05Z and January P/E/U February2 05Z. Resource
recurrence147 remains open after safe pause; no manual resolution. [Report031](research/031-phase06-resource-constrained-continuation-results.md)
retains actual support, crossing populations, negative results and resource limitations.
No new real fault-detector effectiveness claim; synthetic evidence stays separate.

## Implementation precision and weighted histogram representation

Frozen weighting is implemented as a joint histogram over (zone, target calendar cell,
reference bin), with equal supported-cell mass renormalized over common cells. Per-zone
bin definitions remain distinct; do not average ordinal bin indices across unlike bins
and allow geographical changes to cancel. This is equivalent to the weighted mean of
cell JS divergences followed by a square root. Macro zone distance is separately labelled.
Counts remain correlated support, never independent statistical samples. At least two
reference rows/current one row per cell still applies; resulting sampling variability
can produce control alerts and must be reported without threshold tuning.
Threshold comparison uses canonical decimal metric values and the frozen decimal literals,
without epsilon bands. In particular .7-.6 satisfies an inclusive .10 coverage decrease.
No thresholds, windows, references or scientific forecasting definitions are changed.

Runtime resource records now retain100ms sampled database/WAL/combined high-water bytes
alongside RSS/available memory/spill. A sampled peak may miss transients. Initialization
failure records are durable failed evidence, never successful/resumable forecast runs.
The current pre-margin WAL estimate is448MiB for all runs sharing672h bootstrap after an actual
403121432-byte R02 sampled peak. Earlier64/128MiB larger-run estimates were insufficient.
Conditional limits now fit the unchanged2x/90% gate individually (R02=7.75GiB). Explicit
paused-run readmission appends policy history. This does not change statistical monitoring.

## Overnight implementation authority and storage extension — 2026-12-04

Owner accepted M06.1–M06.5 and authorized bounded TD22 refinement plus M06.6–M06.9,
with conditional experiments. Scientific/event/reference/threshold contracts below are
unchanged. ADR029 versions new lossless operational schema2; accepted schema1 remains
read-only. Selected conditional storage: smallest quarter-GiB ceiling fitting2x/90%,
floor2GiB/max8GiB (new48h=2.25,R03=3.25,R02=7.75GiB),
20GiB aggregate additional Phase06 storage,30GiB free before large admission/20GiB during.
The twofold projection margin and90% cooperative headroom remain; all memory/concurrency,
1GiB spill,100MiB logs,1GiB exports and31-day bounds remain unchanged. No experiment is
admitted solely by these ceilings. Persist the policy/projection per new run, recheck
actual monitoring growth, and stop affected workloads on infeasibility. No future approval
boundary or AGENTS.md change. Earlier pending-authority statements retain historical context.

**Version:** phase06-monitoring-v1. **Date:** 2026-12-04.
**Status:** M06.1 frozen proposed protocol for Checkpoint A acceptance. No runtime
monitor, reference summary or operational experiment has been executed in this milestone.

## 1. Interpretation and authority

All 2025/Q1-2026 operation is exposed historical evaluation. Existing scientific A/B
results retain their historical interpretation; this protocol creates separate operational
evidence, not a fresh independent test or amended scientific publication. Thresholds
below are engineering hypotheses, not validated statistical decision boundaries.

Distinguish data quality, feature drift, prediction drift, observed error degradation,
uncertainty coverage changes and operational failure. Distribution drift does not prove
model failure or causal change. No automatic retraining, recalibration, model reselection,
threshold tuning or fallback for failed ML forecasts. See ADR
[027](decisions/027-delayed-evaluation-monitoring-and-alerts.md), the
[simulation contract](operational-simulation-specification.md) and
[experiment plan](plans/phase-06.md).

## 2. Immutable reference populations and activation

All reference artifacts are new operational summaries under the run/evidence budget,
not replacements for accepted publications. Reference records include algorithm/schema,
ordered feature identities, model/transform/source hashes, eligibility cutoff, logical
activation, actual construction time, support keys/digest, counts, bins, weighting,
cohort membership and exclusions. Configuration freezes before fault execution.

| Reference | Construction and eligibility | Logical activation |
|---|---|---|
| F-full-v1 | Accepted baseline full-2025 training scope [2025-01-01T05Z,2026-01-01T05Z); shared F04 builder on completed training origins, no fit/transform changes. Calendar at each target is deterministic. Reference rows have source/feature origin in this training scope, using only existing in-scope preceding context. | 2026-01-01T05:00:00Z |
| P/E/U-Jan-v1 | Accepted B frozen full-2025 predictions with origin in [2026-01-01T04:00:00Z,2026-02-01T04:00:00Z); ML03/B05 h1/3/6/24 and U01 h1. Only available accepted outcomes released by reference cutoff 2026-02-02T05:00:00Z under timely no-fault release may enter E/U. P retains all scheduled finite predictions and availability counts. | 2026-02-02T05:00:00Z |
| F-original-v1 | Same feature construction with original Jan–Aug training scope [2025-01-01T05Z,2025-09-01T04Z), original model/cohort identities. | 2025-11-01T04:00:00Z |

January origin population uses the issuance month, not target month. Its last origin
2026-02-01T03Z has h24 target [2026-02-02T03Z,04Z); its timely outcome matures before
the cutoff. Include those February-maturing outcomes explicitly, with target-month counts.
Any unavailable or not-matured-by-cutoff outcome is excluded with a reason, never pulled
from an unrestricted future file. A later reference-construction wall time does not
authorize earlier logical activation. Before activation, show reference_not_active and
do not accumulate statistical persistence against P/E/U. The February control's first
day intentionally has no January error/prediction/coverage reference active.

No January B reference applies to original models. The November compatibility case has
training feature monitoring and availability/DST/recovery checks; prediction/error/coverage
values may be displayed descriptively but reference alerts remain reference_unavailable.
No post-issuance November evidence is backfilled as a prior error reference.

Use retained model-version-specific training activity groups and MASE scales; do not
recompute eligibility/groups from February outcomes. Cohorts: all mapped zones, each
reference borough (including literal N/A), and accepted training activity group. Report
per-zone drill-down. Do not mix model versions, horizons, model/output kinds or cohorts.
Pooled and equal-defined-zone macro metrics remain distinct. All-zero/inactive zones
remain represented, with undefined WAPE/MASE reasons and explicit excluded-zone counts.

## 3. Scheduled populations, windows and support

Forecast schedule is fixed by issuance I in [issuance_start,issuance_end), o=I-1h,
all 263 zones and configured model/horizons, regardless of prediction or target success.
U01 h1 is a separate interval population, not three additional point models. Predictions
outside the target scored period remain in the ledger as outside_period for evaluation.

Daily evaluations occur at E=00:00Z; seven-day windows are [E-168h,E). Evaluate statistical
alerts only when the full window lies within the corresponding run origin/target scope;
before that report warmup_partial_window with descriptive counters. A terminal seven-day
summary ends at exact scored_end; it is descriptive, not an extra persistence opportunity.
Nonoverlapping weekly summaries use Monday 00:00Z target/origin bounds, limited to full
in-scope weeks; boundary partial summaries are labelled partial and do not rank models.

| Monitor family | Membership and denominator |
|---|---|
| Delivery quality | Each source hour s defines 263 expected envelopes. Hourly check at s+1h+2h after inclusive same-instant arrivals. Trailing 24h uses the last 24 completed deadline cohorts. Duplicate deliveries never increase expected count. |
| Feature drift | Scheduled feature rows with origin o in [E-168h,E), original snapshot at I=o+1h; source-time grid unchanged. Missing feature is an explicit bin. |
| Prediction drift | Scheduled prediction origin in [E-168h,E); finite final prediction histogram plus separate availability/failure/clipping fractions on all scheduled keys. |
| Error/coverage | target_start in [E-168h,E) AND scored target period; target_end<=E. At actual evaluation cutoff C>=E, only eligible outcomes available<=C may score. Not-yet-released is pending. |

Persist per-window scheduled, predicted native/final/failed, target available/unavailable,
pending, rejected-only, missing-final, late, outside-period and scoreable counts; exclusions
are mutually exclusive primary reasons with optional overlapping diagnostic flags.
Outcome membership/release/finalization follows the simulation specification, including
seven-day eligibility and append-only provisional revisions. At E, a target ending at E
may score if delivered in the preceding same-instant arrival phase. No future target
flags or values enter features or earlier evaluation.

Support ID hashes version, run/spec/reference, model/horizon/cohort, origin/target window,
evaluation cutoff, native/final mode, aggregation, exclusion rule and sorted member keys.
Keep a membership representation (keys/reasons or reproducible ledger query plus immutable
cutoff), not only the digest. Every summary exposes numerator/denominator and zone/hour
counts. Window revisions carry parent revision, triggering cutoff and changed support.

Minimums: group distribution/error diagnostics >=1000 valid relevant rows AND >=144
distinct origin hours for feature/prediction, target hours for error; per-zone diagnostics
>=144 valid hours on >=6 distinct New York dates; U01 group coverage >=1000 complete
finite triples with eligible outcomes AND >=144 distinct target hours. A missing feature
is a valid histogram category, but an invalid snapshot is not a valid feature row.
Prediction histograms use finite predictions; unavailable rows still enter the separate
scheduled-denominator diagnostics. Sparse groups that miss support remain insufficient_support.
Per-zone metrics are diagnostic only, avoiding hundreds of independent alert streams.

MAE/RMSE/WAPE/MASE/signed error reuse accepted formulas (signed=prediction-actual).
Persist ML03/B05 paired final common support and separate own-support/native/final
diagnostics. Retain all scheduled keys so failures cannot disappear through intersection.
MASE scales stay frozen and version-specific; zero scale/zero actual sum/empty support
remain null with reasons, with no epsilon. Quantile pinball/width/coverage/crossing use
accepted raw/constrained/final semantics; no citywide summed interval or calibration.

## 4. Calendar/geographical adjustment and histogram construction

Freeze these F04 sentinels, each with its accepted dtype/units:
lag_origin_0, rolling_mean_24, rolling_fraction_24 and geo_city_lag_0. Record missingness
per sentinel; no new feature or target-derived encoding. Prediction sentinel is final
ML03 prediction per horizon; B05 distributions are descriptive comparators. U01 coverage/
width/crossing remain separate uncertainty diagnostics. Future feature expansion requires
a new monitoring version, not automatic scanning/tuning.

For each numeric sentinel/model-horizon and zone, derive bins only from that reference's
finite values. Nearest-rank q10…q90 (sorted value at ceil(n*p), 1-based), unique ordered
internal edges; intervals (-infinity,e1],(e1,e2],…,(ek,infinity). If finite values are
constant c, use x<c, x=c, x>c. Add a separate missing bin; do not replace missing by zero.
No finite reference values: use missing/finite categories and label numeric distribution
unsupported; retain missingness diagnostics, no numeric drift alert. All bin edges and
constant rules are materialized and hashed. No epsilon/pseudocount smoothing.

Stratum is (zone, target New York weekday/hour) for both origin features and forecasts
at the monitored horizon; preserve offsets/DST flags in evidence even though hour-of-week
is the calendar stratum. Build per-stratum relative-frequency histograms. Reference cell
needs >=2 rows and current cell >=1; common supported cells receive fixed equal weight
1/(number of cohort zones *168), renormalized over common cells for both populations.
Require common-cell weight coverage >=0.85 and the row/hour minimums before a group
distance can alert; publish excluded strata/weight. This prevents a different observed
zone/calendar mix alone from being called drift. Full-2025 includes seasonality beyond
Q1; that remains a disclosed reference limitation, not a hidden season correction.

Autumn repeated hours retain distinct UTC rows and unavailable counts; spring omits
nonexistent local labels. The common-stratum coverage and missing bins disclose those
effects. Repeated city aggregate features across zones are not independent samples.

For common normalized histograms p,q and m=(p+q)/2, distance is
sqrt((KL2(p||m)+KL2(q||m))/2). Zero terms contribute zero; skip zero mass terms explicitly.
Distance range [0,1]; a constant reference and shifted current value are still representable.
Compute bounded summaries, not unbounded feature cubes. Support counts are not effective
independent sample sizes. No repeated p-value/significance or causal claim is made.

## 5. Error and coverage reference adjustment

At current scored support, match each (zone,target local weekday/hour) to the same
model/horizon reference cells with >=2 scored reference rows. Require >=85% of current
otherwise-scoreable rows retained by this matching, plus group support minimums.
Compute current MAE on matched rows; reference MAE is the average of each matched row's
reference-cell mean absolute error. Thus current calendar/zone membership weights both
sides identically. Report the unadjusted accepted-formula MAE separately. Apply thresholds
to the adjusted matched comparison, never compare different support silently.

Coverage comparison analogously uses each matched row's reference-cell empirical
inclusion rate versus current final U01 interval inclusion, with the triple/outcome
minimums. Report empirical nominal-80% gap descriptively, interval width/pinball and
availability. The reference is empirical, not assumed 80% calibration. Quantile crossing
uses all finite raw triples and a separately identified target-available population.
No averaged macro pinball field is invented from the deferred legacy reporting output;
new operational per-zone values can be aggregated explicitly without changing TD-16.

## 6. Threshold comparisons, persistence and resolution

| Condition | Warning | Alert |
|---|---|---|
| Hourly overdue fraction | >0.01 | >0.05, or >0.01 for three consecutive hourly deadline cohorts |
| Feature/prediction JS distance | >=0.15 | >=0.25 |
| Adjusted MAE increase | relative >=0.20 AND absolute >=1 pickup/hour | relative >=0.30 AND absolute >=2 pickups/hour |
| Adjusted U01 coverage decrease | >=0.05 (five percentage points) | >=0.10 (ten percentage points) |

MAE relative increase=(current-reference)/reference when reference>0. If reference=0,
report relative value null/zero_reference and satisfy the relative condition only when
current>0; still require the absolute threshold. No epsilon. Negative improvement never
breaches. Coverage drop=reference-current. JS equality breaches; overdue equality does not.

Statistical condition needs two consecutive eligible daily window ends, 24h apart, at
or above its level. First breach creates pending evidence. A second warning-level
breach opens warning; two alert-level breaches open/escalate alert. A single high breach
can continue a warning streak but cannot invent two alert-level breaches. Existing alert
severity stays latched until resolution, rather than oscillating on one lower reading.

Unsupported, not-active, absent, failed or skipped evaluation records unknown and breaks
the pending consecutive-breach streak; it never counts as healthy or resolves an open
alert. No-value UI state must distinguish these reasons. Two consecutive eligible daily
evaluations below warning resolve statistical conditions. Because windows overlap, this
is engineering persistence, not two independent statistical confirmations.

Delivery warning opens at its first >1% cohort; >5% opens alert immediately, or the third
consecutive >1% cohort escalates. Two consecutive <=1% cohorts resolve. At 263 zones,
three overdue keys breach warning and 14 breach immediate alert. Retain 24h summaries
as context; they do not supply a second independent persistence stream.

Invalid payloads/keys/masks/conflicting duplicates raise immediate data-quality alert;
quarantine them. Artifact/snapshot/DB integrity failures additionally block run mutation
and require verified recovery before resolution. Individual model inference failure
raises immediate operational alert and publishes failed status, with no ML fallback;
next two successful scheduled jobs of that key can resolve. Worker heartbeat missing
for >30 wall seconds raises operational alert; a live worker updates heartbeat every
<=5s outside heavy admission. Resource breach requests pause; resolve only after safe
resource checks and explicit successful resume. Log actual wall time separately from
simulated detection time. These latency thresholds are engineering checks, not guarantees.

During a running phase when data is unchanged, heartbeat/health remain actual-time
checks; a deliberately paused worker is not failed. All operational failed attempts
remain visible even after recovery. No statistical alert is substituted for data quality.

## 7. Late evidence, finalization and alert lifecycle

At each daily evaluation and terminal/finalization boundary, recompute affected provisional
windows from eligible truth available at current C, append revisions only on changed
support/values. Revision-triggered condition changes are recorded now, not backdated.
Only the once-daily primary observation at a distinct scheduled E advances statistical
persistence; revisions of an old E cannot count as new consecutive observations or
erase prior streak/alert decisions. A late revision improving an open condition is
evidence, not automatic resolution without subsequent healthy primary observations.

At E+7d, after same-instant deliveries, compute final revision and seal the window.
Later outcomes remain recorded/unscored; no finalized revision replacement. Alert history
is append-only and links to the exact evidence revision used at each decision.

Condition key=(run, monitor version, family, sentinel/statistic identity, model/output,
horizon, cohort). Each feature sentinel has its own identity, so separate feature
conditions cannot overwrite one another. States:
pending, open, resolved; acknowledgement is orthogonal and does not resolve a condition.
Persist severity, first/last breach, evidence IDs, transition sequence, actual and simulated
times, acknowledgement command/note, resolution reason and recurrence parent. A new
post-resolution breach starts a new episode; preserve prior acknowledged/resolved episode.

Suppression is an orthogonal human-reviewed command with reason (1–500 characters),
expected revision and expiry in (current virtual time,current+7d], mandatory and bounded.
It hides attention emphasis only; evaluations, breaches and transitions continue to be
recorded. Expiry is applied before alert presentation at the next monitor boundary;
an ongoing open condition reappears immediately without requiring new persistence.
Acknowledgement is durable and never silently inherited by a new recurrence episode.
Suppression has no automatic external notification side effect. Integrity-blocked runs
cannot be resumed by acknowledgement or suppression alone.

Human actions: inspect provenance/support, acknowledge, suppress with expiry, pause/stop,
or explicitly resume after safe checks. Different scientific/reference/threshold choices
require a new approved version/run. No model or accepted publication changes.

## 8. Reporting and verification

Freeze thresholds/scenarios before executing faults. For each family report all control
alerts, false-alert episodes, missed expected detection, simulated detection delay,
actual processing time, recovery, support loss and unscored/right-censored outcomes.
Do not exclude failed requests/attempts from reported feasibility. No threshold tuning
against the declared scenario matrix; a poor detector is a valid negative result if
the implementation matches the protocol. New methodology needs owner approval.

Synthetic known-shift fixtures verify JS, constants, missing bins, calendar weights,
support boundaries, equality comparisons, zero-reference MAE and alert transitions.
Hand-calculated metric fixtures and accepted metric functions verify delayed scoring.
Crash tests verify immutable window/alert revisions. Real controls establish behavior
on exposed history only. See the Phase 06 plan for bounded execution and acceptance.

## Continuation admission estimate correction — 2026-12-04

Accepted caps remain allocated from the historical v4 capacity policy; revised estimates
cannot automatically enlarge them. Read-only R02 measurement at131 origins reconciles
942772224 bytes/230169 pages/freelist0. The earlier short-workload estimate predates the
retained outcomes_status index and understates mature association storage. Admission v5
uses rounded-up1156 bytes/prediction including outcome/table/index allocations and1070000
bytes/evaluation revision, retaining full monitoring/WAL allowances and the2x margin.
R02 projects7688503892>90%-of-approved7.75GiB7489349222; resume/readmission reject without
mutating policy history or predictions. No storage layout/index/precision/durability,
model/reference/statistical threshold or memory/concurrency change. Original v4 manifests
remain historical evidence. See report028/component/projection evidence. Owner approval
is required for any future ceiling change; none is made. M06.9 remains incomplete.

## Resource-constrained M06.9 amendment — 2026-12-04

The owner explicitly authorizes adopting and executing the prospective
[protocol030](research/030-phase06-resource-constrained-experiment-protocol.md) and
[ADR030](decisions/030-resource-constrained-operational-experiments.md) within its bounds.
Original contracts/history remain preserved. R02 birth config is unchanged; persisted
bounded continuation stops at February16 00Z/phase3 before forecasting, after due-window
finalization. Primary14 scored days/336 origins plus19 auxiliary origins, separate
right-censored windowed publication, never original28-day completion. Seven eligible
daily windows E9–15 and E9 final C16 retain exact reference/support/persistence/deadlines.
Shared12h h1/h3+U01 control/fault cases, exact parameters and exclusions are prospective.
R02 cap7.75GiB/aggregate20GiB unchanged; minimal2.5GiB revised-fault caps are conditional
owner-authorized within8GiB maximum, no memory/concurrency change. No silent scope
extension, fabricated terminal state, new scientific definition or M06.10 authority.


### Execution status note — 2026-12-05

R02 now retains all seven eligible E9–15 windows, each provisional; zero complete
seven-day windows finalized because C16 has not been reached. Frozen reference/threshold/
activation/support definitions remain unchanged.108 feature/36 prediction episodes open;
no error/coverage episodes. Resource recurrence148 open after147 healthy-resume resolution.
This control behavior does not establish model failure or detector effectiveness.
[Report032](research/032-phase06-memory-retry-results.md) records values and limitations.
No retrospective threshold tuning, premature finalization or automatic model action.


## Protocol030 execution evidence - 2026-12-05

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

This execution record changes no frozen contract, method, eligibility, threshold or
resource policy. Exact actual results and limitations: [report033](research/033-phase06-revised-operational-protocol-results.md).


## M06.10 targeted durability correction - 2026-12-06

Each new monitoring evidence revision and its non-zone alert observation commit in the
same run transaction. The alert observer joins the caller transaction, or owns its own
when invoked independently. A rollback/process exit before commit exposes neither side;
retry after a committed pair does not advance persistence again. Identities, schema,
thresholds, primary/revision/finality rules and recurrence remain unchanged. Previously
committed suppression IDs/hash equivalence are resolved before moving-clock validation;
returning the original result never reactivates an expired live suppression. No historical
DB repair is implied. [ADR031](decisions/031-monitoring-and-command-transaction-boundaries.md)
and [report035](research/035-phase06-targeted-remediation.md) describe scope and evidence.
