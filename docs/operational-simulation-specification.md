# FlowCast operational simulation specification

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

Prospective protocol030/ADR030 is implemented; it does not change the frozen event,
forecast, availability or deadline definitions below. Same R02 is paused February14 01Z/
phase0 at308 origins after the3GiB available-memory guard,47 short of its355 bound.
The original monthly birth configuration remains unchanged. No derived completion,
reservation parking, new C12/fault admission, guard relaxation or extra retry occurred.
All1232 publications and original information-set checks pass. The observed cooperative
pause completed the in-flight evaluation; no hard wall-time cancellation is guaranteed.
[Report031](research/031-phase06-resource-constrained-continuation-results.md) separates
actual evidence from unexecuted requirements. Earlier implementation authority is scoped
to its assignment, not a permanent approval-boundary change. M06.9/C remain incomplete.

## Overnight implementation authority and storage extension — 2026-12-04

Owner accepted M06.1–M06.5 and authorized bounded TD22 refinement plus M06.6–M06.9,
with conditional experiments. Scientific/event/reference/threshold contracts below are
unchanged. ADR029 versions new lossless operational schema2; accepted schema1 remains
read-only. Selected conditional storage: smallest quarter-GiB DB+WAL ceiling satisfying
twofold projection/90% headroom, floor2GiB/max8GiB; new48h=2.25,R03=3.25,R02=7.75GiB,
20GiB aggregate additional Phase06 storage,30GiB free before large admission/20GiB during.
The twofold projection margin and90% cooperative headroom remain; all memory/concurrency,
1GiB spill,100MiB logs,1GiB exports and31-day bounds remain unchanged. No experiment is
admitted solely by these ceilings. Persist the policy/projection per new run, recheck
actual monitoring growth, and stop affected workloads on infeasibility. No future approval
boundary or AGENTS.md change. Earlier pending-authority statements retain historical context.

Projection revision phase06-compact-projection-v4 budgets448MiB WAL before2x for all
workloads sharing the672h bootstrap. R02 sampled403121432 WAL bytes, superseding historical v2's
128MiB estimate based on an R04 point sample. Monthly twofold7276722508 bytes selects
7.75GiB;7.5GiB fails90% admission. Existing mutable paused runs require explicit
operator readmission with append-only parent-linked policy history; birth policy stays.
Completed R04 retains its original2GiB birth policy and unmeasured WAL peak limitation;
its point sample does not justify a128MiB future peak. A new full48h workload selects2.25GiB.
Subsequent resource evidence retains100ms sampled DB/WAL/combined peaks. This revises
an estimate, not the limits, scientific protocol or durability. Initialization failures
retain their sampler evidence and fail explicitly; incomplete source preparation is not
a resumable forecast run.

## Checkpoint B implementation status — 2026-12-04

M06.1 is accepted. M06.2–M06.5 are locally implemented in flowcast_app.operations.
A forecast job is one origin/horizon batch containing ML03 and B05 zone rows and
optional U01 h1 triples. Snapshot evidence retains its original cutoff; retries verify
completed results and never substitute later history. Services and headless hosts share
ownership/heavy admission; metadata/pause/stop clients do not create an inference host.
See [verification026](research/026-phase06-operational-foundation-verification.md).
Future monitoring/dashboard sections remain unimplemented; frozen semantics are unchanged.

**Version:** phase06-simulation-v1. **Date:** 2026-12-04.
**Status:** M06.1 design complete for owner acceptance; only Checkpoint A authorized.
Normative future behavior, not implemented or measured runtime behavior.

## 1. Scope and authority

Forecast unreconciled recorded fulfilled Yellow Taxi pickups per mapped zone-hour,
IDs 1–263 including Newark, excluding 264/265. Preserve canonical sources, masks,
accepted estimators/transforms/F04 features, U01 semantics and 55/55 training ledger.
No live TLC ingestion, historical physical issuance, latent-demand claim, new data,
training, calibration, model reselection, publication regeneration or Phase 07 work.

ADRs [024](decisions/024-local-simulation-architecture-and-sqlite-state.md),
[025](decisions/025-operational-events-clock-and-availability.md),
[026](decisions/026-operational-predictions-checkpoints-and-recovery.md),
[027](decisions/027-delayed-evaluation-monitoring-and-alerts.md) and
[028](decisions/028-operations-api-ui-and-local-controls.md) extend accepted ADRs 013–023.
The [monitoring specification](operational-monitoring-specification.md) owns reference,
window, outcome-scoring and alert mathematics. The [plan](plans/phase-06.md) owns exact
experiments, verification and authority checkpoints.

## 2. Components and reuse

One native loopback application host, one controlled simulation worker, one active run,
one heavy operation globally. A headless host uses the same runner/state contracts.
HTTP and headless hosts contend for the same held workspace OS lock; only the winner
can own heavy resources. The app host uses existing shared admission for simulation,
computed forecasts and analytical reads. No second application worker or headless
process can independently admit work in that workspace. Index active-run reservation
is transactional under that host lock; PID metadata is diagnostic, not authority.

Reuse validated Observations source reads, UTC/New York helpers, Registry frozen loading,
ml_inference.inference_features/predict/predict_quantiles, saved B05 summaries, metrics,
resource admission, API contracts and frontend components. Do not call Stage C fit/
publication orchestration. Do not use Forecasts.compute unchanged for faulted history:
its source-time-only repository must be replaced by the operational history adapter.
No generic forecasting framework or new feature implementation.

Proposed small operational modules separate configuration/events/clock, SQLite state,
history/snapshots, scheduling, evaluation and monitoring. Placement must preserve frozen
source fingerprints; do not edit accepted engine files merely to attach orchestration.
Exact filenames are routine implementation choices, not a new architecture gate.

## 3. Identity, serialization and configuration

All protocol timestamps are UTC integer microseconds in durable state, RFC3339 Z in
JSON; origin/target labels are exact hours. Local displays use America/New_York with
offset, never host timezone. All intervals are half-open unless a deadline says inclusive.
Canonical hashing uses UTF-8 sorted-key compact JSON, no NaN/Infinity, integer counts,
explicit nulls, normalized UTC timestamps and a version/domain prefix. Store protocol
version with every digest. Arrays use canonical zone/time order and explicit finite/
null encoding; native float bytes alone are not a cross-platform digest contract.

| Identity | Definition |
|---|---|
| source_event_id | SHA-256 of event-v1, canonical publication digest, partition digest, baseline policy, zone_id and source interval start. Delivery/scenario fields excluded. |
| payload_digest | Hash of delivered immutable payload, including counts/source masks/local label/policy and source identity. A corrupted variant retains its claimed source identity but a different payload digest. |
| delivery_id | Hash of scenario identity, source_event_id, delivery ordinal and payload variant identity. Stable for retry/recovery; duplicates have distinct delivery ordinals. |
| scenario_id | Hash of frozen scenario parameters, seed version and intervention definition. |
| simulation_spec_id | Hash of logical period/model/reference/configuration/scenario inputs, excluding wall pacing and run-specific IDs. |
| run_id | Opaque server-created unique execution ID. Resume keeps it; a new execution gets a new ID. |
| attempt_id | Distinct inference attempt; never part of scientific comparison keys. |

Seed algorithm seed-v1: hash canonical [integer_seed, scenario_family, source_event_id,
purpose, ordinal]. Interpret the first eight digest bytes as unsigned big-endian u64;
selection fraction is u64/2^64. Integer delay in [a,b] is a+u64 modulo (b-a+1).
Each decision has an independent purpose domain; iteration order cannot consume a shared
PRNG stream differently. No Python hash()/platform-default RNG. Selection uses strict
fraction < configured probability; scenarios retain the selected-ID digest/count.

Immutable run configuration includes all periods, model versions/keys/digests, reference
IDs, partitions, warm seed, scenario, deadlines, evaluation protocol, limits and versions.
No hot model/configuration changes. Requested pacing is a separately revisioned control.
Changing logical/scientific configuration requires a fresh run; migrations cannot
reinterpret an old schema/configuration silently.

## 4. Observation envelope and time

Each zone-hour envelope contains source identity/partition, zone, source_start_utc,
source_end_utc=start+1h, preserved local label, nullable count, canonical target_available,
source_coverage_available, dst_ambiguous, baseline policy, payload digest, delivery ID,
simulated_arrival_utc, class/ordinal and scenario identity. Actual receipt/commit time
is separately recorded. Raw trip timestamps remain only in accepted raw sources.

Available counts must be nonnegative integral and non-null; unavailable counts null.
Validate delivered payload against the immutable source identity and expected zone/grid.
Canonical target_available=source_coverage_available AND NOT dst_ambiguous. Do not
invent zero, split autumn counts or fabricate spring local 02:00. Repeated autumn
UTC hours retain distinct keys and unavailable targets. Literal reference N/A survives.

| Timestamp | Contract |
|---|---|
| simulated_arrival | Source end plus configured nonnegative delay; never before source completion. |
| origin o | Scheduled completed-hour label, even if its observation is unavailable. |
| logical issuance I | Exactly o+1h, derived by runner, not supplied by client. |
| target | [o+h,o+h+1h), h in 1/3/6/24 elapsed UTC hours. |
| computation start/end | Actual current execution time, not historical issuance. |
| outcome availability | Earliest valid delivery after target completion; optional outcome-release delay can only increase it. Initial experiment delay is zero beyond delivery. |

Default timely arrival is source_end. The January/full-year gate is I>=2026-01-01T05Z;
original gate is I>=2025-11-01T04Z. These are retrospective logical availability gates,
not evidence that December 2026 artifacts physically existed then.

## 5. Clock and total ordering

Clock-v1 supports step-one-boundary, paced run, accelerated run, pause/resume and stop.
Paced speeds are 1, 60 or 3600 virtual seconds per wall second; accelerated mode waits
only for required work. Record requested/achieved pace and actual operation durations.
Speed affects waiting only. Virtual time cannot skip work, move backward or advance
past an unfinished phase; wall clock changes do not affect ordering (monotonic pacing).
One step processes all phases at the next scheduled instant, then pauses.

At instant C, process classes in this stable order; checkpoint phase/sequence on commit:

1. Delivered envelopes, ordered by delivery_id lexicographically (including duplicates,
   invalid variants and warm-seed deliveries if at that boundary).
2. Outcome release/matching for previously and newly delivered valid envelopes.
3. Completeness and individual outcome-deadline transitions. Inclusive deadlines mean
   same-instant valid delivery wins before expiry.
4. Forecast snapshot reservations, ordered version then origin then horizon/model key;
   seal the original boundary and ledger cutoffs before any later arrival can be applied.
5. Sequential forecast computation/publication, points then U01 q10/q50/q90 at h1.
6. Monitoring evaluations/revisions/finalization, ordered window end, monitor key and
   revision; alerts follow committed monitor results.
7. Boundary checkpoint and pending control application. Stop/pause can also prevent
   beginning the next native job once the current job commits; resume preserves phase.

Commands arriving during work receive an actual receipt and monotonic control sequence;
accepted controls apply in that sequence at a safe boundary. This external command
schedule is part of reproducibility evidence. Resource-triggered pause records its
boundary/phase rather than fabricating a simulated data event. Unsupported event classes
are rejected, not assigned an accidental ordering.

## 6. Delivery dispositions, completeness and inference history

Persist each generated delivery once by delivery_id; repeated transport of that ID is
an idempotent retry with a receipt-attempt counter. Distinct duplicate delivery IDs are
retained independently. Dispositions: applied, identical_duplicate, rejected_invalid,
quarantined_conflict, valid_outcome_only, valid_beyond_outcome_deadline. Persist overlapping
reason flags and one primary disposition; totals count each delivery once. Dropped
envelopes have scenario/expected-inventory evidence but no fabricated received delivery.

First valid payload for a source key is authoritative. Validity includes the canonical
source payload digest, supplied by verified source-envelope preparation and held outside
inference; matching only the scenario-supplied digest is insufficient. Payload validation
may inspect the delivered row's source, never expose other undelivered values. A differing
later payload is
quarantined; no source revision is inferred. Invalid first delivery does not prevent
a later valid original payload being accepted. Duplicate validity never fills another key.

For source end s, delivery is on time when arrival<=s, late when arrival>s, overdue
when no valid envelope has arrived by s+2h inclusive processing. At C=s+2h, after arrivals,
mark an absent/invalid-only key overdue. An identical duplicate cannot reset its age.
Maintain orthogonal flags: expected/delivered/late/overdue/rejected/conflict, canonical
unavailable reason and effective inference availability. A source-unavailable envelope
still counts as a delivery; DST ambiguity is not a missing-delivery event. Completeness
is transport inventory completeness, never verified TLC reporting completeness.

At issuance I with o=I-1h, inference can see only valid payloads with source_start<=o,
arrival<=I, ledger sequence<=sealed cutoff, and arrival<=source_end+24h. Warm-history
seed is explicit separately. Source values outside these predicates never enter features.
For [max(fit_start,o-671h),o], construct the full 263-zone UTC grid. Temporary projection:

- value = delivered canonical count if history-eligible and canonical available; else null;
- effective_coverage = history-eligible AND delivered source_coverage_available;
- ambiguous = deterministic accepted New York UTC ambiguity rule, even without payload;
- effective_available = effective_coverage AND NOT ambiguous;
- available counts/masks must agree exactly with finite/null values.

The source coverage/target flags are unknown until delivered (not filled from future
files). Preserve delivered originals unchanged in the ledger. Effective Panel.coverage
means operational visibility combined with source coverage, not canonical completeness.
Provenance includes operational-effective-panel-v1, original publication digests, snapshot
boundary/cutoff, masks/reasons and grid schema. Generated grid positions carry no inferred
source values. F04 computes from the full effective all-zone grid, filtering output last.

Late eligible history changes future snapshots only. B02/B06 are not scheduled in core
experiments; reuse candidates must preserve unlimited B02 age and training-only SES
initialization. If implemented later within an approved supported scope, rebuild relevant
state chronologically from the immutable seed/delivery ledger on late history corrections;
do not apply out-of-order BaselineState.update. B05 uses frozen statistics, never fit().

## 7. Warm history and immutable snapshots

Before first issuance I0, bootstrap the exact 672-hour context ending at I0-1h from
verified baseline partitions. Each seed row gets a durable bootstrap identity, preserved
payload/masks and declared simulated visibility at I0; all seed intervals have completed
by I0. Bootstrap is an explicit assumed pre-existing historical context, not a claim
of newly observed deliveries. No faults apply to bootstrap in the frozen matrix.
Seed rows are excluded from scored operational delivery/forecast populations. Preserve
their canonical source identities and label actual bootstrap computation separately.

Snapshot-v1 stores run/config/source/model/reference IDs, I/o/h, complete ordered grid
digest, warm-seed digest, maximum committed delivery sequence and snapshot schema/mask
version. The ledger retains immutable payloads for all received/seed rows for the entire
bounded run. No lossy ring-buffer eviction of reconstruction evidence.

Reconstruction: validate seed/source digests; rebuild grid; select first valid payload
per key using the original cutoff and arrival<=original I, apply the 24h eligibility
predicate, derive exact effective masks, order by UTC then zone, and verify snapshot
digest. Current latest state or later valid deliveries cannot replace this selection.
Digest mismatch fails recovery before inference. Retained source files validate lineage;
they do not authorize replacing a missing ledger payload. In-memory history can be
bounded, since the durable ledger reconstructs older snapshots.

## 8. State machine, transactions and commands

State-machine-v1 states: initializing, paused, running, pausing, stopping, stopped,
completed, failed. Reasons distinguish user, resource and recovered pauses.

| From | Allowed transition |
|---|---|
| initializing | paused after validated setup; failed on unrecoverable setup error |
| paused | running by start/resume/step after admission; stopping by stop |
| running | pausing by pause/resource trigger; stopping by stop; completed after forecast/drain/finalization; failed on unrecoverable integrity error |
| pausing | paused after safe commit; failed on unrecoverable error |
| stopping | stopped after current work committed and index reconciled; failed on unrecoverable error |
| stopped/completed/failed | terminal; restore is a separate explicit recovery operation, not a normal resume |

An interrupted nonterminal run is validated at host restart and exposed as paused with
recovered reason and prior phase; interrupted initializing must finish safe setup or fail.
An interrupted stop finishes stopping before new commands. All changes increment a
run state revision. Clock/cursor, dispositions, jobs, outcomes and monitor/alert revisions
are durable, with transactional foreign-key/unique constraints and schema version.

Control body: command_id, expected_state_revision, action, bounded action parameters.
Persist command payload hash and result. Same ID/same payload returns its original result
without reapplying, even if expected revision is now old; same ID/different payload=409.
New stale expected revision=409. Invalid transition=409. Competing start for another run
=409 active_run_conflict, no hidden queue. Admission resource failure=503, active heavy
API capacity=429 with existing Retry-After. Controls are not HTTP inference requests.
Start/resume of the already running run with a new command is a conflict, not a new worker.

Index reservation, per-run creation and terminal release cannot be one cross-database
atomic transaction: hold workspace lock, write index reservation, create/validate run,
then mark index ready. On interruption reconcile by exact IDs/schema and per-run state;
uncertain/orphaned/incomplete entries remain disabled for explicit inspection, never
deleted or auto-started. Terminal run commit precedes index active reservation release;
restart may safely reconcile that completed release. Maximum 64 retained descriptors;
full index rejects creation without deleting older runs.

## 9. Prediction publication and equivalence

Reserve immutable job/snapshot first. Compute outside write transaction. Commit complete
job population (including failed/unavailable statuses) plus job completion atomically.
Unique point key: (run_id, model identity, zone, origin, horizon, point). U01 has a unique
interval key plus q0.1/q0.5/q0.9 members within the same publication transaction. No
partial triple. Preserve raw/constrained/final/clipping/crossing/fallback/failure fields.
No ML fallback, integer rounding, estimator/transform adaptation or model substitution.

Job status: reserved, computing, completed, failed. Attempts record actual start/end and
errors; a recovered unfinished computing attempt is interrupted and can retry the same
reserved snapshot. Deterministic output failure is a published failure, not a retry loop.
Unexpected unrecoverable integrity failure pauses/fails visibly according to class.
Insertion conflicting with an already completed job returns existing verified rows if
equivalent; conflicting values/statuses fail, never replace published rows.

Recovery comparison within a run: exact logical keys, payload/snapshot identities,
masks/statuses/nulls/targets, counts/support and alert decisions; exact statistical
values; finite ML/quantile values atol=rtol=1e-6. Across runs normalize away run/delivery
scenario IDs where appropriate, attempt IDs, receipts and actual times; compare source
keys, scheduled origin/horizon/model/output kind and scientific fields. Control vs
fault runs need not have equal snapshots/values; equality expectations are scenario-specific.
Aggregated floating summaries allow atol=rtol=1e-12; no tolerance relaxes leakage or
threshold semantics. Deterministic seeds/order must agree across Windows/Ubuntu.

## 10. Outcome eligibility, drain and revisions

Valid original outcomes are eligible if source target is in the declared scored period
and valid delivery/outcome release<=target_end+7d, inclusive. Outcomes arriving after
24h but by seven days are outcome-only and cannot change active inference history.
Outcome release never precedes target_end or valid delivery. Every delivery/disposition
is retained even if too late to score. Invalid/conflicting payloads never become truth.

Statuses are pending (not yet released), matched_late/on_time, source_unavailable
(with DST/coverage reason), rejected_only_pending, missing_final after deadline,
beyond_deadline_unscored, and outside_period. A rejected delivery is not proof of an
unavailable source target. Delivered source-unavailable outcomes finalize without error.
Use the exact original prediction-target key, not nearest time, arrival hour or local label.
One valid outcome may match many forecasts; each prediction/outcome pair is unique.

Forecasting stops at configured issuance_end. Then drain only deliveries/releases for
source intervals within the scored period until scored_end+7d. No new forecasts, no
March targets added to February scores. Targets outside scored period are outside_period,
even if their immutable source exists. Unreleased in-period outcomes remain pending
until individual deadlines; aborted/early-stopped runs expose right-censoring explicitly.
At drain end finalize all windows; no still-unmatured value becomes an error or zero.

Statistical windows are append-only revisions while provisional, final at window_end+7d.
Late eligible truth can revise sufficient statistics/support and produce a current-time
evidence update, but cannot rewrite an old alert transition. No post-finalization automatic
revision: retain later evidence as beyond-deadline/unscored. A different finalization
policy requires a new protocol/run and owner methodology approval, not retroactive editing.

## 11. Restart, backup and database/WAL recovery

On startup acquire workspace lock, validate index/schema/config/accepted identities,
open WAL with foreign_keys=ON and synchronous=FULL, set bounded busy timeout (1s), run
quick_check and foreign_key_check. Require integrity_check before restore/acceptance.
Reconcile cursor/phase and unfinished attempts/jobs; expose paused before operator resume.
Never discard WAL/SHM to make a database open. If checks fail, disable mutation, retain
evidence and require explicit recovery; no automatic deletion/repair.

Backup only at paused/quiescent state with no computing job or open write transaction.
Use sqlite3.Connection.backup to a fresh file, then integrity/foreign-key checks, schema,
run revision/config and scientific anchor verification, file hash and manifest-last
backup record. Do not simply copy a live DB without WAL. Backup/export stays in the
aggregate storage budget. Restore requires explicit local command into a fresh recovery
destination, verifies backup and immutable ledger identities, retains original DB/WAL,
reacquires exclusive workspace ownership, reconciles index and starts paused. A recovery
generation records parent backup/run/revision; old visible evidence is not overwritten.
No live migrations; future schema changes require a paused validated backup and explicit
versioned migration acceptance. Unsupported schema fails closed.

## 12. Resource admission and retention

| Resource | Required initial bound |
|---|---|
| Runtime | One active run, one heavy operation; existing at-most-two analytical reads only when no heavy operation owns admission |
| DuckDB | 1GB memory setting, two SQL threads, isolated data/tmp/phase06/<run>/<operation>/ spill; 1 GiB shared active-spill ceiling |
| Cache/execution | Existing eight-bundle cache; sequential horizons/quantiles; no nested jobs |
| Memory | Target process RSS <4 GiB; request cooperative pause if RSS >6 GiB or system available <3 GiB |
| Duration | Default seven days, maximum 31 days scored/issuance period; separate bounded warm context and seven-day drain |
| Per-run DB | Combined DB+WAL <=2 GiB; include SHM/other state in aggregate budget |
| Logs | <=100 MiB/run, ten <=10 MiB segments; advance to unused segment, no purging/overwriting evidence |
| Export | <=1 GiB/run, included in aggregate cap; no full feature archive by default |
| Workspace additions | <=10 GiB Phase 06 generated state/logs/spill/evidence/backup combined; index <=64 entries |
| Disk | >=10 GiB free before start/resume |
| Buffers | At most 24h of ordinary scheduled deliveries plus one <=2630-row batch; seven-day delayed cases read scheduled ledger rows in <=2630-row batches, never materialize a seven-day heap |

Sample actual worker RSS/system available memory/spill every 100ms, plus native lifetime
peak where available; record method/platform/PID and missed-transient limitations. Sample
DB/WAL/log/disk at each boundary and before each write/export. Start/resume validates
identities, free space, index ownership and configuration caps; project transaction growth
from conservative row estimates (initial 2048 bytes/ledger or prediction row including
indexes) then observed high-water bytes/row. Include warm seed, pending horizon rows,
monitor revisions and backup/export headroom. Reject obviously infeasible runs before work.

Pause before DB or log reaches 90% of its cap, or projected next operation exceeds that
90% threshold; reserve remaining headroom for current transaction/control/pause records.
Similarly pause before aggregate 90% budget or free disk <10 GiB. Resource thresholds
are cooperative: finish current native work, preserve pending phase, and record pause
when safe. No guaranteed process cap or hard cancellation. Disk-full/write failure may
prevent a final record: retain last committed boundary and report host-level failure.
Long SQLite reads are bounded to 1s soft budget and close promptly to avoid WAL pinning;
the budget does not force native cancellation. Checkpoint WAL at quiescent boundaries,
never drop it; inspect busy results rather than claiming successful truncation.

Resume is explicit and requires validated state, no unresolved integrity fault, memory
RSS<4 GiB and available>=3 GiB at a quiescent check, free disk>=10 GiB and projected work
within approved caps. Permanent cap exhaustion cannot be bypassed by repeated resume;
requires owner-approved revised limits or a separately approved retention action. No
existing files, stale spill, Git objects or accepted artifacts are cleanup candidates.
Normal owned temporary lifecycles follow existing managed connections; no broad cleanup.

The real 48h smoke must precede monthly execution. Measure total/peak and per-row growth,
latency/throughput and monitoring costs; project the 28-day control with 2x measured
storage growth plus fixed overhead. Proceed only if projected DB/aggregate caps and
memory envelope pass; otherwise record limitation and seek a material scope/resource
decision. Do not silently drop zones, U01, horizons or evidence to fit.

## 13. Guarantees and verification boundary

Deterministic logical schedule; transactional committed state; bounded idempotent visible
publication; arrival-causal snapshots; explicit support and reproducible recovery within
declared tolerances. No end-to-end exactly-once, hard real-time latency, hard memory
cap, production readiness, high availability or source-completeness guarantee.
The plan defines later synthetic/real tests. M06.1 runs documentation/reference/whitespace
checks only, preserving accepted science and all deferred technical debt.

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

Owner-freed-memory retry reached332/355 bounded origins, paused February15 01Z/phase0
on recurrent available-memory guard. Same original R02/configuration;23 bounded origins
remain. No contract or resource limit changed. No C12/fault was created; no further
heavy retry in this assignment. TD23/M06.9 remain unresolved/partial; see
[report032](research/032-phase06-memory-retry-results.md). This status is not a new
methodological amendment or original-month completion.


### Bounded inventory implementation correction - 2026-12-05

Resource byte totals still enumerate the same live roots at every required check.
Use cached os.scandir directory-entry metadata within each walk to avoid repeated
Windows Path stat calls; no persistent size cache or policy change. Quiescent retained
roots agree exactly (5938089745 bytes); measured walk9.055377s to1.117979s. File growth
is recounted, symlinks/junctions excluded, and all caps/margins/samplers/WAL/FULL stay
unchanged. This is an execution-cost correction, not a new storage or memory design.
The fixed supervisor can explicitly resume only the same planned-paused C12 control;
completed or mismatched controls and resource-paused runs remain rejected. Scientific
periods, drain, identities and publication/recovery contracts above are unchanged.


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


## M06.10 targeted command-admission correction - 2026-12-06

Validate new command revision/state before resource admission and repeat validation in
the run write transaction. Short serialized index/run transactions roll back rejected
commands, conflicting ownership and ordinary pre-commit failures. A gated worker executes
only after both commits succeed; launch failure does not reserve a run. Admissions stay
outside the short index-lock/write section. This does not add cross-database WAL power-loss
atomicity; existing explicit recovery handles uncertain interrupted commits, never auto-starts.
[ADR031](decisions/031-monitoring-and-command-transaction-boundaries.md) records the decision.
