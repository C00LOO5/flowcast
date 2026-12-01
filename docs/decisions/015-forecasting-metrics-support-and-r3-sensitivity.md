# ADR 015: Forecasting metrics, comparison support and R3 sensitivity

**Status:** Accepted owner methodology; concrete M03.1 scoring protocol pending milestone review.
**Date:** 2026-12-01

## Context

Zero-heavy zone counts, unavailable targets, fallback predictions and retrospective reconciliation can make apparently comparable forecast scores measure different populations or objectives.

## Decision

Use pooled validation MAE at horizon 1 on all-model fallback-assisted common support for primary model selection, ties by model ID. Also report RMSE, WAPE, MASE, mean signed forecast error and native/final coverage. Signed error is prediction minus actual. MASE uses each zone's baseline training-only mean absolute exact-168h difference for every model, horizon and policy. Undefined scales/denominators remain null with reasons; no epsilons. Report pooled/per-zone/macro metrics and their actual sample/zone denominators.

Define the scheduled population before model execution, retain missing-target/failure status and publish support membership/exclusions. Report native-only and fallback-assisted comparisons separately on their corresponding common intersections. Own-support scores are diagnostic, not primary rankings. Unresolved implementation failures block final acceptance rather than disappearing through support intersection.

Primary inputs and scoring targets use baseline. Secondary inputs use retrospective R3 but scoring targets and MASE scales remain baseline. Use identical schedules, paired support, frozen baseline-selected alpha and policy-specific training/history. Keep the experiment to the same B00-B06 registry and concise paired summaries, without extra tuning. Exact formulas, masks and artifact contracts are in the [specification](../forecasting-specification.md).

## Alternatives

MAPE-led selection; epsilon denominators; comparing models on silently different valid rows; automatic missing-target zero filling; comparing baseline scores with R3-target scores; and independent extensive R3 tuning.

## Rationale

A fixed scoring target isolates the effect of historical input policy. Common support and explicit coverage expose missing forecasts. Training-only scaling prevents leakage, while undefined values honestly represent constant and zero-demand cases.

## Consequences

MASE can exclude zones with valid MAE/RMSE, so defined-scale support counts are mandatory. Pooled WAPE is a ratio of sums; macro WAPE is a different statistic with its own defined-zone count. Native and fallback-assisted rankings may use different support and require separate interpretation.

## Limitations

Intersection scores alone do not measure prediction availability; coverage must accompany them. R3 remains retrospective and financial cancellation does not prove physical trip occurrence. Improved forecast scores cannot establish a superior latent-demand measurement.
