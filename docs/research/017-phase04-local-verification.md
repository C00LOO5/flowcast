# Phase 04 local completion verification

**Formal acceptance,2026-12-03:** the owner accepted all Phase04 milestones including M04.10 after successful independent review, supplementary reporting and hosted Windows/Ubuntu run46993581521 at6d64a25. See [acceptance020](020-phase04-formal-acceptance.md). This supersedes historical pending-acceptance statements below; original scientific evidence remains unchanged. PR3 regular merge, merged-main CI and exact77-root cleanup are complete; report020 records actual outcomes. TD-16 implementation correction remains deferred; Phase05 has not started.

**Hosted follow-up:** [run46992975470](https://github.com/C00LOO5/flowcast/actions/runs/46992975470) passed at34931d6: Windows327 tests/91.60s/93.04% combined coverage, Ubuntu327/69.99s/92.24%, Ruff passed on both. Hosted evidence is retained under `data/processed/phase04-hosted-ci-v1/run-46992975470/`, separately attributed from reviewer/local checks. No workflow/gate changes or remediation. Formal owner acceptance remains pending; historical pending-hosted-CI statements below are superseded for the cited revision.

**Pre-acceptance update, 2026-12-03:** the [independent review018](018-phase04-independent-review.md) is owner-accepted, no Critical/High/Medium findings. Reviewer regression327 tests/116.98s/93.00% is distinct from this implementation report's117.03s run. [Supplement019](019-phase04-validation-uncertainty-supplement.md) completes Low TD-16 reporting evidence without changing frozen artifacts; the implementation correction is deferred. Hosted Windows/Ubuntu CI and formal owner acceptance remain pending. Historical pending-review statements below describe the original checkpoint, not the current gate status.

**Date:** 2026-12-02 (Europe/Berlin). **Status:** M04.10 locally complete, pending independent review, hosted CI and formal owner acceptance. Phase 04 is not formally closed.

## Scope and verification approach

Performed one proportionate comprehensive local verification after frozen A/B evaluation, followed by the required full regression suite and Ruff checks. No independent review agent was started. No post-result tuning, extra experimental fit, blanket experiment rerun or repeated unrestricted audit was performed. The benchmark and negative findings are in [report 016](016-phase04-final-benchmark.md).

The local verifier is scripts/verify_phase04.py. It performs no fitting or selection. Existing source-identity-v1 verification remains strict: original model sources/dependencies and reference digests are validated; A/B execution-engine byte identities are checked against retained exact source snapshots. This uses the existing explicit source-root argument, not another normalization or a silent verification bypass. Accepted Phase 03 fingerprints/manifests remain unchanged. The A snapshot predates model-index portability/schema guards and a metadata-only line wrap; its recorded execution bytes remain available exactly. B snapshots retain the executed later module bytes.

## Executed evidence

- Freeze configuration matched accepted SHA-256 `2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217`; all 15 original bundles passed real CLI validation before evaluation.
- Fifteen full 2025 task/configuration identities, fitting boundaries, complete eligible populations, transforms, native serialization, worker supervision and resource records passed. All 15 refits completed; original 37 Stage B ledger entries match the immutable frozen snapshot exactly. Total experimental consumption is55/55, with no failed/interrupted fit or automatic retry.
- All 108 canonical2025, 120 Phase 03 test and 21 new Q1 preprocessing artifact hashes passed. Raw source/reference hashes were verified for all retained 2025 and new 2026 source periods. Existing canonical publications were not regenerated.
- New Q1 source-derived preprocessing verification passed; separate independent raw two-column eligibility/hourly aggregation found zero mismatches. UTC row counts, masks, full Parquet/schema readability, reference identity and March spring-DST controls passed. New targets total 11,059,964 pickups across 567,817 zone-hour keys.
- Exact A/B scheduled keys and target timestamps, first h-1 exclusions, native/final common support and typed prediction/scoring schemas passed at every horizon. Retained A controls had exact key/target/mask/scale/support alignment; no Phase 03 rerun was needed.
- Independent NumPy reconstruction checked MAE, RMSE, WAPE, MASE and signed error for all three ML families at h1/h24 on native/final common support, plus B05 final-common controls. These are140 pooled loss comparisons, with additional representative training-only exact168h scales. No epsilon replaces undefined denominators/scales.
- Twenty-four point-model first-origin batches and six quantile batches reproduced stored predictions from the shared causal inference interface at 1e-6 absolute/relative tolerance. Two full-panel future-observation perturbation checks left origin features unchanged. The2026 first-origin context spans the approved late 2025 history, and fitting-label counts match eligible2025 only.
- Quantile raw/final pinball, nonnegative clipping, ascending rearrangement, inclusive coverage and mean width were independently reconstructed for both experiments. Raw and final outputs/masks remain retained; there is no calibration or joint-spatial claim.
- Every refit serialization check recorded maximum absolute prediction difference 0.0 on its declared bounded verification rows. Models/transformations stay fixed during evaluation, while completed observation state updates causally.

The comprehensive local verifier passed in 27.0046424 seconds. Evidence: data/tmp/phase04-stage-c/local-verification.json. This is local implementation verification with independent arithmetic/aggregation controls, not the separately gated independent Phase 04 review.

## Regression and lint

Executed using the uv-managed existing environment, without dependency or lock updates:

```powershell
$env:COVERAGE_FILE='data/tmp/.coverage-phase04-stage-c-final'
.venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/phase04-stage-c-final-01 -o cache_dir=data/tmp/phase04-stage-c-cache-final --cov=flowcast --cov-report=term:skip-covered
.venv/Scripts/ruff.exe check . --no-cache
.venv/Scripts/ruff.exe format --check . --no-cache
```

**327 tests passed in 117.03 seconds ; 93.00% combined statement/branch coverage**, unchanged 90% gate. Ruff lint passed and all 162 files passed formatting. No production source changed after this full regression. Named coverage data and full-regression.txt are retained under data/tmp; synthetic tiny-model unit fits are separate verification, not canonical-data candidates or unreported searches.

New meaningful tests cover exact bounded-matrix/coefficient equivalence, cross-year cache/label separation, fixed training cutoffs, no evaluation input access from fitting, exactly fifteen frozen refit tasks/55-call accounting, inherited iterations, native worker round-trips, full-year publication scope/feature/configuration binding, future-period rejection, typed nullable scoring rows, raw/clipped metrics, common support, historical reuse corruption rejection, cross-year statistical replay and complete A/B publication without any estimator fitting. Original leakage, DST, sparse-zone, temporal fold, selection and uncertainty tests remain intact.

Targeted fixture failures were corrected before relying on canonical results: a missing synthetic provenance dictionary and a newly used Path import. A new calendar diagnostic used a deprecated pandas dayofweek spelling; switched to the installed supported day_of_week API before canonical evaluation. No model/configuration or experimental fit was changed/repeated for these corrections. One insufficient-memory preflight allocated no training call; the owner freed RAM and limits stayed unchanged. The supervisor avoids unused heavy parent imports, while each worker performs full frozen verification before fitting.

## Resources, retention and remaining gates

Full-year refit maximum native peak RSS was3,920,965,632 bytes; fitting totals1673.2559449s and supervised per-fit wall1788.7913956s. Four CPU threads and sequential training held; no 8 GiB/60-minute limit was exceeded. Sampled/residual spill was zero, with sampling limitations. A/B evaluation supervised wall times were204.2205278/267.2893063s; their sampled peaks were1,671,319,552/2,215,923,712 bytes. DuckDB's4GB setting is not a process-wide cap. No unoptimized full-year memory benchmark was executed.

The [consolidated inventory](../plans/phase-04-storage-retention.md) records workspace 6,237,033,001 bytes, growth 1,698,618,291 since the Stage B checkpoint, new raw data190,739,682 and all retained Phase 04 derived publications2,213,037,258 bytes. The derived envelope stays below 5 GiB. Consolidated disposable proposals total260,979,377 logical bytes, including prior209,874,025 and30,144,639 plus new20,960,713. Exact paths, source evidence, regeneration and approval boundaries are recorded. No deletion/cleanup occurred; physical recovered space0. Inventory precedes report/Git growth and does not follow links/junctions.

TD-13/TD-15 new contracts are reused without changing legacy fingerprints/manifests or weakening digest checks. TD-14 remains deferred at SES alpha1. Current hosted Windows/Ubuntu execution and independent Phase 04 review remain unverified and separately authorized. No material defect or blocker invalidates this local completion. Any later material issue requiring model/configuration changes or another fit must be reported before exceeding the exhausted budget or treating 2026 as unexposed development evidence.

M04.9 is locally complete. M04.10 local requirements are complete; formal phase closure, independent review, hosted CI, owner acceptance and merge remain open. No push, merge, other-agent review, branch deletion, broad cleanup or Phase 05 work was performed. Stop for owner review.

Verification-record SHA-256: `71def504087461aaf456b6bf1c42c55837953158b16d24d82eaafb6640464e50`. Appended master-ledger SHA-256: `293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`. The original Stage B frozen snapshot remains `d77dfb2437e2d13d6de5c01019b4767536872002e1d6dcc4af7c85bdf16e96b8`.
