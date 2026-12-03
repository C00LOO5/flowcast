# ADR 027: Delayed evaluation, monitoring and alerts

**Date:** 2026-12-04. **Status:** Owner-approved methodology principles and engineering
thresholds; exact M06.1 protocol pending Checkpoint A acceptance. No experiment executed.

## Context

All 2025/Q1-2026 outcomes have been examined. Operational replay can verify engineering
and describe exposed historical behavior, but cannot create fresh independent forecasting
evidence. Late inference eligibility and late outcome eligibility solve different problems.

## Decision

Outcome eligibility ends at target_end+7 elapsed days, inclusive, separately from the
24-hour active-history correction horizon. Valid outcomes within that bound may revise
provisional monitoring evidence through append-only revisions. Windows finalize at
window_end+7 days after same-instant deliveries/evaluation. Beyond-deadline deliveries
are recorded, never silently scored or used to rewrite finalized evidence/alert history.

Use fixed full-2025 training-defined feature references, accepted January B prediction/
error references with a declared matured-outcome cutoff and activation, separate model/
horizon/cohort identities, hour-of-week adjustment, existing MASE scales and explicit
support. Preserve paired ML03/B05 comparisons, pooled/macro/per-zone diagnostics and
separate U01 nominal-80% uncalibrated interpretation. Never sum zone intervals citywide.

Use base-2 Jensen–Shannon distance, frozen bins/sentinels and missingness treatment.
Engineering thresholds: overdue fraction >1% warning, >5% alert; distance >=0.15 warning,
>=0.25 alert; MAE increase >=20% AND >=1 pickup/hour warning, >=30% AND >=2 alert;
empirical coverage decline >=0.05 warning, >=0.10 alert. Persistence/support/resolution
rules and zero-reference handling are normative in the
[monitoring specification](../operational-monitoring-specification.md).

Persist alert evidence, condition, severity, acknowledgement, recurrence, suppression
and resolution separately. Missing support never counts as recovery. Human actions
may inspect/pause/resume/acknowledge/suppress; none trains, recalibrates or reselects models.

## Alternatives

Immediate target-file scoring leaks future outcomes. A 24-hour scoring cutoff discards
otherwise useful late truth. Mutable window replacement erases evidence. Unadjusted
pooled drift confounds geography/calendar; repeated significance testing treats correlated
zone-hours incorrectly. Nominal 80% is not an empirically calibrated reference.

## Rationale

Bounded delayed scoring, versioned support and preserved alert history make monitoring
reproducible and scientifically interpretable without reopening accepted experiments.

## Consequences

Freeze references/thresholds before scenario execution; report false alerts, missed
detections, support loss and negative results. January origin forecasts at longer
horizons can mature in February: reference activation must wait for its declared cutoff.
No repeated scenario-driven threshold tuning. The fit ledger remains 55/55.

## Limitations

Thresholds are engineering hypotheses, not validated statistical decision boundaries.
Drift does not establish model failure or causal change. Seven-day finalization leaves
explicit right-censoring. Seasonal/sparse support may prevent alerts; report that state.
