# ADR 017: Exposed 2025 comparison and separate 2026 generalization

**Status:** Formally accepted with M04.1. Owner confirmed 2026 non-exposure on 2026-12-02; January-March 2026 reserved for independent temporal generalization.
**Date:** 2026-12-02

## Context

November-December 2025 outcomes have been inspected. They remain useful for comparison with accepted statistical results but cannot be a fresh project test set. New data can provide separate evidence without reopening accepted phases. Full-2025 refitting for a future period differs from Phase 03's accepted no-refit experiment and needs an explicit new protocol.

## Decision

The owner confirms no prior examination of January-March 2026 Yellow Taxi data or forecasting outcomes. This satisfies the prerequisite on owner testimony, not independent verification. No acquisition/exploration/evaluation before authorized M04.9 and full configuration/feature/selection/evaluation freezing. Authorized schema/integrity validation cannot be used for performance-driven model adjustments. Outcome-driven subsequent development explicitly reclassifies the period as exposed evidence. This confirmation supersedes conditional/pending wording in historical planning descriptions.

Adopt phase04-v1 with two h1 expanding development folds: January-May fit/June evaluation, then January-June fit/July evaluation. Use January-August fit/September-October final validation; freeze all model/features/uncertainty choices before November-December historical comparison, with no final refit in Experiment A. Fit transformations and parameters only within each fitting scope. Never call November-December untouched.

Experiment B evaluates January-March 2026, conditional on recorded owner confirmation that its outcomes have not informed project decisions. Freeze dates/configurations/features/metrics/selection/refit rules before inspecting B outcomes. Refit frozen configurations and statistical summaries on eligible full-2025 data, retaining alpha 1.0 and B05 as the preselected statistical comparator. Compute full-2025 baseline MASE scales and report B separately from A. No selection, early stopping or calibration on B.

Retain target-time splits, causal history updates and first h-1 boundary exclusions: 0/2/5/23 hours per evaluation period, with issuance no earlier than fitting/selection availability. Exact local/UTC bounds and training-start exclusions are in [specification section 2](../ml-forecasting-specification.md#2-temporal-protocol-phase04-v1).

Acquire official 2026 sources serially only after authorization; validate supported schemas/reference/coverage/DST and publish new baseline-only immutable data. Combine explicit consumed 2025/2026 UTC partitions for cross-year context without changing canonical 2025 or Phase 03 artifacts. Material schema/target changes require approval. R3 expansion is outside current scope.

## Alternatives

Use only exposed 2025 evaluation; replace all historical comparisons with 2026; claim inspected months remain untouched; adaptively refit/tune within 2026; regenerate the existing annual publication.

## Rationale

Separate experiments preserve historical comparability and offer an additional chronological evaluation. Explicit non-exposure and refit rules prevent stronger claims than the evidence supports. Training-scope-specific scaling and identical paired supports preserve meaningful comparisons.

## Consequences

Experiment B needs additional acquisition/preprocessing, a versioned cross-year scope and statistical comparator execution. B is gated by owner confirmation, not independent proof of non-exposure. Full-2025 refits are separate artifacts from A. Subsequent use of B outcomes for development reclassifies it as exposed evidence.

## Limitations

One quarter does not establish full-year or multi-year robustness. Monthly reporting does not establish prompt real-time inputs. Existing target/coverage/DST limitations persist. This ADR supplements ADRs 014/015 for new experiments and does not change the accepted Phase 03 benchmark.

## Authorized implementation record

After formally accepting Stage B, the owner authorized Stage C on 2026-12-02. The accepted freeze preceded serial Q1 acquisition and outcome evaluation. M04.9 executed both experiments exactly within the accepted temporal scopes: A without refit and B after fifteen frozen full-2025 refits plus fixed statistical summaries/scales. No outcome-driven reselection/calibration occurred. A remains exposed historical evidence; B was owner-confirmed previously unexamined before this frozen experiment. Later outcome-guided development requires explicit exposed-evidence reclassification. Results and separate A/B MASE are in report 016; local verification017 passed. Independent review, hosted CI and formal owner acceptance remain separate gates.
