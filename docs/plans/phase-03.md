# Phase 03: Statistical forecasting and baseline evaluation

**Status:** Complete. M03.1-M03.10 and Phase 03 accepted by the owner on 2026-12-02 after accepted independent review and verified hosted Windows/Ubuntu CI at 088d2c9. The closure commit must also pass both current PR jobs before the authorized regular merge. Phase 04 implementation is not started.

The owner accepted M03.1 at 963ec65 and authorized autonomous M03.2-M03.10 implementation and local milestone commits. Work on `development/phase-03`; do not push or merge without authorization. Phase 02 remains complete. The [forecasting specification](../forecasting-specification.md) and ADRs 013-015 define the approved methodology and its concrete protocol. Existing AGENTS.md scientific integrity, scope, approval, retention and Git policies remain binding.

## Scope and outputs

Forecast recorded Yellow Taxi pickups for all 263 mapped zones using the accepted canonical annual publication. Compare B00-B06 at elapsed UTC horizons 1, 3, 6 and 24 hours, with horizon 1 primary. Fit on January-August, select on September-October, and test on November-December using target-time assignment and origin availability restrictions. Primary inputs/targets are baseline; retrospective R3 inputs are scored against the same baseline targets. Use existing dependencies initially. No Phase 02 reconstruction or republishing, advanced model searches or infrastructure expansion.

| Milestone | Dependencies | Expected outputs | Concrete acceptance criteria |
|---|---|---|---|
| M03.1 Architecture and forecasting specification | Accepted onboarding and owner methodology | This plan, forecasting specification, ADRs 013-015, roadmap/log update, local commit | Experiment ignore-rule residue removed without unrelated changes; Phase 03 branch created; model/fitting/missing/support/metric contracts and milestone gates specified; documentation checked; no M03.2 code or benchmarks; owner acceptance recorded |
| M03.2 Dataset loading and evaluation protocol | M03.1 owner approval | `settings.py`, `data.py`, `protocol.py`, synthetic tests and bounded canonical read | Require completion manifest and explicit policy UTC paths; preserve logical nulls, all zones, masks and original provenance; reject scope/schema/key/grid violations; verify exact UTC split conversions, target assignment and horizon/origin boundaries, including first `h-1` boundary exclusions; no source reconstruction |
| M03.3 Metrics and leakage safeguards | M03.2 | `metrics.py`, scale/support contracts, adversarial temporal tests | Known-value formulas/signs match; training-only exact 168h MASE scales; zero/empty denominators explicitly undefined; pooled/per-zone/macro aggregation and native/final intersections reproducible; future-target mutations cannot affect earlier fitting/scales/predictions as applicable; failures cannot silently change population |
| M03.4 Naive and seasonal baselines | M03.2-M03.3 | B00-B05, training statistics and fallback/status tests | All six baseline formulas verified; persistence searches only through origin and records age; exact UTC seasonal lags cross months/DST correctly; B01/B05 use only training; nonrecursive fallback and inactive/missing zones behave as specified; native/final values and availability remain separate |
| M03.5 Statistical forecasting models | M03.4 | B06, fixed candidate-selection protocol, resource measurement record | SES initialization, missing-state hold and origin-bounded updates match hand calculations; no future initialization; one global alpha selected on validation-only primary MAE with deterministic tie handling; bounded runtime/process-memory measurement precedes expansion; no broad search or unapproved dependencies |
| M03.6 Rolling-origin backtesting | M03.3-M03.5 | `backtesting.py`, integrated causal replay and synthetic predictions | Every eligible key generated once; horizons use immutable origin state; fitting, state updates and parameter freeze remain distinct; synthetic future perturbations leave earlier forecasts unchanged; scheduled unavailable targets and model failures retained; no test-based choices or final refit |
| M03.7 Performance and error analysis | M03.6 | `analysis.py`, development/validation metric and coverage reports | Pooled/per-zone/macro and native/fallback-assisted outputs use declared support; error summaries cover local calendar, sparse/inactive zones and horizons; zero-denominator exclusions disclosed; registry/alpha/support and test protocol frozen before test scoring; validation findings are not presented as final test evidence |
| M03.8 R3 sensitivity experiment | M03.7 and frozen primary configuration | Paired input-policy predictions/metrics and concise sensitivity report | Same baseline targets/scales and scheduled keys; R3-only training fits and history with baseline-selected alpha; cross-policy common support and coverage shown; retrospective availability caveat explicit; no extra tuning or data-policy changes; test scoring waits for M03.10 |
| M03.9 CLI and artifact publication | M03.6-M03.8 | Forecast CLI, `artifacts.py`, schemas/manifests and readback/failure tests | Existing commands preserved; frozen configuration is reviewable before test execution; Parquet/JSON contracts round-trip nulls/statuses; source/forecast provenance and hashes complete; exclusive new destination and manifest-last completion tested; no overwrite, raw writes, auto-download or unapproved cleanup |
| M03.10 Final benchmark and verification | M03.7-M03.9 and frozen protocol | Canonical baseline/R3 test benchmark, final report, independent review, phase closure/retention inventory | Execute the frozen test once logically (retries disclosed); report all models/horizons, support/coverage/errors, undefined metrics, timing/memory and limitations; no unresolved material failures; full tests/90% gate/Ruff and Windows/Ubuntu checks pass; one independent review then targeted remediation; reconcile outcomes without test-driven model selection; inventory storage and propose any deletion separately for approval |

M03.8 develops the paired experiment on development/validation data; M03.10 executes its frozen test component. M03.9 may use synthetic and bounded development outputs to verify publication without accessing test labels for model selection. An authorized autonomous implementation may combine tightly dependent implementation work while retaining these acceptance boundaries and evidence.

## Verification and evidence

For each implementation milestone, add meaningful synthetic tests without network dependencies and run the complete suite and Ruff checks. Keep the existing 90% combined statement/branch coverage threshold. Use the existing `.venv` executables and a fresh ignored `data/tmp/` pytest base directory. Record actual commands, timings, failures and limitations in the development log. Do not invent benchmark/resource outcomes. Hosted execution, pushing and merging require appropriate owner authorization; local success does not imply hosted success.

M03.1 is documentation/preparation only: check specification consistency, relative links, Git diff/whitespace and final repository scope. Existing regression gates can be run without adding artificial documentation tests. Do not claim future synthetic controls or forecasts have executed.

## Acceptance boundaries and retained limitations

Timely hourly observation availability is assumed, not established by monthly TLC publication. R3 is retrospective; coverage is a proxy; ambiguous fall UTC targets stay missing; prior full-year EDA included test months. Validation-selected choices require the stated origin boundary exclusions. Initial parameters are not refitted on training plus validation. No material conflict remains within the specified protocol; changes to these choices require owner approval.

Retain canonical Phase 02 inputs/publication, original manifest and acceptance evidence. Phase 03 outputs must preserve dataset lineage and report prediction/support status. At the Phase 03 boundary, inventory generated and ignored storage, retain necessary hashes/manifests/reports, and obtain explicit exact-path deletion approval before cleanup. Deferred Phase 02 Git garbage is outside this milestone.

## M03.1 handoff

The package and artifact contracts are designs, not implemented interfaces. No forecasting source code, new dependencies or benchmarks are part of M03.1. The owner subsequently accepted M03.1 and authorized M03.2-M03.10. See execution progress below.

## Execution progress

- M03.1 accepted: `963ec65`.
- M03.2 complete: explicit manifest/hash/schema/grid/mask loading, protocol and synthetic contracts. January canonical read passed. Full Windows suite: 233 tests, 96.13% coverage, 47.25s; Ruff and offline lock check passed. M03.3 next.

- M03.3 complete: exact metric/scale/support contracts; 236 tests, 96.43% coverage in 50.03s; Ruff passed. M03.2 commit `dfcea02`; M03.4 next.

- M03.4 complete: B00-B05, causal observation state and nonrecursive fallback; 239 tests, 96.71% coverage in 42.84s; Ruff passed. M03.3 commit `3c6adcc`; M03.5 next.

- M03.5 complete: SES and validation-only six-alpha selector, standard-library process memory measurement. 242 tests, 96.50% coverage, 40.05s; Ruff passed. Bounded measurement retained at `data/tmp/m035-resource-20261202.json`. M03.4 commit `3c457e3`; M03.6 next.

- M03.6 complete: rolling-origin replay, scheduled failure retention, coverage and adversarial future/DST controls. 244 tests, 96.69% coverage, 41.18s; Ruff passed. M03.5 commit `5238e80`; M03.7 next.

- M03.7 complete: validation metrics/error analysis and inspected plot, frozen alpha 1.0/model B05 before test scoring; evidence `data/processed/phase03-validation-v1`, report 008. 245 tests, 96.83% coverage, 48.87s; Ruff passed. M03.6 commit `6a48531`; M03.8 next.

- M03.8 validation component complete: paired baseline-target R3 metrics with frozen alpha and explicit support; report 009, evidence `data/processed/phase03-sensitivity-validation-v1`. 246 tests, 96.88% coverage, 39.42s; Ruff passed. M03.7 commit `467166e`; test component remains at M03.10.

- M03.9 complete: frozen-config CLI and incremental typed prediction/evaluation artifacts, manifest-last publication and readback/failure controls. 254 tests, 96.73% coverage, 48.99s; Ruff passed. M03.8 commit `fbe15e7`; M03.10 frozen test execution and final verification next.

- M03.10 local evidence: one frozen test execution at clean `588a8a7`; 21,466,060 predictions and matching evaluations, 120 hashed artifacts, 52.0134418s, peak resident memory 824,418,304 bytes. Verification passed 560 metric reconstructions and 40,710 separate SQL forecast samples in 10.5249658s. Reports 010/011 record actual results, negative findings, reviewer authorship and targeted verifier corrections.
- Final Windows regression: 255 tests in 40.04s, 97.11% combined coverage; Ruff lint/format passed. Storage retention inventory/proposal completed; no deletion. M03.10 is not marked fully complete: independent reviewer approval and current hosted Windows/Ubuntu CI are outstanding. Ready for those acceptance gates; no further model selection or test-informed adjustment is planned.

## Local milestone revisions

| Milestone | Local commit |
|---|---|
| M03.1 | `963ec65` |
| M03.2 | `dfcea02` |
| M03.3 | `3c6adcc` |
| M03.4 | `3c457e3` |
| M03.5 | `5238e80` |
| M03.6 | `6a48531` |
| M03.7 | `467166e` |
| M03.8 | `fbe15e7` |
| M03.9 | `588a8a7` |
| M03.10 local evidence | `8e45da5` |

## Recovery and remaining authority

Canonical data and the frozen configuration are unchanged. Retain `phase03-validation-v1`, `phase03-sensitivity-validation-v1`, `phase03-test-v1` and `phase03-final-analysis-v1` under data/processed, named coverage/resource/verification evidence under data/tmp, and the [storage retention proposal](phase-03-storage-retention.md). No active benchmark remains. Read reports 010/011 and the final Git status before resuming. The independent review gate is now satisfied; report 012 records its authorship and results. The owner authorized pushing development/phase-03 to origin and creating a PR into main if required for hosted CI. The owner subsequently authorized a regular PR #2 merge after both final-head CI jobs pass, and the original 32-path cleanup scope, now completed. Force-push, history rewriting, branch deletion and any additional cleanup remain unauthorized. Do not rerun or retune forecasts to improve the held-out results.

## Pre-acceptance closure: 2026-12-02

The owner accepted the independent review of `8e45da5211d194bc3b9b15e298be5fd94ca70386`: no Critical/High/Medium findings; one Low portability finding, deferred as TD-15. Report 012 records the independent author's full reconstruction/metric/selection evidence and scratch-calculation corrections separately from production findings and closure-task checks. The review gate is satisfied. Historical execution entries above retain their earlier pending-review state; this entry and the current status supersede them.

Only documentation/status/debt/qualification updates are required. No loader, manifest, model, parameter, population, benchmark, dependency or retained-artifact change is made. SES alpha-1 equivalence is qualified by all canonical zones having training observations; it is not universal for zones first observed during evaluation. No new comprehensive review, benchmark/regression rerun, preprocessing or Phase 04 work is part of this closure.

Current hosted Python 3.12 Windows and Ubuntu jobs must both pass before formal completion. The existing workflow triggers on PRs into main, not pushes to development/phase-03 alone. Commit the closure documentation, verify branch/tree, push only development/phase-03 to origin, and create the authorized PR if needed. Report actual CI status without merging or prematurely marking Phase 03 complete.

## Formal acceptance: 2026-12-02

The owner granted Phase 03 acceptance conditional on confirming the reported CI. Direct API checks confirmed PR #2 head `088d2c9732ddcba134cf9ef95816d6ca1e9a40c4`, successful run **46854041673**, Windows job **143365839687** (77s) and Ubuntu job **143365839961** (43s). Both passed checkout/setup, locked dependencies, Ruff and pytest/coverage. Independent review 012 is already accepted. **M03.10 and Phase 03 are formally accepted.** This supersedes historical pending-gate entries above without rewriting their evidence.

[Acceptance record 013](../research/013-phase03-formal-acceptance.md) records exact CI evidence, owner authority, final-head merge gating, limitations, and completed cleanup. The owner-approved original 32 fixture/cache roots were removed: 46,451,807 gross bytes, 46,398,999 net after the 52,808-byte retained execution record; 258 retained file hashes and 20,672 protected-file metadata records matched. Actual removed paths and checkpoint sizes remain in the storage retention record and ignored closure execution JSON. No further deletion is authorized.

Push the documentation closure commit on development/phase-03, verify success of both jobs at that exact final PR head, then merge PR #2 using a regular merge commit and synchronize main by fast-forward. Record final API/head/job/merge details in the closure evidence and handoff. Preserve all milestone commits and branches. The forecasting implementation, frozen choices, benchmark results and deferred TD-15 remain unchanged. No further review/benchmark/Phase 04 implementation is required or authorized here.
