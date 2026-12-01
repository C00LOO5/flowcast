# FlowCast Phase 02 independent re-audit

**Recommendation: Request changes. Phase 02 remains open.** The remediation fixes the original row-shadowing defect, the exact one-cent failures at ordinary monetary magnitudes, and the verifier’s acceptance of zeroed UTC targets. The final verifier reconstructed all twelve corrected months successfully. Independent checks confirmed the saved results and byte equality of all 108 data and audit files in the two corrected runs.

Ubuntu is **not** the only remaining acceptance requirement. I reproduced an R3 failure on values within ADR 012’s stated precision range, a CLI failure when launched outside a Git working tree, and false passes for several forms of artifact or manifest corruption. None of these experiments demonstrated a wrong target in the saved 2025 publications.

## Scope

Reviewed `development/phase-02` at `46803e7`, including the diffs of `b6cd977` and `46803e7` against the original audit revision `5010be2`. Read the project instructions, accepted ADRs including ADRs 005–012, the preprocessing specification, Phase 02 plan, technical debt register, and all three previous verification and audit reports. The earlier untracked audit still had SHA-256 `9f900b112dba11e5caf2ff4aa00c9b8eabe2d6671d6d746381ffa6621d6e3cca`.

The re-audit used the existing Windows environment, local read-only queries, and isolated fixtures and corruption copies under ignored `data/tmp/`. The annual **verifier** ran once against the first corrected publication at the final checkout. The annual **publisher** was never rerun during this re-audit. The saved raw files and publications were preserved.

## Original findings

| Original finding | Severity | Current status | Independent evidence and disposition |
|---|---|---|---|
| 1. Source columns override internal decisions | High | **Resolved** | The original `r3_excluded` and `special_pickup` examples now fail preflight. Nine reserved, duplicate, case-variant, or unsupported names were rejected, including `R3_Excluded`, `SPECIAL_PICKUP`, an additional `PULocationID`, lowercase `pulocationid`, `start`, `file_row_number`, and a name containing a quote. A clean fixture produced the expected excluded row identity, hour counts, and availability. Production projects the allowable source fields and checks local-grid conservation. [Preflight](../../src/flowcast/preprocessing/inputs.py#L105) · [Projection](../../src/flowcast/preprocessing/eligibility.py#L23) · [Conservation](../../src/flowcast/preprocessing/temporal.py#L56) |
| 2. R3 accepts an exact one-cent residual | High | **Partially resolved** | All ten fields passed below-, at-, and above-cent trials for ordinary values using float32, float64, and fixed decimal. The original `10.01 + (-10.00)` now rejects. Supported-range overflow remains in the same decision path. See N1. [Residual implementation](../../src/flowcast/preprocessing/reconciliation.py#L14) · [ADR 012](../decisions/012-exact-financial-residuals.md#L9) |
| 3. Verifier accepts corrupted UTC output | High | **Partially resolved** | The final verifier rejects the original zeroed UTC slice with both hashes updated. It rejects a source-inconsistent count with changed hashes and manifest totals, a count-preserving swap, and a missing key. Baseline-only verification succeeds. Physical order, some schema and inventory details, and manifest semantics remain unchecked. See N3. [Multiset comparison](../../scripts/verify_preprocessing.py#L18) · [Reconstruction](../../scripts/verify_preprocessing.py#L83) |
| 4. Ubuntu and publication acceptance | Medium | **Partially resolved** | On Windows, two concurrent writers reached exclusive reservation together. One published and verified, while the other received `FileExistsError`. A failure on the final manifest move left an incomplete folder, and verification and same-path retry both rejected it. Current Ubuntu remains outstanding. [Publication](../../src/flowcast/preprocessing/pipeline.py#L198) · [Acceptance plan](../plans/phase-02.md#L57) |
| 5. Stage and period preflight | Medium | **Partially resolved** | Pickup-only discovery succeeds. A baseline fixture missing eight R3-only financial fields ran successfully with both pipeline and verifier R3 calls patched to fail if invoked. It reported three eligible pickups and `executed: false`. Non-calendar candidates fail and valid out-of-scope months are excluded from the selected inputs. Known optional columns still lack type validation. See N5. [Discovery](../../src/flowcast/preprocessing/inputs.py#L79) · [Policy dispatch](../../src/flowcast/preprocessing/pipeline.py#L102) · [Stage tests](../../tests/preprocessing/test_remediation.py#L130) |
| 6. UTC ordering and source timezone | Medium | **Resolved** | All 24 corrected UTC files physically sort by UTC timestamp and zone. The New York setting is enforced. Independent checks found no annual UTC-to-local value, mapping, or mask mismatches. The verifier’s ability to detect a newly reordered file is a separate gap in N3. [UTC export](../../src/flowcast/preprocessing/storage.py#L24) · [Timezone constraint](../../src/flowcast/preprocessing/settings.py#L20) |
| 7. Missing metadata and drop-off audit flags | Low | **Resolved** | For the supported TLC snapshot, the new missing, special, and unknown drop-off flags match January raw row identities with zero discrepancies. The raw January denominator contains 24,062 special drop-offs, zero missing, and zero unknown. The existing isolation tests check the newly included missing fields while retaining both baseline rows. [Flags](../../src/flowcast/preprocessing/quality.py#L8) · [Isolation tests](../../tests/preprocessing/test_remediation.py#L112) |
| 8. Overnight volume confounding | Low | **Accepted technical debt** | Findings and owner-approved coverage semantics remain documented. The heuristic emits diagnostics and does not change coverage or pickup targets. The earlier observation that 491 of 536 flags were at least half the weekday/hour median remains historical audit evidence. [TD-11](../technical-debt.md#L26) · [Diagnostics](../../src/flowcast/preprocessing/pipeline.py#L156) |
| 9. Provenance and reproducibility wording | Low | **Partially resolved** | The specification now distinguishes historical invariant checks from repeat execution. Both corrected manifests record effective policies, version and dirty state, and hashes covering every grid and audit file. I verified the file bytes. Code identity still comes from the invoking directory and manifest validation leaves gaps. See N2 and N3. [Specification](../preprocessing-specification.md#L155) · [Git provenance](../../src/flowcast/preprocessing/pipeline.py#L57) · [Artifact hashes](../../src/flowcast/preprocessing/pipeline.py#L192) |
| 10. Performance and potential future leakage | Low | **Accepted technical debt** | Peak memory and spill high-water remain unmeasured. Repeated quality scans remain. Baseline-only avoids reconciliation but still builds internal placeholder counts. The specification documents training-only fitting and prediction-time availability. I found no full-period zone selection in the preprocessing path. [Quality queries](../../src/flowcast/preprocessing/pipeline.py#L87) · [Baseline dispatch](../../src/flowcast/preprocessing/pipeline.py#L102) · [Research limitations](../preprocessing-specification.md#L175) |

## Newly identified findings

### N1. Medium · Confirmed · Blocks M02.5 — Supported monetary values can abort R3

Two eligible rows shared the complete identity, opposite fares, matching passenger and payment values, and cancelling amounts in all components except `extra`. Both extras were `9999999999999999999999999999999999999` stored as `DECIMAL(37,0)`. The field passes the precision prepass at 37 integer digits and scale 0. Production raises a DuckDB `ConversionException` when comparing the residual `19999999999999999999999999999999999998` with `0.01::DECIMAL(38,2)`. The comparison coerces the residual to a scale that cannot hold it. Controls with equal and opposite extras accepted, and a one-dollar residual rejected normally.

In a second trial I copied the positive row 30 times, with the original negative extra having the opposite value. The 32-row identity group raised an `OutOfRangeException` during sum. The precision reserve is designed for two terms, but the query sums every repeated group before it checks whether there are exactly two rows. Under ADR 005, both fixtures should complete with the invalid pair or group rejected and the otherwise eligible rows retained. The observed 2025 monetary scale and range did not encounter this case.

Separate pair eligibility from financial arithmetic. Compare residuals without widening them into an overflowing scale and guard conversion failures explicitly. Use bounded arithmetic for larger groups if their component diagnostics are retained. Add both reproductions and a supported-range control to the regression suite. [Precision prepass and sums](../../src/flowcast/preprocessing/reconciliation.py#L14) · [Group acceptance](../../src/flowcast/preprocessing/reconciliation.py#L35) · [ADR 012 range](../decisions/012-exact-financial-residuals.md#L9) · [ADR 005 retention rule](../decisions/005-transaction-reconciliation-strategy.md#L34)

### N2. Medium · Confirmed · Blocks M02.9 as written — Provenance depends on the invoking Git directory

I ran the real CLI with explicit absolute raw and destination paths on a valid baseline fixture. The process ran from an ignored scratch directory with Git discovery bounded using `GIT_CEILING_DIRECTORIES`. Zone preflight succeeded, then `git rev-parse HEAD` returned 128 and `CalledProcessError` escaped the CLI as a traceback. No destination was published. The commands have no explicit repository root, so running in another Git repository can also attach that repository’s revision to FlowCast outputs. The latter follows from code inspection and was not separately executed.

Resolve provenance from the code checkout or package build metadata. Define the supported behavior for an installed package or unavailable Git metadata and surface intentional failures through the normal CLI error path. Exercise an invocation outside the checkout with absolute paths. [Manifest Git commands](../../src/flowcast/preprocessing/pipeline.py#L58) · [CLI error handling](../../src/flowcast/cli.py#L241) · [M02.9 acceptance](../plans/phase-02.md#L63)

### N3. Medium · Confirmed · Blocks verification sign-off — The verifier can accept an invalid publication contract

In separate January copies the final verifier accepted a fully reversed UTC partition with refreshed artifact and monthly grid hashes, a coverage CSV whose header was changed to `wrong_hour,wrong_volume` with its hash refreshed, an unlisted nested `r3/manifest.json`, and a manifest changed to schema version `999`, coverage policy `wrong`, timezone `UTC`, and citywide summary `[-10,-9,-8]`. In each case the verifier still returned success. The verifier checks Parquet column names and DuckDB logical types and compares unordered multisets. It compares coverage CSV values by column position, ignores all files named `manifest.json` in the inventory, and reconstructs with a fixed timezone without validating the declared semantics. Code inspection also found that baseline-only reconciliation checks an empty row count without checking that artifact’s schema.

Validate the versioned manifest and supported timezone and policy identifiers, check the exact coverage CSV schema and publication inventory, and verify physical ordering where the publication promises it. Give acceptance checks an independently supplied scope or reference when claiming a specific complete run. The verifier validates the period set, policies, and reference supplied by the manifest. A valid January subset can pass because the command does not encode the caller’s expectation of twelve months. That behavior supports intentional subsets but cannot attest expected scope on its own. [Schema and multiset checks](../../scripts/verify_preprocessing.py#L18) · [Inventory and reference](../../scripts/verify_preprocessing.py#L37) · [Reconstructed summaries and CSV](../../scripts/verify_preprocessing.py#L104) · [Baseline-only audit check](../../scripts/verify_preprocessing.py#L154)

The verifier also shares production classification, quality, R3, aggregation, and calendar routines. Agreement proves that the artifacts match current computation. A defect common to both paths, such as the monetary overflow or invalid candidate keys in N4, remains outside that guarantee. Retain the verifier as a publication check and use separately implemented oracles and fixed expected row identities to establish semantic correctness. The remediation report already discloses this dependency. [Verifier imports](../../scripts/verify_preprocessing.py#L7) · [Remediation report](004-phase02-remediation-verification.md#L38)

### N4. Medium · Confirmed on admitted numeric inputs · R3 accepts nonfinite nonmonetary identity and match fields

With opposite fares and all monetary components balanced, production accepted a pair with `NaN` vendor ID, passenger count, and payment type on both rows and infinite recorded distance. Preflight permits floating types for these fields. DuckDB groups matching NaN keys and counts NaN as a distinct non-null value, so the existing R3 expressions treat unusable codes as matching. Monetary NaN and infinities were correctly rejected in separate tests. I did not establish prevalence of nonfinite nonmonetary values across 2025.

Define valid identity and match values explicitly. Reject nonfinite or invalid identifiers from R3 matches while retaining otherwise eligible baseline pickups, consistent with the objective-aware cleaning rule. Add a test with these values in an otherwise valid pair. Treat this as part of M02.5 closure for the admitted numeric schema. [Numeric preflight](../../src/flowcast/preprocessing/inputs.py#L131) · [R3 matching](../../src/flowcast/preprocessing/reconciliation.py#L10) · [ADR 005 conditions](../decisions/005-transaction-reconciliation-strategy.md#L34)

### N5. Low · Confirmed · Does not independently block completion — Optional metadata types bypass preflight

Baseline quality preflight accepted a struct-valued `RatecodeID` and an integer-valued `store_and_fwd_flag`. The two fields are allowed by name and participate in duplicate and missingness diagnostics, but neither has a present-column type check. An eligibility-only stage correctly requires only the pickup fields. Once a field is consumed by quality, wrong types can change audit semantics or trigger engine-specific failures outside preflight. The studied source uses integer rate codes and a string flag.

Declare present-column types for the optional quality fields and test both absent and malformed values. Improve the exact-duplicate column error, which currently reports an empty list of unsupported fields when the duplicate uses a supported spelling. [Allowed fields](../../src/flowcast/preprocessing/inputs.py#L56) · [Type checks](../../src/flowcast/preprocessing/inputs.py#L105) · [Quality usage](../../src/flowcast/preprocessing/quality.py#L10)

## Independently executed verification

From the repository root in PowerShell, I executed the following commands. Inline Python probes were passed through standard input to `.venv/Scripts/python.exe -B -`. All writable probe inputs were synthetic or copies under ignored `data/tmp/`.

```powershell
git status --short --branch
git diff --check 5010be2..HEAD
$env:COVERAGE_FILE = 'data/tmp/.coverage-phase02-reaudit-20261201'
.venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/phase02-reaudit-pytest-20261201 -o cache_dir=data/tmp/phase02-reaudit-pytest-cache --cov --cov-report=term-missing
.venv/Scripts/ruff.exe check --no-cache .
.venv/Scripts/ruff.exe format --check --no-cache .
.venv/Scripts/python.exe -B scripts/verify_preprocessing.py data/processed/phase02-remediation-2025-v1
wsl.exe --list --quiet
```

| Check | Actual result |
|---|---|
| Windows quality gate | Python 3.12.10, **189 tests passed in 26.21 seconds**, **95.23%** combined statement and branch coverage against the 90% floor. Ruff lint passed and 62 files were already formatted. The audited Git diff passed its whitespace check. |
| Final annual verifier | Exit 0 at `46803e7` after source reconstruction across all twelve months. Output was `{"baseline": 48619345, "r3": 47935766, "input": 48722602, "excluded": 103257}`. Baseline minus R3 is **683,579**. The verifier run was not separately timed. |
| Independent January and November oracle | For each month, compared source file row numbers and all five exclusion flags with a two-direction multiset difference. Constructed accepted R3 identities independently with grouped sign, metadata and fixed-decimal tests. Found **zero differences** in exclusion tuples, accepted identities, and positive local zone-hour counts for either policy. Accepted R3 groups were **25,747** in January and **43,000** in November. The oracle used fixed scale based on the separately measured snapshot precision. It did not import the production transformations. |
| Independent annual UTC readback | Each policy had **2,303,617 local rows** and **2,303,880 UTC rows**. UTC sums were **48,607,682 baseline** and **47,924,211 R3**. Each policy had **526** ambiguous UTC targets and **zero** UTC targets with the citywide source-coverage flag false. Full local/UTC joins found zero conversion, mask, or count differences. Policy-to-policy mask differences were zero in both representations. All 24 UTC partitions passed physical sort checks. |
| Ubuntu | `wsl.exe --list --quiet` returned that WSL is not installed. No current Ubuntu run was available. |

### Original failure replays and financial investigation

- The clean pickup fixture contained a matched pair at 01:00, an unmatched negative at 02:00, and a special-zone pickup at 03:00. The exact negative source row excluded by R3 was zero-based row **1** in the paired fixture. The special-zone exclusion was zero-based row **3** with only `special_pickup=true`. For zone 1, baseline was `[2, 1, null]` and R3 was `[1, 1, null]` at 01:00–03:00. Both masks were `[true, true, false]`. A pickup only in zone 264 did not create coverage. Injected shadow columns were rejected.
- For each of the ten components, I changed only that component in an otherwise valid pair. Residual magnitudes `0.009`, `0.010`, and `0.011` from cancellation around ten dollars yielded accept, reject, reject, respectively, for both signs in float32, float64, and decimal inputs. Null rejected in all three types. NaN and both infinity signs rejected in the floating types. In a separate double trial, `0.01 - 1e-20` accepted and `0.01 + 1e-20` rejected. These results concern the supported test values. The large-value failures are recorded in N1.
- I independently scanned finite distinct monetary values using a projected DuckDB scan of the twelve raw partitions, then computed normalized decimal scale from the returned values using Python `Decimal`. The scan and calculation took **4.22 seconds** in this run. All ten fields had maximum scale two, no distinct subcent values, and at most six integer digits. Distinct counts in ADR order were **21,921, 165, 79, 8,178, 4,434, 6, 45,344, 6, 8, and 7**. The exact tolerance interpretation is an explicit representation rule. The original textual monetary amounts are unavailable.
- I independently joined historical and corrected R3 audits on the six identity fields across all twelve months. There were **20** changed `total_amount_balanced` flags, with monthly counts **2, 3, 3, 6, 4, 2** for January through June and zero thereafter. None belonged to an accepted group. There were zero changed acceptance decisions. The precision scan, two-month oracle, and annual group comparison together took **11.10 seconds** in the probe.

### Corruption and publication probes

Each corruption probe used a fresh temporary copy of January’s nine artifact files and January manifest metadata. The unchanged subset verified successfully. Where indicated, I refreshed both the run-level artifact hash and the per-month grid hash. I did not change a published artifact.

| Mutation | Final verifier result |
|---|---|
| Zero every available R3 UTC target, preserving keys and flags, with both hashes refreshed | **Rejected**, source-derived data mismatch. This replays the original false pass. |
| Increase an R3 UTC cell by one, update the declared R3 total by one, and refresh both hashes | **Rejected**, inconsistent manifest counts. |
| Swap two positive R3 UTC cells holding 28 and 12, preserving the total and refreshing both hashes | **Rejected**, source-derived data mismatch. |
| Remove one R3 UTC key and refresh both hashes | **Rejected**, source-derived data mismatch. |
| Reverse the entire R3 UTC partition and refresh both hashes | **Accepted**. |
| Replace the coverage CSV header, preserving rows, and refresh its hash | **Accepted**. |
| Change version, policy, timezone, and volume summary in the manifest | **Accepted**. |
| Add an unlisted nested manifest file | **Accepted**. |
| Omit the completion manifest | **Rejected**, missing manifest. |

The two-writer experiment used a barrier at reservation so both completed staging before trying to create the same destination. The winner produced a valid baseline-only run with two pickups. The losing writer did not replace it. A separate injected failure on the final manifest rename produced an incomplete directory with `audit/` and `baseline/` but no completion marker. Verification rejected it, and an attempt to reuse the directory failed as already existing. The publication protocol is sound for the observed Windows scenarios and cooperating writers. The documented protocol requires a new destination after interruption and still needs Ubuntu execution. [Implementation](../../src/flowcast/preprocessing/pipeline.py#L198) · [Publication contract](../preprocessing-specification.md#L173)

### Actual annual reproducibility evidence

I enumerated both directories, compared **108 file pairs directly byte for byte**, and independently recomputed every SHA-256 against both manifests. The matches cover **48 target Parquet files** and **60 audit files**, totaling **73,608,501 artifact bytes** per run. All twelve monthly dictionaries also matched after removing `seconds`. The direct-byte and calendar/readback probe took **2.01 seconds**. The separate hash and metadata probe took **0.25 seconds**.

The two completion manifests are distinct. The first records `5010be2` and dirty state `true`, and the second records `b6cd977` and dirty state `true`. They report **179.164** and **179.924 seconds** of publishing time, respectively. Those are historical manifest measurements, not timings from this re-audit. The bytes independently support repeatability for these two saved Windows publications. They do not prove identical checkout state, clean `46803e7` publisher execution, or cross-platform byte reproducibility. The final `46803e7` verifier did reconstruct the first corrected publication from raw inputs. Historical evidence in report 002 remains one annual publication plus repeated synthetic execution and a byte-equal January. [Historical report](002-phase02-verification.md#L78) · [Corrected reproducibility report](004-phase02-remediation-verification.md#L68)

## Test quality and remaining limitations

The new tests meaningfully check the negative row identity and hourly values, reject original shadow columns before publication, isolate missing metadata from pickup eligibility, and cover all ten ordinary cent-boundary and missing/nonfinite financial cases. The corruption tests generally require any `ValueError`. They could pass on an unrelated failure. Use a valid control and assert the rejection reason for each mutation. Extend the tests with valid large inputs and larger rejected groups, nonfinite R3 metadata, preserved-count swaps, true UTC ordering, typed CSV and manifest semantics, and invoking the CLI from outside the checkout. The independent probes above exercised these gaps without changing the suite. [Remediation tests](../../tests/preprocessing/test_remediation.py#L24) · [Corruption tests](../../tests/preprocessing/test_remediation.py#L164)

- The target remains recorded Yellow Taxi pickups. The shared citywide-positive proxy cannot prove zone or vendor completeness. Overnight diagnostics remain confounded, and a partial reporting gap can still look like low activity.
- R3 remains a retrospective sensitivity variant. Financial cancellation does not establish whether a physical trip occurred. Timezone-naive fall observations cannot be separated into their two actual UTC hours, and spring-gap records still require an owner decision if encountered.
- Peak process memory and spill remain unmeasured. A configured DuckDB memory limit is not a process cap. Byte repeatability applies to the saved settings and Windows environment.
- Same-hour coverage and retrospective R3 information should remain label or audit metadata unless available at prediction time. Any fitted diagnostic thresholds and zone eligibility must be based on training-period information. [ADR 005 limitations](../decisions/005-transaction-reconciliation-strategy.md#L64) · [ADR 010 limitations](../decisions/010-hourly-source-coverage-proxy.md#L25) · [Specification](../preprocessing-specification.md#L155)

## Milestone acceptance

| Milestone | Assessment |
|---|---|
| M02.1–M02.2 | Existing architecture and zone-ingestion regression checks passed on Windows. The 2025 reference hashes and source ID universe passed annual reconstruction. |
| M02.3–M02.4 | Original record-shadowing defects are closed. Stage separation, baseline-only behavior, and sampled record classifications passed. Optional schema typing remains a minor correction for the documented source contract. |
| M02.5 | **Open.** The original exact-cent error is fixed at tested magnitudes. Close the supported-range arithmetic failures and invalid nonmonetary matching cases. |
| M02.6–M02.7 | Corrected 2025 saved counts, shared masks, coverage behavior, UTC order, and DST readback passed. No discrepancy was observed in the sampled source-to-grid comparisons. |
| M02.8–M02.9 | Windows reservation and incomplete-publication behavior passed. Verifier contract gaps, CLI provenance, and Ubuntu publication verification remain open. |
| M02.10 | **Open.** Final annual reconstruction and repeat-artifact equivalence are independently verified. Resolve the mandatory correctness and verification findings and obtain current Ubuntu regression results before sign-off. |
