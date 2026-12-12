# FlowCast decision evaluation specification

**2026-12-07 completion supplement:** the one-time historical LP exception is accepted;
evaluation methodology, common supports and all original results remain unchanged.
[Report040](research/040-phase07-checkpoint-b-completion-review.md) consolidates B technical
completion for owner acceptance before the final evaluation.

**Version:** phase07-evaluation-v1. **Date:** 2026-12-06.
**Status:** Accepted evaluation specification. The final Q1 and sensitivity
evaluation, API, and dashboard are complete. See the
[formal acceptance report](research/052-phase07-formal-acceptance.md) and
[reporting erratum](research/phase07-reporting-erratum.md).

## 1. Inputs, epochs and causality

Use accepted retained h1 ML03, B05 and U01 publications, canonical baseline UTC observations,
saved model-version B01 statistics, original zone IDs and explicit source/catalog identities.
Original Jan-Aug2025 models/statistics apply to November development; full-2025 applies to
Q1-2026. Preserve logical fitting/selection gates. At origin o, issuance I=o+1h and h1
target t=o+1h; observation history can include source labels <=o only. All periods are
exposed historical evidence, not fresh independent forecasting tests or actual live TLC.

Policy input contract: schema/version, ordered zones, origin/issuance/target/horizon,
forecast source/version/output kind, nullable values with availability/status, consumed
publication/row identities, scenario ID and training-reference ID. Valid execution requires
263 unique zones, one exact UTC epoch, h1, matching identities and complete required finite
nonnegative forecasts. U01 requires the complete valid rearranged triple even when using
one member, retaining raw crossing/availability metadata. Missing inputs fail explicitly;
do not replace ML or quantile failures with B05 or zero.

The immutable decision contract contains no y, target_available or outcome-support flag.
It records x, exact independently recomputed planning F/A, method/status, scenario, input
digest, algorithm version, computation times and resource evidence. Hindsight H01 has a
separate noncausal namespace/interface and receives outcomes only after their release.

Evaluation input: decision identity plus separately obtained canonical outcome rows,
target end, logical release and evaluation cutoff. In the timely no-fault simulation,
release=target_end; evaluate only cutoff>=release and allocation fixed before outcome join.
Retained files may physically exist earlier; evaluator knowledge never reaches policies.
Do not silently substitute actuals for forecast values. The simulation makes no wall-time
dispatch latency or physically instantaneous relocation claim.

## 2. Identities and immutable publications

Canonical decision ID hashes a version/domain prefix and sorted compact UTF-8 JSON with
scenario ID, policy/algorithm identity, model version, origin/issuance/target, horizon,
ordered zone IDs, exact forecast/reference digests and source identities. Encode rationals
as canonical numerator/positive-denominator integer strings; do not hash platform float
summation results. Separate logical identity from run/attempt IDs and wall execution times.
Alias P04 references P06's physical allocation identity while retaining its logical label.

Outcome evaluation ID additionally binds the decision, canonical outcome source/rows,
availability masks, logical cutoff and support rule. An outcome cannot change an earlier
decision ID. Persist source Git revision/tree/dirty state, protected lock digests, package
versions, exact algorithm/configuration, solver diagnostics and all consumed hashes.

Planned immutable Parquet contracts:

- allocations: (scenario_id, physical_policy_id, origin_utc, zone_id), x:int64 and reference
  b:int64 or a reference ID; unique complete zone vectors, derived checked target timestamp.
- epochs: scheduled logical policy keys, physical result/alias IDs, status/reason,
  planning F/A exact rational representation plus finite display values, solver/algorithm
  identity, runtime, constraint diagnostics and computation timestamps.
- outcomes/support: canonical outcome reference, availability reasons, complete-epoch
  flags and each comparison's membership. Do not copy raw data or repeat predictions.
- evaluation: per-epoch sums and bounded zone summaries, counts, numerators/denominators,
  realized utility, cost, status and support IDs; retain allocation vectors for reproduction.
- reference-verification: MILP/LP/enumeration case IDs, exact objective comparisons,
  feasibility, numerical equivalence, alternative allocations/gaps and failure evidence.

Partition by scenario and bounded time blocks, never one file per epoch/zone. Use fresh
ignored data/processed/phase07-* destinations, exclusive reservation and manifest.json
written last. Manifest binds configuration, input inventory, aliases, row/schema/key/support
checks, partition hashes and resources. Hashes establish identity, not scientific validity.
Incomplete runs are not publications. Bounded restart verifies completed immutable
partitions/input digests and writes fresh missing partitions, never reinterprets configuration
or overwrites completed evidence. No mutable decision database or accepted DB changes.

## 3. Complete-epoch comparison support

Schedule all epochs and logical policies prospectively, regardless of prediction success.
Primary logical P01-P08 support requires all required valid forecasts, independently
verified feasible allocations and available canonical y for **all 263 zones**. P04/P06
aliasing does not duplicate evidence. Publish P01-P06 point-only support separately; U01
availability must not silently determine the only reported point comparison.

Construct decisions using their full intended zone universe before evaluation. No future
target mask or common-support flag enters allocation. If one y is unavailable, the whole
epoch is excluded from primary realized scoring. Never reallocate on the remaining zones.
Keep zero y as valid; missing y remains null. Preserve canonical coverage/DST masks.

Persist overlapping diagnostic flags plus one primary exclusion in this precedence:
outside_schedule, identity_or_contract_invalid, required_forecast_unavailable,
policy_execution_failed, allocation_infeasible, outcome_not_released,
canonical_outcome_unavailable, included. Resource stops retain pending/unexecuted keys,
not fabricated failed allocations. Implementation failures block acceptance even when
excluded by intersection. Report own-policy diagnostic supports separately, not as rankings.

Support ID binds protocol/scenario/comparison/mode, target bounds, cutoff, ordered member
epoch keys, zone universe and exclusion rules. Retain membership/reasons, not only a digest.
Paired summaries and sensitivity deltas use explicitly identical epochs. Each scenario has
its own complete-epoch support; cross-scenario contrasts additionally intersect supports.
Empty support yields null metrics/no ranking with a reason. Do not search for favourable
periods, scenarios, subsets or denominators after outcomes are inspected.

## 4. Metrics and undefined cases

For scoreable epoch set H, K=H x Z, reference b and allocated x, define

    S_zt=min(x_zt,y_zt), U_zt=max(y_zt-x_zt,0), V_zt=max(x_zt-y_zt,0);
    A_t=sum_z abs(x_zt-b_z)/2;
    cost_t=lambda*A_t; J_t=sum_z S_zt-cost_t.

Primary pooled service-proxy coverage=sum_K S/sum_K y; realized net utility=sum_H J.
Secondary totals: served=sum S, unserved=sum U, unused=sum V, adjustment=sum A and
adjustment cost=lambda*sum A. Utilization=sum S/(|H|*C). Conservation controls:
served+unserved=sum y; served+unused=|H|*C on complete support. Net utility has units
of service-proxy utility; adjustment cost is synthetic, never dollars or travel distance.

Paired utility difference for p versus q is sum_(t in identical H)(J_t^p-J_t^q), positive
favouring p; optional per-epoch difference divides by |H|. Report counts and sums.
Do not require a minimum improvement or claim statistical/causal significance. Monthly
and nonoverlapping local-date summaries are descriptive; correlated zone-hours are not
independent samples. No mandatory confidence interval or p-value is proposed.

Denominators: coverage uses actual proxy requests; utilization uses allocated capacity;
feasibility/verified-optimality completion use all scheduled relevant policy epochs, with
execution/skip/failure counts; conditional rates among executed attempts are separately
labelled. Runtime samples include every attempt with status; report nearest-rank p95,
median, maximum, total, solver-only and end-to-end times, failures/timeouts separately.
Alias policies share one physical runtime and cannot double execution totals.

Every ratio with zero denominator is null plus zero_requests, zero_capacity or empty_support
as appropriate; no epsilon denominator. On nonempty support totals may legitimately be
zero. Pooled coverage is a ratio of sums, not the mean of zone ratios. Zone/borough coverage
uses corresponding served/actual sums on the same epoch support; report undefined zero-
request zones rather than dropping them from all diagnostics. Macro coverage, if displayed,
is an explicitly labelled equal-defined-zone mean with excluded-zone counts. Preserve
Newark/EWR and literal reference metadata. Geographical service distribution is not
demographic fairness or a demographic equity measurement.

Planning F=sum min(x,d)-lambda*A is reported separately from realized J. Hindsight H01
uses identical C,b,R,lambda and y in place of d; report regret=J_H01-J_policy only if H01
has independently verified optimality. A verified exact canonical solution with completed
independent algorithm acceptance can establish H01 optimality; a time-limited feasible
MILP alone cannot. A numerical near-optimum is labelled accordingly, with regret null.

## 5. Marginal-quantile planning

P07/P08 and S01 use rearranged q50/q90/q10 respectively, under identical scenario constraints.
Compare q50 versus q90 to assess planning posture; compare U01 q50 versus ML03 separately
as an estimator change. U01 intervals are uncalibrated marginal outputs, not a supported
joint spatial distribution. Do not assume independence, invent spatial samples, sum bounds
into a calibrated citywide interval, retrain or recalibrate. Retain crossing/status fields.
Upper-quantile planning can favour wider/high forecasts and can reduce realized performance;
report that outcome rather than tuning quantiles after final evaluation.

## 6. Verification and acceptance

The [protocol](research/038-phase07-prospective-decision-protocol.md) fixes periods, cases,
counts, scenarios and resource pilots. Independent exhaustive enumeration checks small
primary optima/minimum adjustment, with canonical tie verification separate from objective
equivalence. Exact objective recomputation never relies on solver auxiliaries/status.
LP bounds and fixed real reference cases provide additional numerical evidence.

Later tests cover temporal mutation, separate target masks, all-zone missingness/zero,
fractional forecasts, rejected statistics, DST, model/version mismatches, alias accounting,
support construction, metric denominators, failures, immutable identity/readback and
restart consistency. Existing Windows/Ubuntu and frontend/OpenAPI/browser gates remain;
the 90% combined statement/branch coverage gate is unchanged. No expensive suite or pilot
was run for this documentation milestone.


## Checkpoint C publication and final execution contract

Owner authorization fixes full-2025 Q1 `[2026-01-01T05Z,2026-04-01T04Z)` (2159h),
503 sensitivity hours in the three accepted local weeks, D00–D07 one factor at a time,
S01 q10 and separate H01. P04=P06 remains a physical alias. The620 fixed reference
cases comprise460 D00,42 sensitivity,3 S01 and115 H01; no selection by realized results.
The immutable execution freeze must be published/hashed and recorded in a local commit
before outcome evaluation, followed by fresh admission. Specialized18340 calls and
9,304,940 physical rows remain the approved matrix, not a completion claim.

Opt-in publication v2 stores deterministic gzip evaluation/ledger JSON and zstd Parquet.
Existing v1 defaults/readers remain. Rational payloads, nulls, every scheduled epoch,
physical aliasing and full lossless readback/member hashes are preserved. Completion
manifests are last. Recovery journals bind freeze, inputs, settings and case identities;
fsynced invocation starts precede work, completed exact payloads are reused, failed and
interrupted attempts remain consumed. No partial or feasible-only reference establishes
optimality or verified regret. See [integration report041](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/041-phase07-checkpoint-c-integration.md).


Checkpoint C status: frozen execution stopped on a fixed5s secondary timeout after216
complete D00 epochs; no final publication manifest. Partial216-hour/56,808-key common and
point-only supports remain descriptive, with all excluded/unexecuted work distinguished.
No sensitivity/q10/H01 result or verified regret. Partial independent reconstruction,
exact remaining case/job lists and failure evidence are retained in [report043](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/043-phase07-checkpoint-c-results.md).


Targeted continuation retains912 complete D00 epochs/239856 zone-hour keys per logical
policy on separately identified primary and point-only supports. Original9 partitions and
232-member C seal remain immutable;29 new daily parts in fresh phase07-final-v2 reuse
prior decisions/reference/evaluation caches. Seven further vectors remain cached/unscored.
No sensitivity, q10, H01 or verified regret result; no final completion manifest. Failed
P08 secondary status2 is not converted into feasibility/optimality; all schedules and
negative partial results remain. See [report044](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/044-phase07-checkpoint-c-continuation.md).


P08 inspection disposition (2026-12-08): no additional experiments/evaluations executed.
All912 completed epochs,3652 specialized research calls,38 immutable parts and exact
partial supports remain. Newly confirmed strict floating primary-objective-lock construction
issue blocks mandatory reference verification; numerical feasibility/status0 is distinct
from exact feasibility of that row. Existing numerical/exact F/A/allocation classifications
and negative findings are retained, not rewritten. Correction/reverification methodology
requires owner disposition; no final experiment/verified regret claim. See
[report045](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/045-phase07-p08-objective-lock-inspection.md).
