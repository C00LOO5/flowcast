# FlowCast operational monitoring specification

Version `phase06-monitoring-v1`, 2026-12-04. Storage format, conditional ceilings, and readmission rules live in the [simulation specification](operational-simulation-specification.md); the storage refinement left monitoring definitions unchanged.

## Phase 06 verification record (2026-12-06)

The [initial review](research/034-phase06-independent-review.md) identified issues fixed in the [targeted remediation](research/035-phase06-targeted-remediation.md). The [follow-up verification](research/036-phase06-independent-remediation-verification.md) and [closure report](research/037-phase06-formal-acceptance.md) cover the evidence and [PR 7](https://github.com/C00LOO5/flowcast/pull/7) checks (closing Git and CI IDs live in `data/processed/phase06-closure-v1/completion-manifest.json`).

`R02` met its bounded 355-origin schedule (original run paused at 355 of 672 origins, 840,285 predictions, 1,420 hashes at `C16` phase 3, `E9` finalized, `E10`–`E15` provisional). All 13 revised control and fault cases completed. The remaining 317 origins, full-prefix drain, original seven-day matrix, shared-host memory constraint (`TD23`), separate-WAL power-loss limits, and historical neutral-observation audit limit remain unresolved or deferred.

## Partial R02 evidence (2026-12-05)

At the 308-origin pause, `R02` held six provisional seven-day windows (`E9`–`E14`; `E9` had not yet reached `C16`), with 108 feature and 36 prediction episodes open and zero error or coverage episodes. Activity-zero and EWR cohorts had insufficient support. `F-full` activated on January 1 at 05Z and January `P`/`E`/`U` references on February 2 at 05Z. Resource recurrence 147 stayed open after the pause. See the [partial run report](research/031-phase06-resource-constrained-continuation-results.md). Correlated replay alerts do not establish detector effectiveness, false-positive rates, or model failure.

## Precision and weighted histogram note

Weighted JS distance uses a joint histogram over `(zone, target calendar cell, reference bin)`, renormalizing equal supported-cell mass over common cells so per-zone bin edges never cancel across unlike bins. That equals the weighted mean of cell JS divergences followed by a square root (macro zone distance is labeled separately). Threshold comparisons use exact canonical decimals with no epsilon bands (so `0.7 - 0.6` meets an inclusive `0.10` coverage drop).

Runtime records store 100 ms sampled DB, WAL, and combined peaks alongside RSS, free RAM, and spill. The pre-margin WAL estimate is 448 MiB for runs sharing the 672-hour bootstrap (after `R02`'s 403,121,432-byte sampled peak, replacing earlier 64/128 MiB estimates).

## 1. Scope and interpretation

All 2025 and Q1 2026 replay data is exposed historical evidence. Thresholds below are engineering rules rather than calibrated statistical decision boundaries, and drift alone never proves model failure or triggers automatic retraining, recalibration, reselection, threshold tuning, or ML fallback. See [ADR 027](architecture-decisions.md#adr-027), the [simulation contract](operational-simulation-specification.md), and the [Phase 06 plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-06.md).

## 2. Immutable reference populations

| Reference | Construction and eligibility | Logical activation |
|---|---|---|
| `F-full-v1` | Baseline full-2025 training scope `[2025-01-01T05Z, 2026-01-01T05Z)`; shared `F04` builder on training origins with no fit/transform changes | `2026-01-01T05:00:00Z` |
| `P/E/U-Jan-v1` | Frozen `full-2025` predictions with origin in `[2026-01-01T04:00:00Z, 2026-02-01T04:00:00Z)` (`ML03`/`B05` `h1`/`3`/`6`/`24`, `U01` `h1`); `E`/`U` keep only outcomes released by `2026-02-02T05:00:00Z` | `2026-02-02T05:00:00Z` |
| `F-original-v1` | Same `F04` construction on original Jan–Aug training scope `[2025-01-01T05Z, 2025-09-01T04Z)` | `2025-11-01T04:00:00Z` |

January uses issuance month rather than target month, so the last origin (`2026-02-01T03Z`) has its `h24` target maturing on February 2 (`03Z–04Z`) before the cutoff. Before activation, evaluations return `reference_not_active` without accumulating persistence streaks. No January B reference applies to original models (November compatibility runs display descriptive values with alerts marked `reference_unavailable`).

Cohorts cover all mapped zones, each reference borough (including literal `N/A`), and model-version-specific training activity tiers, plus per-zone drill-downs. Pooled and equal-zone macro stats remain separate, and inactive zones keep null WAPE/MASE with reasons.

## 3. Windows and minimum support

Daily checks run at `E = 00:00Z` over seven-day windows `[E - 168h, E)`. Alerts evaluate only once the full window fits inside the run's scope (earlier checks report `warmup_partial_window`).

| Family | Membership and denominator |
|---|---|
| Delivery quality | 263 expected envelopes per source hour `s`, checked at `s + 3h` after same-instant arrivals (plus trailing 24h context) |
| Feature drift | Scheduled rows with origin `o in [E - 168h, E)` using original snapshots (missing feature is its own bin) |
| Prediction drift | Scheduled origin in `[E - 168h, E)`; finite final histogram plus separate availability/failure/clipping rates |
| Error and coverage | `target_start in [E - 168h, E)` inside the scored period with `target_end <= E`, scoring only outcomes released by cutoff `C >= E` |

Minimum support before alerting: `>= 1,000` valid rows and `>= 144` distinct origin hours (feature/prediction) or target hours (error); `>= 1,000` complete finite triples with eligible outcomes and `>= 144` target hours for `U01` coverage; `>= 144` valid hours across `>= 6` New York dates for diagnostic-only per-zone stats. Sparse groups report `insufficient_support`. Support IDs hash the full metadata and retain reproducible membership plus numerators/denominators.

`MAE`, `RMSE`, `WAPE`, `MASE`, signed error (`p - y`), and `U01` metrics reuse accepted formulas and frozen scales, keeping `ML03`/`B05` paired common support separate from own-support diagnostics.

## 4. Sentinels, bins, and JS drift

Frozen `F04` sentinels: `lag_origin_0`, `rolling_mean_24`, `rolling_fraction_24`, and `geo_city_lag_0`. Prediction sentinel is final `ML03` prediction per horizon (`B05` is descriptive).

For each zone and sentinel, bin edges come from reference nearest-rank quantiles `q10`–`q90` (unique ordered internal edges; constant value `c` splits into `x < c`, `x = c`, `x > c`), plus a separate missing bin and zero pseudocount smoothing. Strata pair `(zone, target New York weekday/hour)`; reference cells need `>= 2` rows, current cells need `>= 1`, and common-cell weight coverage must reach `>= 0.85` (renormalized equally across cohort zones × 168 hours) before alerting.

Base-2 Jensen–Shannon distance is `sqrt((KL2(p || m) + KL2(q || m)) / 2)` with `m = (p + q) / 2`, skipping zero terms (`[0, 1]`). Full-2025 references include seasons beyond Q1, which is disclosed as a limitation.

## 5. Error and coverage adjustment

Error and coverage checks match each `(zone, target local weekday/hour)` cell to reference cells holding `>= 2` scored rows, requiring `>= 85%` of otherwise-scoreable current rows retained. Current and reference MAE (or empirical coverage) then share the exact current zone/calendar weights. Unadjusted MAE is reported separately. Crossing populations keep all-finite triples separate from target-available triples without filling deferred `TD-16` macro pinball fields.

## 6. Thresholds, persistence, and alert lifecycle

| Condition | Warning | Alert |
|---|---|---|
| Hourly overdue fraction | `> 0.01` | `> 0.05`, or `> 0.01` for 3 consecutive hourly cohorts |
| Feature / prediction JS distance | `>= 0.15` | `>= 0.25` |
| Adjusted MAE increase | relative `>= 0.20` AND absolute `>= 1` pickup/h | relative `>= 0.30` AND absolute `>= 2` pickups/h |
| Adjusted `U01` coverage drop | `>= 0.05` (5 pp) | `>= 0.10` (10 pp) |

When reference MAE is `0`, relative increase is null (`zero_reference`) and satisfies the relative half only when current MAE `> 0` (absolute threshold still required). Improvements never breach.

Statistical alerts need two consecutive eligible daily windows 24 h apart at or above the threshold (first breach sets `pending`; second warning opens warning; two alert-level breaches open/escalate alert). Unknown, inactive, or insufficient-support evaluations break pending streaks without resolving open alerts. Two consecutive healthy daily evaluations resolve an alert (and latched severity stays until resolution).

Delivery warnings open on the first `> 1%` cohort (at 263 zones: 3 overdue keys for warning, 14 for immediate `> 5%` alert, or 3 consecutive `> 1%` cohorts) and resolve after two consecutive `<= 1%` cohorts. Invalid/conflicting payloads and integrity failures raise immediate data-quality alerts. Model inference failures raise immediate operational alerts (resolving after two successful scheduled jobs for that key). Missing worker heartbeats `> 30` wall s (live workers beat every `<= 5 s`) raise operational alerts.

At each daily or finalization boundary, provisional windows append new revisions only when values or support change; only primary once-daily `E` observations advance persistence. At `E + 7d`, windows seal permanently. Condition keys `(run, monitor version, family, sentinel, model/output, horizon, cohort)` track `pending`, `open`, and `resolved` states.

Acknowledgement is orthogonal and never resolves an alert or carries over to a new recurrence episode. Suppression needs a human-entered reason (1–500 chars), expected revision, and bounded expiry in `(virtual_now, virtual_now + 7d]`; it mutes emphasis without stopping evaluations or hiding evidence, and the alert reappears immediately on expiry if still open.

## 7. Reporting, verification, and later amendments

Thresholds and scenarios freeze before fault runs, reporting control alerts, false episodes, missed detections, simulated delays, actual runtime, recovery, support loss, and right-censored outcomes with zero post-hoc threshold tuning. Synthetic fixtures verify JS, constants, missing bins, calendar weights, exact decimal thresholds, zero-reference MAE, alert transitions, delayed scoring, and crash recovery.

- **Admission estimate correction (2026-12-04):** Reading `R02` at 131 origins (942,772,224 bytes, 230,169 pages) led to `v5` estimates (1,156 B/prediction, 1,070,000 B/revision), pushing the doubled projection (7,688,503,892 B) above the 90% limit for `7.75 GiB` (7,489,349,222 B). Resume was rejected without altering history.
- **M06.9 amendment (2026-12-04):** [Protocol 030](research/030-phase06-resource-constrained-experiment-protocol.md) and [ADR 030](architecture-decisions.md#adr-030) bounded `R02` at February 16 00Z phase 3 (14 scored days, 336 + 19 origins; `E9` finalized at `C16`, `E10`–`E15` provisional) with 12-hour `h1`/`h3`/`U01` fault cases.
- **R02 memory-retry evidence (2026-12-05):** At 332 origins, `E9`–`E15` were all provisional (108 feature and 36 prediction episodes open; 0 error/coverage; resource recurrence 148 open after 147 resolved; see [report 032](research/032-phase06-memory-retry-results.md)).
- **Protocol 030 execution (2026-12-05):** `R02` completed 355 origins and finalized `E9`, while all 13 revised controls passed (1,420 primary hashes, 24 per case; `F08` recovered cleanly; see [report 033](research/033-phase06-revised-operational-protocol-results.md)).
- **Durability fix (2026-12-06):** Each new monitoring evidence revision and its non-zone alert observation now commit in one SQLite transaction, and previously committed suppression retries resolve before moving-clock checks so expired suppressions never reactivate ([ADR 031](decisions/031-monitoring-and-command-transaction-boundaries.md), [report 035](research/035-phase06-targeted-remediation.md)).
