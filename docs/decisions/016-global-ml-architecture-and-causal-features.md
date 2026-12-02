# ADR 016: Global direct-horizon ML and causal feature contracts

**Status:** Formally accepted by owner with M04.1 at ddc81a7 on 2026-12-02. Stage A implementation authorized; later gates remain in force.
**Date:** 2026-12-02

## Context

Accepted Phase 03 supplies statistical controls, nullable UTC observations and reusable evaluation contracts. Phase 04 needs proportionate ML comparisons on 16 GB Windows while preserving the recorded-pickup target and information boundary. Per-zone estimators and separate training/inference feature implementations would increase maintenance and leakage risk.

## Decision

Use global models over all 263 mapped zones, separately fitted at 1/3/6/24 elapsed UTC hours; h1 is primary. Preserve latest-completed-hour origins, issuance at origin+1h, timely-observation assumptions and baseline targets. Separate the shared origin-bounded feature builder from scoring-label joins and frozen estimator preprocessing from mutable observation history.

Specify phase04-features-v1 in the [ML specification](../ml-forecasting-specification.md#3-compact-feature-registry-phase04-features-v1): deterministic target-local calendar/reference geography; exact recent/daily/weekly lags; trailing statistics/missingness; historical complete borough/city aggregates; four-week causal seasonal summaries. The largest history interface has 672 exact UTC positions ending at origin. Missing history stays missing before explicit estimator preprocessing. No fitted/self-inclusive target encodings, retrospective audit/R3 features, future observations, external weather or holidays.

Use sparse categorical Ridge and explicit tree category mappings; never interpret zone IDs as continuous measurements. Preserve original IDs and reference metadata. Add small ML-specific modules and reuse existing calculations/contracts where concrete. Keep existing forecasting/preprocessing behavior and canonical publications intact. No generic forecasting framework, API service or feature-store infrastructure.

## Alternatives

Per-zone models; one pooled horizon-as-feature model; recursive forecasting; independently implemented offline/online features; a broad feature-store/framework abstraction.

## Rationale

Global fitting shares data across sparse zones. Direct horizons avoid recursive intermediate forecasts and make availability boundaries explicit. A versioned shared feature contract provides reproducible inference without introducing infrastructure ahead of need.

## Consequences

Each point family has four fitted estimators. Feature construction needs synthetic future-perturbation, prefix-equivalence, missingness, cross-month/year and DST controls before use. Feature schemas, preprocessing and categorical mappings become model artifacts. The existing 2025-specific loader/protocol need a scoped versioned extension rather than silent reinterpretation.

## Limitations

Global models can underrepresent local heterogeneity. Exact elapsed weekly references shift local clock matching at DST. Availability remains a retrospective assumption; coverage does not prove complete reporting. No feature or accuracy claim establishes latent demand or causal relationships. Registry changes after freeze require a new documented experiment decision.
