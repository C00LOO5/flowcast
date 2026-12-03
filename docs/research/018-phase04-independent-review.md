# Phase 04 independent review

**Formal acceptance,2026-12-03:** the owner accepted all Phase04 milestones including M04.10 after successful independent review, supplementary reporting and hosted Windows/Ubuntu run46993581521 at6d64a25. See [acceptance020](020-phase04-formal-acceptance.md). This supersedes historical pending-acceptance statements below; original scientific evidence remains unchanged. PR3 regular merge, merged-main CI and exact77-root cleanup are complete; report020 records actual outcomes. TD-16 implementation correction remains deferred; Phase05 has not started.

**Hosted follow-up:** [run46992975470](https://github.com/C00LOO5/flowcast/actions/runs/46992975470) passed at34931d6: Windows327 tests/91.60s/93.04% combined coverage; Ubuntu327/69.99s/92.24%; Ruff passed on both and90% gate unchanged. These are subsequent hosted results, not reviewer calculations. Evidence/log hashes are retained under `data/processed/phase04-hosted-ci-v1/run-46992975470/`. [PR3](https://github.com/C00LOO5/flowcast/pull/3) remains open, unmerged; formal owner acceptance is pending. Historical pending-hosted-CI statements below describe the review/preparation checkpoint.

**Recorded:** 2026-12-03 (Europe/Berlin). **Verdict:** Accept pending hosted CI. The owner accepted the completed independent review. Critical: **0**; High: **0**; Medium: **0**; Low: **1**. No blocking scientific or engineering defect was identified. Formal Phase 04 owner acceptance remains pending.

## Reviewed revision, attribution and scope

Reviewed branch: `development/phase-04`; revision: `3806e5af95163629e30f0d6ed90216a98f2789fc`. This documentation session verified that exact HEAD and a clean working tree before making changes. The review concerns the completed M04.2-M04.10 implementation and retained Stage A/B/C evidence, accepted specifications and ADRs 016-019. It did not authorize Phase 05.

The calculations and regression results below are **completed independent reviewer evidence**, not calculations or test runs performed by this documentation session. The retained final scripts, numerical results and run output were inspected and copied byte-for-byte; the independent review was not rerun. Reviewer regression timing, Ruff outcome and the 15-month hash count are supplied in the owner's accepted review summary; the retained artifact-verifier output is not itself a full pytest transcript. New supplementary macro calculations are separately attributed in [report 019](019-phase04-validation-uncertainty-supplement.md).

## Evidence retention and provenance

Original files remain under `data/tmp/`. Retained copies are under `data/processed/phase04-independent-review-v1/`, outside future disposable fixture roots. `manifest.json` binds hashes, original paths, original modification timestamps, byte sizes, reviewed revision, preservation timestamp and attribution. A copy of the preservation script records this session's copying procedure. Preserve this publication, the original inputs and required execution/source snapshots before any separately approved cleanup.

Retained review manifest SHA-256: `644682666f74f4fac119910e1f80b69aa8ac07f70876ecde07c9dfcd4b43a02f`.

| Retained file | SHA-256 |
|---|---|
| `independent-phase04-results.json` | `227c9943c3d1a358c2dabbf2934b5c436d5d73b4f3e0258abb459fe661cb5fe7` |
| `independent_phase04_review.py` | `32a7373c7118630c93be68a436d74975d34532f0156d398c873d4c4a804c1ba2` |
| `independent_phase04_controls.py` | `e69f31d1fc29fe895625ffa07c62a0807fae9dbd6af7d7c3460b11eebca08841` |
| `independent-phase04-run.txt` | `c5d45b0f148cbbf52b1351b573eed5b67756d61da1ab44f849c3e37629c91839` |
| `.coverage-independent-phase04` | `9147a3925db6cab659cb7347b6af57e2ae50a311dd1f4c7d9326b8af01923a4d` |

## Methodology and extent of verification

The reviewer inspected contracts and temporal controls, recomputed metrics from retained predictions and labels with direct NumPy calculations, independently aggregated Q1 raw pickup records with DuckDB, loaded final model bundles and reconstructed sampled predictions. Hash checks establish byte integrity; numerical controls establish agreement for their stated populations. Neither demonstrates unrecorded human activity or universal correctness.

| Evidence class | Completed independent evidence |
|---|---|
| Artifact integrity | **665 child-artifact hashes across 186 manifests**, plus **15 monthly raw-file hashes** |
| Point metric reconstruction | **8,000 metric values**, covering MAE, RMSE, WAPE, MASE and signed error across experiments, horizons, model/support modes, pooled and selected zone populations; additional macro/support controls |
| Full Q1 raw aggregation | Complete local zone-hour aggregation, **zero mismatches** against the canonical baseline publication |
| Model loading and sampled inference | **30 final bundles**, **60 batches** across **263 zones**, **15,780 raw predictions**, maximum absolute difference **0.0** |
| Regression | **327 tests passed in 116.98 seconds**, **93.00% combined statement/branch coverage**; Ruff lint and formatting passed |
| Historical measurement inspection | Fit ledger, convergence/iterations, runtime, native RSS and retention records inspected; no new resource benchmark claimed |
| Non-exposure | Owner confirmation of no prior Q1-2026 examination; not independently established |

The 8,000 count is not a claim that every possible metric cell was separately reconstructed. The inference result is sampled over origins, not a reconstruction of every prediction in A/B. The raw aggregation control covers the complete Q1 population, rather than a sample.

## Scientific and temporal integrity

The accepted target remains recorded Yellow Taxi pickups across 263 mapped zones, with unreconciled baseline primary. Exact elapsed UTC indexing, missing versus zero, local calendar/DST treatment, source coverage and completed-hour issuance remain explicit. An observation labelled 03:00 UTC completes at 04:00 UTC. Shared feature generation is origin-bounded and separate from scoring-label joins, with at most 672 positions from origin minus 671 hours through origin.

The reviewer inspected fitting cutoffs and inherited configurations and used future-observation perturbation controls for selected h1 models in each experiment. Sampled NumPy controls reconstructed recent/seasonal lags, trailing means/counts/population standard deviations and complete city aggregates. The additional controls reconstructed fold-fitted numerical medians, means and scales for selected columns over complete eligible D1/D2/A/B h1 fitting samples. This is stronger than merely loading stored transformations, but is not independent reconstruction of every transformed feature or every training sample.

## Selection and freeze verification

The review reconstructed development candidate scores and fixed-iteration derivation from retained fold predictions/history, checked five cumulative ablation fits and final validation selection. The controls matched **16 full-population validation MAEs** for B05/ML01/ML02/ML03 across four horizons. F04 remains the predefined-rule selection. Ridge uses alpha 10000; L1/Poisson use T3 (63 leaves, minimum 100 rows, L2=10), with fixed 749/1000 rounds. U01 inherits L1 T3/F04/749 at h1. ML03 remains validation-selected primary; B05 remains the preselected statistical comparator. Retrospective best results do not replace selection.

The configuration freeze precedes final outcome evaluation and binds model/feature/selection/metric/refit policies, source identities and input provenance. The reviewer found no blocking evidence of outcome-driven reselection. Repository evidence does not establish unrecorded activity.

## Experiments A and B

Experiment A preserves January-August training, September-October validation and no final refit before November-December comparison. This comparison period was previously exposed and is **not an untouched test set**. The reviewer checked retained Phase 03 alignment, targets, scales, support, statistical predictions and common-key/availability rules, including first h-1 boundary exclusions.

Experiment B uses frozen full-2025 refits and separate January-March 2026 evaluation. Statistical comparators and training-only scales share the approved full-year fitting scope; B05 was not reselected. Historical state can update causally with parameters fixed. Late-2025 context, issuance/fitting boundaries, no evaluation early stopping and inherited iterations were checked. A/B MASE remain separate because their scales differ. The owner's prior non-exposure confirmation remains testimony; subsequent outcome-guided development must reclassify Q1 as exposed evidence.

Independent h1 MAEs matched the retained reports: A ML03 **3.5900378076953148** versus B05 **6.015755783274613**; B ML03 **3.249909883191878** versus B05 **4.813456195423835**. Longer-horizon results, negative Ridge comparisons and all controls remain in [benchmark 016](016-phase04-final-benchmark.md). No performance threshold was imposed for acceptance.

## Complete Q1 raw aggregation controls

The reviewer grouped raw pickup records with the accepted mapped-zone and half-open local source-month restrictions, checked canonical local/UTC mapping and availability/conservation, and found zero zone-hour mismatches for every month. This does not resolve inherent source-reporting uncertainty or demonstrate hourly operational delivery.

| Month | Retained mapped pickups | Canonical UTC rows | Mismatches |
|---|---:|---:|---:|
| January 2026 | 3,718,952 | 195,672 | 0 |
| February 2026 | 3,394,829 | 176,736 | 0 |
| March 2026 | 3,946,183 | 195,409 | 0 |

## Prediction and uncertainty reconstruction

All 30 final bundles loaded successfully. Two origins per bundle covered all 263 zones, producing 60 sampled batches and 15,780 raw predictions; maximum absolute difference from retained predictions was 0.0. The sample includes point and quantile models in both A/B. Native/final coverage, explicit failures, raw clipping and training-defined activity diagnostics were checked. No ML fallback conceals native failure.

The reviewer reconstructed nonnegative clipping, ascending quantile rearrangement, crossings, pinball loss, interval width and inclusive coverage on the validation/A/B populations and activity groups. Pooled coverage/width matched: validation **0.8722210102017495 / 12.879571208758751**, A **0.8580524938339628 / 12.82684771040676**, B **0.8565629419337568 / 11.879456506650216**. Raw crossing counts were **10,546 / 11,593 / 18,018** respectively. B high-activity coverage was **0.7901010305697082**. Nominal 80% intervals do not guarantee calibrated, uniform or joint spatial coverage.

## Fit budget, resources and regression

The reviewer inspected 18 development, five ablation, 11 remaining point, three quantile and 15 full-year refit calls, plus the three Stage A pilots: **55/55 completed**. Failed/interrupted experimental fits: zero. Synthetic test fits are separate. No further experimental fitting is authorized. The insufficient-memory preflight allocated no fit.

Inspected historical nonpilot supervised wall times sum to **4,894.402444000036 seconds**, with maximum recorded native RSS **5,836,312,576 bytes**. These are retained execution measurements, not measurements repeated by the reviewer or this session. Sequential four-thread CPU controls and bounded-resource supervision remain in force; DuckDB's configured memory is not a process cap. Stage C resource details remain in reports 016/017.

The independent regression result is **327 passed / 116.98 seconds / 93.00% combined coverage** and Ruff passed. The implementation session's earlier **117.03-second** regression in report 017 is distinct. Hosted Windows/Ubuntu CI is a separate pending gate; local/reviewer checks do not substitute for it. The 90% gate is unchanged.

## Finding, scratch verifiers and limitations

**Low, TD-16:** the validation uncertainty macro row omits individual raw/final q10/q50/q90 pinball fields, despite defined per-zone metrics. This affects reporting only, not predictions, pooled/per-zone losses, model selection or final evaluation. [Supplement 019](019-phase04-validation-uncertainty-supplement.md) fills the reporting gap from retained per-zone values using two numerical methods. The frozen publication is unchanged. The underlying implementation correction in `ml_uncertainty.py` and its `ml_analysis.py` publication path is deferred until that reporting component is next materially revised.

The retained scratch verifiers are the reviewer's final versions, preserved without formatting or code changes. Their explicit numerical tolerance and defined-value masking remain visible. In particular, the fitted-transform controls exclude boolean feature columns from numerical-transform indexing, and use eligible labels before each fold cutoff. Intermediate failed scratch revisions and a complete correction transcript are not present in the supplied evidence; no specific missing failure history is reconstructed here. Scratch-verifier adjustment must not be represented as production remediation or failed experimental training. The final result/output records successful checks; the accepted owner summary records no blocking defect.

Limits remain: sampled inference and selected transformation-column reconstruction; production readers/feature interfaces reused alongside independent formula checks; hash equality does not prove methodology; owner testimony cannot prove non-exposure; finite histories and a single future quarter limit generalization. Timely observations, coverage proxy, autumn ambiguity, exposed 2025 evidence, validation reuse, shared h1/ML02-led choices and Poisson iteration cap remain disclosed. Feature importance is not causal evidence. No new calibration/search was performed.

## Recommendation and current pre-acceptance work

The **independent review gate is satisfied** with no Critical/High/Medium findings. The Low reporting omission is supplemented, while its implementation correction remains deferred. This documentation session preserved reviewer evidence, calculated only the six supplementary metrics, checked immutable anchors and prepared hosted CI. It did not repeat the review, train models or rerun full benchmarks.

Freeze SHA-256 remains `2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217`; generalization manifest remains `6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674`. The [updated retention inventory](../plans/phase-04-storage-retention.md) protects reviewer evidence and separates disposable fixtures. No cleanup occurred.

Recommend acceptance after current hosted Windows/Ubuntu CI and formal owner decision. Push/PR/CI are now authorized; merge, formal closure, cleanup and Phase 05 are not. Actual hosted results must be recorded separately when observed.

Proportionate pre-commit verification passed:94 local Markdown file links, all four new publication child-hash sets, unchanged freeze/generalization/source-summary hashes, hand-calculated supplementary aggregation/undefined/failure checks, Ruff lint,165-file formatting and whitespace checks. No full review/regression/benchmark rerun was performed. The retention proposal is now77 roots/273,830,595 logical bytes; no deletion occurred.
