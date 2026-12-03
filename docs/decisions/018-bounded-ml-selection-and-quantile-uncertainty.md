# ADR 018: Bounded model selection, ablations and quantile uncertainty

**Status:** Formally accepted by owner with M04.1 at ddc81a7 on 2026-12-02. Stage A implementation authorized; later gates remain in force.
**Date:** 2026-12-02

## Context

FlowCast needs meaningful linear/nonlinear comparisons and a bounded probabilistic experiment without an expensive model zoo. Selection must finish before exposed historical scoring and separate generalization. Native prediction quality, missing predictions and fallback support must remain visible.

## Decision

Retain B00-B06. Add ML01 global Ridge; ML02 LightGBM L1; ML03 LightGBM Poisson; U01 LightGBM quantiles 0.1/0.5/0.9 at h1 only. Use three predefined candidates per point family, two h1 folds and F03. Select configurations by pooled combined-fold final MAE, exact ties by candidate ID. Transfer h1 configurations to other horizons. Tree development uses at most 1000 rounds with 50-round MAE early stopping; selected families use the rounded-up median fold best iteration, fixed for subsequent fits.

Use selected ML02 configuration for five cumulative h1 validation ablations F01-F05; exact MAE ties select the smaller set. Share the chosen set across families/U01, disclosing possible advantage to ML02. Final point selection uses pooled fallback-assisted h1 validation MAE on declared B00-B06/ML01-ML03 common support, ties ascending model ID. Preserve B05's preselected status independently of new or retrospective rankings.

For finite unconstrained ML outputs apply max(0,raw), retaining raw values/clipping fields. No rounding; nonfinite results and implementation/contract failures stay explicit failures. Initial ML fallback is none; native missing-feature processing is not fallback. Preserve statistical fallback rules and report native/final coverage and support loss.

U01 inherits ML02 configuration/iterations/features without extra search or calibration. Retain raw quantiles/crossings, clip finite values nonnegative then sort the triple. Report pinball loss, nominal-80% interval empirical coverage/width, availability and training-defined zone/activity diagnostics. A nominal interval is not a calibrated-coverage claim. No 2026 calibration or additional horizons.

Cap ML training at 55 calls including three resource pilots and 15 full-2025 B refits. Exact configurations, fit ledger, iteration ceilings, permutation budget and failure/budget-amendment rules are in [specification sections 4-6](../ml-forecasting-specification.md#4-model-registry-and-bounded-configurations). No XGBoost, deep learning, Optuna, MLflow, Ray or SHAP.

## Alternatives

Broad automated searches; per-zone/per-horizon tuning; quantile search/calibration on final outcomes; silent clipping/fallback; selecting the best historical or 2026 result after inspection.

## Rationale

Ridge gives an interpretable linear control, L1 aligns with primary MAE, and Poisson is a count-oriented alternative without asserting a correct distribution. A finite fit ledger limits researcher flexibility and local resource use. A fixed quantile experiment adds uncertainty evidence without hiding nominal/empirical differences.

## Consequences

All scores, selections, iteration counts and failed/aborted attempts must be recorded. Extra search/retries require an explicit budget amendment. Predictive constraints require a new artifact version; legacy Phase 03 negative-output behavior remains unchanged. Model/feature/uncertainty choices freeze together before M04.9. Negative findings satisfy scientific acceptance when correctness/evidence gates pass; no predetermined percentage improvement.

## Limitations

Shared h1 tuning can be suboptimal at other horizons. Fixed iteration transfer and ML02-led feature selection bound cost at the expense of exhaustive optimization. Quantile rearrangement is not calibration. Correlated observations/features complicate permutation interpretation; importance is not causal evidence.
