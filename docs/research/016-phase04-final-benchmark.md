# Phase 04 final benchmark: exposed historical comparison and temporal generalization

**Formal acceptance,2026-12-03:** the owner accepted all Phase04 milestones including M04.10 after successful independent review, supplementary reporting and hosted Windows/Ubuntu run46993581521 at6d64a25. See [acceptance020](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/020-phase04-formal-acceptance.md). This supersedes historical pending-acceptance statements below; original scientific evidence remains unchanged. PR3 regular merge, merged-main CI and exact77-root cleanup are complete; report020 records actual outcomes. TD-16 implementation correction remains deferred; Phase05 has not started.

**Hosted follow-up:** [Windows/Ubuntu run46992975470](https://github.com/C00LOO5/flowcast/actions/runs/46992975470) passed at34931d6 (327 tests each;93.04%/92.24% combined coverage; Ruff passed). This supersedes historical pending-CI status below. Formal owner acceptance remains pending; no merge or phase closure occurred.

**Pre-acceptance update, 2026-12-03:** the owner accepted [independent review018](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/018-phase04-independent-review.md), with no blocking findings. [Supplement019](019-phase04-validation-uncertainty-supplement.md) supplies the six validation raw/final macro quantile pinball losses omitted from the original summary. Original publications, predictions, selection and freeze are unchanged. TD-16's reporting implementation correction is deferred. Hosted Windows/Ubuntu CI and formal owner acceptance remain pending; this update supersedes the historical pending-review status below. Phase 04 is not formally closed.

**Date:** 2026-12-02 (Europe/Berlin). **Status:** M04.9 locally complete; local M04.10 checks passed. Independent review, hosted CI and formal owner acceptance remain separate gates. Phase 04 is not formally closed.

## Authority and frozen methodology

The owner accepted Stage B at 0a8537f6759f9187d449cb07218a9c1ef6be039d and authorized Stage C. Starting development/phase-04 was clean at that revision. Accepted freeze configuration SHA-256 is `2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217`. All 15 original model bundles, fitted transformations, category/feature contracts, source/dependency identities and input hashes were verified before evaluation. No discrepancy with the approved summary was found.

Global direct-horizon forecasting remains across all 263 mapped zones at elapsed UTC h1/3/6/24. ML03 Poisson remains the validation-selected primary model; B05 remains the preselected statistical comparator. All families use F04. Ridge alpha 10000; L1/Poisson T3 (63 leaves, minimum 100 leaf rows, L2=10), fixed 749/1000 rounds; U01 h1 quantiles 0.1/0.5/0.9 inherit L1 T3/749/F04. Raw finite regression outputs are clipped nonnegative without rounding; no ML fallback. Quantiles are independently clipped then rearranged ascending. No tuning, stopping, feature search, calibration or model reselection used final outcomes.

Experiment A uses the original January-August2025 fits, with no refit, for November-December2025 **exposed historical evaluation**. These months were previously inspected; they are not an untouched test set. Experiment B uses fifteen frozen full-January-December2025 refits and evaluates January-March2026. Non-exposure before this experiment is based on the owner confirmation, not independently established. The freeze preceded acquisition/outcome inspection. Later outcome-guided development must explicitly reclassify this period as exposed evaluation evidence.

UTC labels represent [t,t+1h); origin o is issued no earlier than o+1h and forecasts t=o+h. First h-1 evaluation hours remain excluded:0/526/1315/6049 zone-target keys. Features use at most 672 UTC positions [o-671h,o]; observations after origin and scoring-label metadata never enter features. Exact UTC indexing, New York target calendar, missing observations versus genuine zeros and DST masks remain unchanged. Models/transformations stay fixed during evaluation, while completed history updates causally. Statistical persistence retains its full approved history, rather than truncating to the ML lookback.

## Official acquisition and new baseline preprocessing

Only the three approved Yellow Taxi files were acquired serially using existing ingestion, without overwriting raw/reference files. Source links were checked against the [official TLC download page](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Schema/integrity inspection did not drive model changes. All 20 supported columns passed required-type checks and full Parquet reads; timestamp[us] fields remain timezone-naive source-local labels, identifiers integral, and large_string metadata already supported. No schema reinterpretation or dependency change was needed.

| period | rows | bytes | sha256 |
|---|---|---|---|
| 2026-01 | 3724889 | 64165080 | 8b3933fe6f0d7b6d8826613c0dd724edc680ff7c49e2bd4c7635c05102728637 |
| 2026-02 | 3399866 | 58683353 | 5352ca800f29c40a221ed5b0c6392c451fde7fcd236a73651bd5aea74713a26c |
| 2026-03 | 3952451 | 67891249 | d7af794a7ac06cbbb5afb4d1df9e86d84f2e878584de708ff2ffca4bd7d234d9 |

Exact URLs and UTC acquisition/validation timestamps are retained in data/processed/phase04-acquisition-2026-q1-v1. The original reference SHA-256 is `1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed`; all 263 mapped zones are retained, including Newark Airport;264/265 remain special/excluded pickup IDs.

New publication: data/processed/phase04-baseline-2026-q1-v1, baseline only. Its21 output hashes, source/reference identities, row counts, target masks, aggregation conservation and completion manifest passed verification. From11,077,206 source rows,17,242 were excluded under accepted eligibility;11,059,964 baseline pickups remain. Independent raw SQL aggregation found zero hour/zone mismatches, with3,718,952/3,394,829/3,946,183 pickups in January/February/March. UTC positions are744/672/743, totaling567,817 zone-hour rows, all target-available. The March8 spring transition skips local02:00 between01:00 and03:00 while UTC remains consecutive. No nonexistent-hour pickups required disposition. Broad volume diagnostics remain descriptive; no unapproved exclusions or R3 expansion occurred.

Preprocessing took17.5523338s including caller overhead, native peak RSS1,205,932,032 bytes. Separate source-derived verification and independent aggregation/grid checking passed. All 2025 canonical and Phase 03 publications were preserved; no Phase02 regeneration or Phase 03 benchmark rerun occurred.

## All point-model results

MAE units are pickups per zone-hour. Values below use each horizon's identical final all-point-model common support. All B00-B06 and ML01-ML03 results are retained. The validation table is selection evidence; A and B are separate evaluation protocols. A h1 scheduled/common-final/common-native counts are385295/384769/383717; B h1 counts are567817/567817/567817. All horizons' exact counts are in coverage.parquet. A's526 unavailable target keys preserve autumn ambiguity; an additional1052 available targets leave native common support due to missing seasonal references. Fallback-assisted comparisons do not conceal these native losses.

## validation

| model_id | 1 | 3 | 6 | 24 |
|---|---|---|---|---|
| B00 | 22.499265 | 22.510621 | 22.545879 | 22.610956 |
| B01 | 13.495549 | 13.495564 | 13.490029 | 13.538696 |
| B02 | 5.930819 | 11.798932 | 18.684716 | 6.853682 |
| B03 | 6.832128 | 6.827457 | 6.829703 | 6.853682 |
| B04 | 5.053061 | 5.048132 | 5.050383 | 5.031162 |
| B05 | 4.278308 | 4.272568 | 4.273664 | 4.220759 |
| B06 | 5.930819 | 11.798932 | 18.684716 | 6.853682 |
| ML01 | 4.326373 | 4.890113 | 4.991995 | 4.963536 |
| ML02 | 3.645317 | 4.184573 | 4.280294 | 4.239929 |
| ML03 | 3.392986 | 3.842309 | 3.998377 | 4.048597 |

## historical

| model_id | 1 | 3 | 6 | 24 |
|---|---|---|---|---|
| B00 | 21.984892 | 21.964468 | 21.956242 | 21.878636 |
| B01 | 13.392130 | 13.382795 | 13.369394 | 13.357047 |
| B02 | 5.738318 | 11.328284 | 18.004509 | 6.693082 |
| B03 | 6.728644 | 6.706372 | 6.678323 | 6.651074 |
| B04 | 6.915988 | 6.899608 | 6.880619 | 6.897766 |
| B05 | 6.015756 | 5.997594 | 5.975696 | 5.969613 |
| B06 | 5.738318 | 11.328284 | 18.004509 | 6.693082 |
| ML01 | 4.639715 | 5.675765 | 5.946883 | 5.776585 |
| ML02 | 3.902589 | 4.873936 | 5.062218 | 5.082171 |
| ML03 | 3.590038 | 4.419589 | 4.762856 | 4.943022 |

## generalization

| model_id | 1 | 3 | 6 | 24 |
|---|---|---|---|---|
| B00 | 19.478043 | 19.461707 | 19.456247 | 19.489150 |
| B01 | 12.555585 | 12.547862 | 12.541530 | 12.572145 |
| B02 | 5.484432 | 10.737576 | 16.749685 | 6.822156 |
| B03 | 6.879414 | 6.858283 | 6.839423 | 6.822156 |
| B04 | 5.647601 | 5.625422 | 5.604856 | 5.604260 |
| B05 | 4.813456 | 4.789379 | 4.766643 | 4.687010 |
| B06 | 5.484432 | 10.737576 | 16.749685 | 6.822156 |
| ML01 | 4.346320 | 5.087723 | 5.315141 | 5.417101 |
| ML02 | 3.616078 | 4.366153 | 4.512000 | 4.533665 |
| ML03 | 3.249910 | 3.931014 | 4.246401 | 4.322620 |

## Secondary metrics and paired comparisons

WAPE is a ratio. Mean signed error is prediction minus actual. A MASE scales are January-August2025; B scales are full 2025. **Do not compare A and B MASE as the same training scale.** Undefined zero/absent scales and zero-actual denominators remain null with reasons and explicit sample/zone counts. Pooled, per-zone and unweighted defined-zone macro metrics are retained for native/final own/common support.

### historical h1

| model_id | mae | mase | mean_signed_error | rmse | wape |
|---|---|---|---|---|---|
| B05 | 6.015756 | 1.010978 | -1.510468 | 19.985837 | 0.273631 |
| ML01 | 4.639715 | 9.595692 | 0.450852 | 12.947329 | 0.211041 |
| ML02 | 3.902589 | 0.768030 | -0.440925 | 12.061467 | 0.177512 |
| ML03 | 3.590038 | 0.860946 | -0.050180 | 10.444851 | 0.163296 |

### generalization h1

| model_id | mae | mase | mean_signed_error | rmse | wape |
|---|---|---|---|---|---|
| B05 | 4.813456 | 0.918278 | 1.617413 | 15.396072 | 0.247122 |
| ML01 | 4.346320 | 8.332598 | 0.264961 | 12.013390 | 0.223139 |
| ML02 | 3.616078 | 0.734737 | -0.728198 | 11.143099 | 0.185649 |
| ML03 | 3.249910 | 0.812274 | -0.039328 | 9.284862 | 0.166850 |

| period | horizon | absolute_mae_improvement | relative_mae_improvement | sample_count |
|---|---|---|---|---|
| historical | 1 | 2.425718 | 0.403227 | 384769 |
| historical | 3 | 1.578005 | 0.263106 | 384243 |
| historical | 6 | 1.212840 | 0.202962 | 383454 |
| historical | 24 | 1.026591 | 0.171969 | 378720 |
| generalization | 1 | 1.563546 | 0.324828 | 567817 |
| generalization | 3 | 0.858365 | 0.179223 | 567291 |
| generalization | 6 | 0.520242 | 0.109142 | 566502 |
| generalization | 24 | 0.364391 | 0.077745 | 561768 |

Poisson retained the lowest observed pooled MAE across the point registry in both experiments; its preselected primary identity did not change. At2026 h1 its paired improvement over B05 is1.563546 pickups/hour (32.4828%), declining to0.364391 (7.7745%) at h24. Full comparisons against every individual statistical control are retained in paired.parquet/paired-improvements.csv. Retrospective minima in retrospective-statistical-controls.csv are descriptive, never preselected replacements. In A h1 B02/B06 outperform B05 retrospectively, while Poisson also improves over those controls. No significance claim is made.

Negative findings remain: Ridge trails B05 at2026 h3/h6/h24 and has poor h1 MASE (A9.595692, B8.332598), despite some pooled MAE gains. L1 retains lower h1 MASE than Poisson in each experiment, but the predefined primary pooled MAE criterion stays unchanged. Longer-horizon gains narrow; horizon support differs by declared boundary exclusions.

## Clipping and uncertainty

Every ML point model has100% native/final availability and zero fallback on all scheduled A/B keys, including forecasts whose historical target is unavailable for scoring. Nonfinite outputs would remain explicit failures and block completed point evaluation; none occurred. Native means after the declared nonnegative constraint and before fallback; raw output remains separately retained.

| model_id | scheduled | raw_negative_count | clipping_rate | negative_magnitude_sum | negative_magnitude_max | experiment |
|---|---|---|---|---|---|---|
| ML01 | 385295 | 94508 | 0.245287 | 117264.405733 | 20.973806 | A |
| ML02 | 385295 | 9033 | 0.023444 | 344.858449 | 10.001231 | A |
| ML03 | 385295 | 0 | 0.000000 | -0.000000 | 0.000000 | A |
| ML01 | 567817 | 134232 | 0.236400 | 160724.870725 | 23.403370 | B |
| ML02 | 567817 | 14730 | 0.025941 | 373.732364 | 2.417983 | B |
| ML03 | 567817 | 0 | 0.000000 | -0.000000 | 0.000000 | B |

All-horizon and training-activity clipping rates/magnitudes are retained, including separate available-target denominators in A. Poisson clipped zero values at every horizon in both experiments. Raw values/clipping indicators remain intact; no rounding or fallback conceals the weak Ridge behavior.

| period | sample_count | coverage | mean_width | mean_pinball | raw_crossing_count | raw_crossing_rate |
|---|---|---|---|---|---|---|
| validation | 385032 | 0.872221 | 12.879571 | 1.191382 | 10546.000000 | 0.027390 |
| historical | 384769 | 0.858052 | 12.826848 | 1.283894 | 11593.000000 | 0.030130 |
| generalization | 567817 | 0.856563 | 11.879457 | 1.168003 | 18018.000000 | 0.031732 |

Coverage is the empirical inclusive [q0.1,q0.9] interval coverage on available-target complete triples; nominal80% is not a guarantee or calibration claim. Raw crossing rates above use scoring triples; uncertainty-populations.json also records all-finite-triple denominators. All scheduled triples were available. Final ordering/nonnegativity were independently reconstructed. Raw, clipped and rearranged quantiles are preserved, with separate raw/final pinball, zone/borough/activity and macro diagnostics.

Generalization pooled coverage is85.6563%, while the training-defined >10 pickups/hour group has79.0101% coverage and mean width39.47038; sparse groups have higher coverage. Thus pooled overcoverage does not imply uniform calibration. Generalization raw crossings rise to3.1732%. Postprocessing can worsen an individual quantile's pinball even when the average improves; all raw/final losses are retained. Intervals remain marginal, not a joint spatial demand distribution. No recalibration or extra horizon experiment followed.

## Error analysis and interpretation

At h1 Poisson's monthly MAE is3.563752/3.615440 in November/December2025, versus B05's5.144899/6.857350. In January/February/March2026, Poisson is3.202825/3.222017/3.322285 versus B05's5.394512/4.967624/4.092183. Calendar-hour/weekday, borough, training-activity, monthly and per-zone summaries are retained in diagnostics.parquet and metrics.parquet. Improvements are pooled and need not hold in every zone. No diagnostic triggered exclusion or model adaptation.

Validation, historical and generalization differences combine seasonal/activity distributions, different A/B fitting scopes and supports. They cannot establish a causal training-data effect or statistical significance. The accepted F01-F05 ablation, negative F05 addition and bounded Ridge/gain/permutation evidence remain in Stage B, without new searches or causal feature claims.

Figures are retained under final-analysis-v1/mae-by-period-horizon.png and interval-coverage-by-activity.png. These standard Matplotlib figures use the saved numerical tables, with no new fit.

## Refits, resources and exact budget

All 15 approved refits completed: four Ridge, four L1, four Poisson and three h1 quantiles. All eligible2025 targets were used; training samples h1/h3/h6/h24 are2303091/2302565/2301776/2297042, excluding leading-origin positions and unavailable autumn labels. Every learned transform respects cutoff2026-01-01 05:00Z. Fitting workers load2025 only; no2026 label or early stopping enters fitting. B statistical summaries/scales and SES initialization were fitted once on8760 training positions with alpha1/B05 fixed, outside the ML budget.

| key | training_rows | preparation_seconds | fit_seconds | supervised_wall_seconds | native_peak_rss_bytes | sampled_peak_rss_bytes | iterations | convergence_status | roundtrip_max_abs |
|---|---|---|---|---|---|---|---|---|---|
| ML01-h01 | 2303091 | 8.337746 | 31.930783 | 44.738090 | 3920965632 | 3920211968 | 52 | lsqr_tolerance | 0.000000 |
| ML02-h01 | 2303091 | 3.841077 | 119.089554 | 127.390701 | 3470209024 | 3384680448 | 749 | iteration_limit | 0.000000 |
| ML03-h01 | 2303091 | 3.688412 | 192.541372 | 200.800560 | 3460902912 | 3366756352 | 1000 | iteration_limit | 0.000000 |
| U01-q10 | 2303091 | 4.363356 | 185.793054 | 194.992622 | 3476291584 | 3381088256 | 749 | iteration_limit | 0.000000 |
| U01-q50 | 2303091 | 3.331881 | 130.087971 | 137.338439 | 3455373312 | 3369541632 | 749 | iteration_limit | 0.000000 |
| U01-q90 | 2303091 | 3.253328 | 117.278744 | 124.337587 | 3482689536 | 3450441728 | 749 | iteration_limit | 0.000000 |
| ML01-h03 | 2302565 | 3.325092 | 24.771206 | 31.609132 | 3857719296 | 3855192064 | 56 | lsqr_tolerance | 0.000000 |
| ML02-h03 | 2302565 | 3.269217 | 123.696502 | 130.581526 | 3465932800 | 3380420608 | 749 | iteration_limit | 0.000000 |
| ML03-h03 | 2302565 | 3.282668 | 153.468128 | 160.525931 | 3457986560 | 3449225216 | 1000 | iteration_limit | 0.000000 |
| ML01-h06 | 2301776 | 3.311903 | 25.268735 | 32.114181 | 3860230144 | 3858677760 | 53 | lsqr_tolerance | 0.000000 |
| ML02-h06 | 2301776 | 3.295724 | 124.733665 | 131.853025 | 3459301376 | 3423256576 | 749 | iteration_limit | 0.000000 |
| ML03-h06 | 2301776 | 3.257765 | 151.033111 | 158.063236 | 3466858496 | 3381616640 | 1000 | iteration_limit | 0.000000 |
| ML01-h24 | 2297042 | 3.307783 | 24.351007 | 31.196913 | 3842871296 | 3841699840 | 53 | lsqr_tolerance | 0.000000 |
| ML02-h24 | 2297042 | 3.251556 | 119.458000 | 126.400092 | 3457150976 | 3371266048 | 749 | iteration_limit | 0.000000 |
| ML03-h24 | 2297042 | 3.270051 | 149.754114 | 156.849361 | 3453378560 | 3395899392 | 1000 | iteration_limit | 0.000000 |

Four CPU threads, sequential training and workspace spill directories were enforced. Stage C fitting totals1673.2559449s; summed supervised/import-inclusive per-fit wall1788.7913956s, not elapsed project time. Maximum native peak RSS3,920,965,632 bytes (3.65GiB). All per-fit60-minute/8GiB controls and cumulative24-hour envelope held. Temporary spill samples/residuals were zero, with sampling limitations. DuckDB's4GB setting is not a process cap. No GPU/cloud/paid service or dependency change.

The bounded Ridge adapter assembles the existing transform in CSR chunks and avoids a second full training-matrix materialization for verification. Exact matrix equality and coefficient/prediction agreement within 1e-10 were tested synthetically before use. This preserves the solver/alpha/tolerance/feature semantics. An unoptimized full-year memory peak was not measured, so no paired memory-saving benchmark is claimed.

Budget is55/55 completed:3 Stage A pilots +37 Stage B calls +15 Stage C refits. Zero failed/interrupted experimental fits. One Stage C headroom preflight stopped before allocation/training; the owner freed memory. Synthetic tiny unit fits are separate verification, never canonical-data candidates. Existing master ledger was append-only; its original 37 entries and frozen Stage B snapshot remain unchanged. No capacity remains for another experimental fit without an approved amendment.

## Immutable artifacts and reproducibility

- freeze: `data/processed/phase04-stage-b-v1/experiment-freeze-v1`; manifest SHA-256 `157210d9de421a89d2bb4616a67b4610f4a21d34bdf06efc94a42205d7a607c4`.
- acquisition: `data/processed/phase04-acquisition-2026-q1-v1`; manifest SHA-256 `3ac299b3138c6a24363f21b1743635e4bebd593d513f02bfcf49bca76acac553`.
- Q1 baseline: `data/processed/phase04-baseline-2026-q1-v1`; manifest SHA-256 `898eb3841e55dc84a52b62462fb35ee196e5b8036ac785321c22434b85e9b684`.
- refitted models: `data/processed/phase04-stage-c-v1/refitted-models-v1`; manifest SHA-256 `af61dfdaa86c099112a9aa426261d12ee5ef24468efd20c67d15572f4ae389b7`.
- A evaluation: `data/processed/phase04-stage-c-v1/historical-comparison-v1`; manifest SHA-256 `bef51d8bb7b5513859013930e97f0cc601fe2b2645f3cb3bbe655a4a21382036`.
- B evaluation: `data/processed/phase04-stage-c-v1/generalization-v1`; manifest SHA-256 `6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674`.
- final analysis: `data/processed/phase04-stage-c-v1/final-analysis-v1`; manifest SHA-256 `bec3c98ec5b4248bac5be2e438b06a294311a6d838226194e29f7d3ee12b8420`.

Original native model bundles and fitted transformations retain their hashes. The refitted index binds all 15 new bundles through bounded relative paths, the original freeze, configuration/feature/transform identities and full 2025 provenance. Native LightGBM text and Ridge NPZ/JSON serialization passed bounded round-trip checks with maximum difference0.0 for every Stage C fit. Local verification also reproduced24 point-model origin batches and6 quantile batches from causal history.

Reproduction inputs are retained raw/reference data, both canonical publications, original freeze, source snapshots, task files, native bundles, lock/environment and manifests. Commands are scripts/acquire_phase04_2026.py, preprocess_phase04_2026.py, run_ml_stage_c.py, evaluate_ml_stage_c.py, analyze_ml_stage_c.py and verify_phase04.py. These are provenance instructions, not authority to overwrite publications, redownload sources or rerun exhausted training allocations. Existing completed tasks are skipped; immutable destinations are exclusive. Future replay needs a separate owner-approved plan/budget where fitting is required.

## Scientific limits and remaining gates

Recorded pickups describe observed fulfilled-trip records, not latent demand. Hourly observation timeliness is assumed; monthly TLC publication does not demonstrate operational hourly access. Coverage is a proxy, not guaranteed complete reporting. Retrospective reconciliation/audits are not prediction features, and R3 was not expanded. Prior2025 exposure, validation reuse, ML02-led shared feature selection, shared h1 tuning, fixed iteration transfer/Poisson ceiling and limited seasonal history remain. B is one owner-confirmed previously unexamined quarter, not evidence of full-year or multi-year robustness. No significance, causality or calibrated/joint uncertainty claim is made.

TD-13/TD-15 use existing explicit source/reference verification, preserving original bytes and legacy behavior. Exact A engine source snapshots permit strict historical byte verification after publication/metadata-only source maintenance; B snapshots retain its actual execution bytes. TD-14 stays deferred at alpha1. No material defect invalidated evaluation or required extra fitting. Formal independent review, current hosted Windows/Ubuntu CI, owner acceptance and merge remain separate gates. No other agent's review, push, merge, cleanup or Phase 05 work was initiated.

Local verification/test evidence and retention inventory are recorded in [report 017](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/017-phase04-local-verification.md) and the [consolidated retention plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-04-storage-retention.md).
