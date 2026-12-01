# FlowCast Phase 02 independent audit

**Recommendation: Request changes. Phase 02 remains open.** I reproduced two defects that can change which records contribute to a target, including one where every headline count still agrees. I also reproduced a verifier false pass after replacing every available R3 UTC target in a January copy with zero. The saved 2025 outputs passed the independent checks described below. Current Ubuntu acceptance remains outstanding.

I reviewed `development/phase-02` at `5010be2`, all eight implementation commits from `648de76` through `5010be2`, and the earlier architecture and zone-ingestion commits. I checked the implementation against `AGENTS.md`, the accepted ADRs, the specification, the execution plan, the development log, the technical debt register, and the verification report. The worktree remained clean. I did not rerun the full-year pipeline or change tracked files, raw data, or Git history.

## Findings, highest priority first

### 1. High · Confirmed · Blocks completion — Source columns can override eligibility and reconciliation decisions

The pipeline carries raw columns forward with `SELECT *`, then adds computed columns that can have the same names. DuckDB retains the raw name and renames the computed column. Later SQL reads the raw value. In a three-row Parquet fixture that passed preflight, a raw `r3_excluded` column moved the exclusion from the accepted pair’s negative row at 01:00 to an unmatched negative row at 02:00. Both runs reported three baseline pickups, two R3 pickups, one accepted pair, and one exclusion. The correct R3 hourly counts were `(1, 1)`. The shadowed counts were `(2, 0)`. A separate fixture showed that a raw `special_pickup=false` could admit zone 264 to aggregation and count it as evidence of coverage. The mapped grid then dropped the pickup while the pre-grid conservation check passed.

Project source fields explicitly at decision boundaries or reject reserved names case-insensitively during preflight. Validate conservation through the published local grid and test exact excluded row IDs and zone-hour counts. This is a demonstrated way to match EDA totals while publishing the wrong targets. [Preflight](../../src/flowcast/preprocessing/inputs.py#L87) · [Eligibility](../../src/flowcast/preprocessing/eligibility.py#L38) · [R3 exclusion](../../src/flowcast/preprocessing/reconciliation.py#L38) · [Aggregation checks](../../src/flowcast/preprocessing/aggregation.py#L19) · [Grid joins](../../src/flowcast/preprocessing/temporal.py#L35)

### 2. High · Confirmed · Blocks completion — R3 can accept an exact one-cent residual

ADR 005 requires the absolute residual of **each** financial field to be strictly below $0.01. With all other conditions satisfied, the actual R3 function accepted `extra = 10.01` and `-10.00` because the binary sum was `0.009999999999999787`. It rejected `1.01` and `-1.00`, whose binary sum was `0.010000000000000009`. Both decimal residuals are exactly one cent. The existing boundary test uses `$0.01 + $0.00`, which misses the cancellation error. An independent decimal comparison found no accepted-group differences in January or November. The effect on the other ten months remains unmeasured.

Define the supported monetary precision and conversion from stored floating values, then compare in decimal or fixed-point arithmetic that preserves supported subcent precision. Test cancellation immediately below, exactly at, and immediately above the threshold for each component. Keep the existing null and nonfinite checks for financial fields. [ADR 005](../decisions/005-transaction-reconciliation-strategy.md#L34) · [Financial comparison](../../src/flowcast/preprocessing/reconciliation.py#L12) · [Boundary tests](../../tests/preprocessing/test_reconciliation.py#L8)

### 3. High · Confirmed · Blocks completion — The verifier accepts materially corrupted UTC output

In an ignored temporary copy of the January run, I replaced every non-null R3 UTC count with zero, preserving keys, nulls, and flags. The UTC sum fell from **3,439,936 to zero**. The verifier still passed and reported 3,439,936 from the manifest. It checks the local sum, omits the UTC sum and stored grid hashes, and uses an inner join for policy comparisons. Different key sets can therefore evade that comparison. The same utility raises `FileNotFoundError` on a valid baseline-only run produced by the existing CLI test because it always opens both policies.

Verify the policies declared in the manifest, check hashes and complete key sets, compare UTC counts and masks with the corresponding local rows, and reconcile audit row identities with the source. Add the corrupted-UTC case as a regression. The original annual artifacts passed my separate UTC-to-local comparisons and all 48 grid hash checks. [Verifier](../../scripts/verify_preprocessing.py#L50) · [Stored hashes](../../src/flowcast/preprocessing/storage.py#L45) · [Baseline-only test](../../tests/preprocessing/test_pipeline.py#L93)

### 4. Medium · Acceptance gap · Blocks completion — Current Ubuntu execution is missing

The Phase 02 plan explicitly requires current Windows and Ubuntu results, including storage readback and publication failure behavior. The current Windows checks passed. `wsl.exe --list --quiet` reported that WSL is unavailable, so I could not execute the Ubuntu suite locally. The CI matrix includes both operating systems. Historical CI predates these eight commits. The staging approach handles ordinary failures, but the existing test injects a failure during export and does not exercise a competing destination or rename failure. On POSIX, the initial existence check and later rename also leave a race in which an empty directory created between them can be replaced.

Run the quality gate at the corrected revision in an authorized Ubuntu environment. Exercise publication failure on both platforms and enforce no-replace semantics if the destination must always have been absent at publication. No Ubuntu implementation failure was observed. [Storage acceptance](../plans/phase-02.md#L53) · [Final acceptance](../plans/phase-02.md#L65) · [CI matrix](../../.github/workflows/ci.yml#L14) · [Publication](../../src/flowcast/preprocessing/pipeline.py#L46) · [Rename](../../src/flowcast/preprocessing/pipeline.py#L166) · [Failure test](../../tests/preprocessing/test_pipeline.py#L63)

### 5. Medium · Confirmed · Blocks M02.3 as written — Preflight does not consistently enforce the selected stage or period contract

An eligibility-only Parquet containing pickup time and pickup ID fails because it lacks drop-off fields. Conversely, files with the required fields plus `start`, `file_row_number`, or a quoted column name passed preflight and then failed in DuckDB. A file named `yellow_tripdata_2025-13.parquet` also passed the candidate-name check during a January request. The CLI’s `--policy baseline` is documented as output selection, and it still requires the full R3 schema and runs R3. That behavior explains the current CLI but leaves the execution plan’s stage- and policy-specific validation criterion unmet.

Define stage schemas and supported extra columns explicitly, parse calendar-valid candidate periods, and report a deterministic disposition for malformed and out-of-scope candidates. Include period, path, and field in schema errors. Either support independent baseline preflight or have the owner record that baseline-only export intentionally requires a full R3 audit under the supported schema. The real 2025 reference and sampled geography passed the ID-set and eligibility checks. [Discovery and schema checks](../../src/flowcast/preprocessing/inputs.py#L58) · [Shared validator](../../src/flowcast/validation.py#L53) · [Pipeline preflight](../../src/flowcast/preprocessing/pipeline.py#L50) · [M02.3 contract](../plans/phase-02.md#L19) · [CLI documentation](../../README.md#L44)

### 6. Medium · Confirmed ordering issue and configuration risk · Does not independently block completion — UTC exports are ordered by local time through the fall transition

The November baseline UTC Parquet has **262 backward UTC steps** in physical row order. At the repeated hour it emits 05:00 and 06:00 UTC for zone 1, then returns to 05:00 UTC for zone 2. Both UTC keys and their unavailable masks are correct. A consumer that assumes file order is chronological can still compute incorrect time windows. Separately, the Python settings accept an arbitrary timezone even though the accepted source interpretation is `America/New_York`. The CLI uses the correct default.

Order the UTC export by UTC key and zone, and require consumers to sort explicitly for lag or rolling operations. Validate the source timezone against the accepted dataset contract. Keep `timestamp_local` for deriving calendar features. Independent calendar checks passed for the 2006 spring and fall transitions, 2024, 2025, and November 2028. [Export order](../../src/flowcast/preprocessing/storage.py#L24) · [Calendar](../../src/flowcast/preprocessing/temporal.py#L10) · [Timezone setting](../../src/flowcast/preprocessing/settings.py#L20) · [ADR 007](../decisions/007-temporal-representation-strategy.md#L26)

### 7. Low · Confirmed audit omission · Does not block completion — Quality flags omit useful drop-off and metadata distinctions

The quality audit does not identify special, unknown, or missing drop-off IDs. In January, **18,836** eligible pickups had a special drop-off. They were correctly retained, but the quality artifact does not expose that distinction. `missing_metadata` also skips `RatecodeID`, `store_and_fwd_flag`, drop-off time, and distance. In January the 539,885 eligible rows missing `RatecodeID` or `store_and_fwd_flag` were already flagged through other fields, so those omissions did not lower January’s overall flag count. A fixture with only one omitted field missing would expose the gap.

Document the exact fields and null semantics. Add explicit audit flags where required, keeping them independent of eligibility. Preserve the existing convention that duplicate counts cover all affected raw rows within a month and that negative fare is a broad signal separate from R3 decisions. [Quality definitions](../../src/flowcast/preprocessing/quality.py#L8) · [ADR 006](../decisions/006-geographical-validation-strategy.md#L45) · [M02.4 contract](../plans/phase-02.md#L27)

### 8. Low · Confirmed confounding · Does not block completion — The volume heuristic primarily flags overnight troughs

I recomputed the flags using all twelve saved coverage CSVs. All **536** flags were low-volume flags between 01:00 and 05:00. At 03:00, **197 of 365** hours were flagged, and flagged 03:00 volumes had a median of **96%** of their same-weekday, same-hour median. At 04:00 the corresponding figure was also **96%**. Across all flagged hours, **491 of 536** had at least half the median for their weekday and hour. This confirms strong time-of-week confounding. The comparison is retrospective and cannot establish completeness or diagnose individual incidents. The flags did not alter targets or masks.

Keep the flags diagnostic. If they are used for coverage investigation, compare against hour-of-week and vendor-specific expectations and seek independent evidence before changing any target. The technical debt register already recognizes the overnight confounding. [Heuristic](../../src/flowcast/preprocessing/pipeline.py#L132) · [ADR 010](../decisions/010-hourly-source-coverage-proxy.md#L9) · [TD-11](../technical-debt.md#L26)

### 9. Low · Confirmed documentation and provenance gaps · Does not block completion

The verification report correctly records **one** full-year execution at `9401ae5`. The specification’s phrase “full-year logical reproduction was checked against known invariants” conflates invariant verification with repeated execution. The manifest also lacks a code revision, hashes only grid files, and serializes the legacy `settings.reconciliation_policy` alongside the effective `output_policies`. An R3-only run can therefore carry both `settings.reconciliation_policy=baseline` and `output_policies=["r3"]`.

Describe the three evidence levels explicitly. Record the effective output policies, code revision, and audit hashes in future manifests. When comparing repeated runs, exclude volatile timing fields from logical equality. [Verification report](002-phase02-verification.md#L78) · [Specification](../preprocessing-specification.md#L155) · [Manifest](../../src/flowcast/preprocessing/pipeline.py#L57) · [Legacy setting](../../src/flowcast/preprocessing/settings.py#L20)

### 10. Low · Performance opportunity and future leakage risk · Does not block completion

The duplicate window runs once for quality totals and again for export. The pipeline also computes R3 for a baseline-only export. Audit files account for **64.8 MB of 72.9 MB** in the saved annual run. The run demonstrates feasibility at the reported settings. Peak process memory and spill usage remain unmeasured. Profile those costs before choosing whether to reuse or materialize intermediate results.

I found no preprocessing-based zone selection using evaluation-period activity. Future leakage is possible if consumers use same-hour coverage or full-month volume diagnostics as predictors, use retrospective R3 data before it would have been available, or select zones from full-year activity. Keep these fields as label and audit metadata unless prediction-time availability is established. Determine zone eligibility and fit any diagnostic thresholds from the training window. [Quality query](../../src/flowcast/preprocessing/quality.py#L24) · [Pipeline export and reconciliation](../../src/flowcast/preprocessing/pipeline.py#L79) · [Resource evidence](002-phase02-verification.md#L78) · [Training-period rule](../decisions/008-zone-hour-aggregation-strategy.md#L28)

## Independent verification

| Check | Result |
|---|---|
| Windows quality gate | `pytest --cov --cov-report=term-missing` passed **106 tests in 7.01 seconds** with **96.56%** combined statement and branch coverage. Ruff lint, Ruff formatting, and `git diff --check` passed. |
| Record-level comparison | January and November had **zero differences** in excluded source row IDs and reason tuples, positive baseline zone-hour keys and counts, and accepted R3 group identities under the independent decimal comparison. |
| Saved 2025 artifacts | Raw and reference digests matched the manifest. All **48** grid hashes matched. Independent comparisons across saved partitions found zero UTC-to-local count, timezone, or mask mismatches and zero baseline-to-R3 mask mismatches. Available UTC sums were **48,607,682 baseline** and **47,924,211 R3**, with **526** ambiguous UTC targets unavailable under both policies. |
| Reproducibility | Synthetic Parquet tables matched logically on repeated runs. I independently confirmed byte equality for all **nine** January grid and audit files between the smoke and annual runs. The full-year pipeline ran once at `9401ae5`. This audit verified its saved artifacts. |
| Ubuntu | Current execution is outstanding. |

## Milestone acceptance

| Milestone | Assessment |
|---|---|
| M02.1–M02.2 | Existing architecture, resource management, and zone ingestion passed the Windows regression suite. |
| M02.3–M02.5 | **Reopen M02.3 and M02.5.** Source-column shadowing, preflight gaps, and the exact R3 boundary fail acceptance. M02.4’s tested flags preserve baseline eligibility, with the audit omissions above. |
| M02.6–M02.7 | Saved 2025 grids and the sampled calendars passed. Final aggregation acceptance depends on preventing upstream flag shadowing and checking conservation through publication. |
| M02.8–M02.9 | Default Windows publication and CLI paths passed synthetic checks. Single-policy verification and cross-platform publication acceptance remain open. |
| M02.10 | **Open.** Close the correctness and verification findings and capture current Ubuntu results. The historical annual run and the independent artifact checks establish substantial 2025 evidence, with repeatability demonstrated on synthetic inputs and January. |
