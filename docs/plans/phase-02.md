# Phase 02 — Data engineering and reproducible preprocessing

Final scope is limited to re-audit findings N1–N5 and agreed acceptance gates. No further unrestricted audit is initiated. Run targeted failure/control tests, the complete Windows suite and Ruff, then verify the existing corrected annual publication with independently specified year and policies. Publish annual targets again only if the corrections change them. Current Windows and Ubuntu CI remain mandatory acceptance evidence, with remote publication requiring owner authorization.

Final local verification passed 213 tests with 95.36% coverage, Ruff lint/formatting and source reconstruction of the existing annual publication with independently expected year 2025 and both policies. N1–N5 are implemented, including N5's small schema corrections. Annual targets are unchanged. Remaining acceptance work is targeted independent verification and current Windows/Ubuntu CI.

Produce auditable local analytical and regular UTC modelling datasets for recorded Yellow Taxi pickups. The unreconciled baseline is primary. R3 is an experimental variant. The [accepted ADRs](../decisions/) and [preprocessing specification](../preprocessing-specification.md) govern this plan. Acceptance criteria below are proposed for upcoming work.

Work on `development/phase-02`. M02.1 through M02.9 are implemented and locally verified. M02.10 full-year verification is current. Ubuntu verification remains outstanding. Each subsequent milestone depends on the named inputs and may start once those contracts are stable.

The independent audit reopens M02.3, M02.5 and final publication acceptance. Remediation is current. Close findings only after new synthetic and real-data verification. Baseline preflight uses the quality schema and skips R3 computation. Full-year corrected outputs must use a new versioned destination. Publication now uses an exclusive destination reservation and completion-manifest protocol as detailed in the specification. Ubuntu remains a separate acceptance requirement.

Audit remediation is implemented and verified on Windows with 189 passing tests, corrected source reconstruction, two annual corrected publications and equality of all 108 artifacts. See research/004-phase02-remediation-verification.md. Independent re-audit and current Ubuntu results remain required before Phase 02 completion.

## M02.1 — Preprocessing architecture and configuration

- **Dependencies and deliverables.** Build on Phase 01 and ADR 009. Provide immutable runtime settings and a managed DuckDB connection with configurable threads and memory and isolated spill directories.
- **Acceptance and verification.** Settings accept supported overrides and reject invalid values. DuckDB executes queries and applies resource settings. Connection and per-run spill directory are cleaned up on normal exit and ordinary exceptions. Existing settings and database tests cover these behaviors. Implementation is recorded at `f97efe3`.
- **Risk.** DuckDB's memory setting is not a process-wide cap. Forced termination can leave spill directories.

## M02.2 — Automated taxi zone lookup ingestion

- **Dependencies and deliverables.** Reuse the trip download machinery. Provide `download-zones` and `validate-zones` for the official CSV.
- **Acceptance and verification.** Validate required columns, CSV structure, nonempty metadata, and unique positive IDs. Keep special IDs in raw storage. Reuse valid input and validate replacements before publication. Existing fixture-based ingestion, validation, and CLI tests verify the interface. Implementation is recorded at `29e2273`.
- **Risk.** Structural validation alone permits incomplete references. Same-destination concurrent writes share a temporary path.

## M02.3 — Input discovery, temporal validation, and geographical validation

- **Dependencies.** M02.1, M02.2, ADRs 003, 006, and 007, and the specification's input and eligibility rules.
- **Deliverables.** Discover an explicit set of requested periods from configured local paths. Build a deterministic manifest in chronological order with resolved input paths and source periods parsed from canonical filenames. Report missing, duplicate, malformed candidate, and out-of-scope periods according to the discovery contract. Keep unrelated files out of the selected manifest. Validate readable, nonempty Parquet inputs and the columns, types, and timestamp semantics required by the selected processing stage and policy before trip classification. Attribute failures to the input, period, and field. Validate reference structure, uniqueness, and completeness against a documented, source-appropriate identifier contract before any geographical join. The observed 2025 lookup contains IDs 1–265 and is a reference for that scope.
- **Acceptance criteria.** The same inputs and settings yield the same manifest. A missing or ambiguous requested period, invalid schema, or incomplete reference fails before classification. Classify each row using original local pickup timestamps and half-open source-month bounds `[start, next_month_start)`. Identify null timestamps, out-of-month timestamps, missing IDs, unknown IDs, and special pickup IDs 264 and 265. Retain Newark Airport and mapped pickups with special drop-offs. Preserve source period and reason flags for audit. Eligible plus uniquely excluded equals input, even when a row has multiple reasons. Raw paths and contents are preserved.
- **Verification.** Use synthetic Parquet and CSV fixtures with real DuckDB queries. Cover manifest ordering, missing or duplicate periods, invalid filenames, empty inputs, stage-specific schema errors, missing reference entries, December rollover, exact endpoints, null timestamps, unknown and special IDs, mapped pickups with special drop-offs, and overlapping exclusions. Run metadata preflight for all 2025 inputs and a bounded real-data classification check. Record counts, commands, limitations, and elapsed time.
- **Risks.** File presence and footer validity do not establish completeness. Partial reference data can silently redefine eligibility. A timezone-naive field cannot distinguish the two fall hours. DST-specific modelling behavior belongs to M02.7.

## M02.4 — Record-level quality indicators

- **Dependencies and deliverables.** Build on M02.3 provenance, schema validation, and classifications. Define and emit auditable indicators for missing nonessential metadata, negative and zero duration or distance, negative financial amounts, exact duplicates, and candidate reversal signals. Document checked fields, null semantics, and duplicate identity. M02.5 owns final R3 outcomes.
- **Acceptance and verification.** Indicators can overlap and leave baseline eligibility unchanged. Test null, zero, negative, duplicated, and overlapping conditions with synthetic DuckDB fixtures and compare report totals with known inputs. Profile a bounded real slice where useful.
- **Risk.** Exploratory anomaly labels and duplicate counts may use different denominators. Make scope and denominator explicit.

## M02.5 — Transaction reconciliation engine

- **Dependencies and deliverables.** Use M02.3 eligibility, M02.4 indicators, and ADR 005. Provide the primary unreconciled baseline and configurable R3 with candidate, accepted, rejected, and excluded counts and traceable outcomes.
- **Acceptance criteria.** Match within the source period on vendor, pickup and drop-off timestamps, pickup and drop-off IDs, and recorded distance. Require exactly two rows with opposite fare signs, ten non-null financial fields each cancelling by strictly less than $0.01, and equal non-null passenger counts and payment types. Count only the positive-fare record of an accepted pair in R3. Keep unmatched and rejected otherwise eligible rows and leave the baseline intact. Recompute candidates after eligibility.
- **Verification.** Exercise valid pairs, larger groups, nulls, mismatched metadata, cross-period lookalikes, ineligible rows, non-cancelling components, and values on both sides of and exactly at the tolerance. Verify conservation for both variants. Compare real candidate counts on the same eligibility scope and explain differences from exploratory counts.
- **Risks.** Floating-point arithmetic can affect strict cent boundaries. Financial matching is evidence of cancellation, with physical trip occurrence unverified.

## M02.6 — Zone-hour aggregation

- **Dependencies and deliverables.** Use M02.3–M02.5 for the policy-specific eligible population. Aggregate observed pickups by mapped zone and local hour. Carry policy and audit totals forward. Define the evidence and granularity for the source-coverage contract together with M02.7.
- **Acceptance and verification.** Results have unique keys and nonnegative integer observed counts. Counts sum to the applicable eligible population before UTC ambiguity handling. Test duplicate input timestamps, multiple zones, policy differences, and excluded rows with real DuckDB transformations. Validate against a known real slice. Carry unobserved values as missing until adequate coverage is established.
- **Risk.** Exploratory aggregates include a different geographical population. File presence cannot justify converting absent counts to zeros.

## M02.7 — UTC calendar and daylight saving time

- **Dependencies and deliverables.** Use M02.6 counts, mapped zones, the coverage decision, and ADRs 007–008. Generate the local analytical grid and regular UTC modelling grid for configured reporting periods using America/New_York calendar rules. Expose target availability, source coverage, and DST ambiguity.
- **Acceptance criteria.** Keep all mapped zones, including inactive zones, and unique keys for each grid. Skip the nonexistent spring local hour. Preserve the combined fall hour locally and mark both UTC targets unavailable. Derive calendar features from local time. Where coverage is adequate, absent eligible pickups become zero; where coverage is unknown or unavailable, absent targets remain null. Track counts removed from modelling by ambiguity separately from row exclusions.
- **Verification.** Test both DST transitions, a second year, partial periods, inactive zones, and sufficient and insufficient coverage. Compare the 2025 grid sizes with 2,303,617 local rows, 2,303,880 UTC rows, and 526 ambiguous UTC targets. Investigate discrepancies without forcing the reference totals.
- **Risk.** Timezone-naive fall observations cannot be assigned reliably to either physical hour. Document coverage uncertainty if the available evidence cannot establish adequacy.

## M02.8 — Dataset storage and partitioning

- **Dependencies and deliverables.** Use M02.6–M02.7 output contracts. Specify the physical Parquet schema, partition layout, publication behavior, and manifest and audit representation. Record input identity, periods, settings and policy, output schema, counts, and run metadata.
- **Acceptance and verification.** Outputs live outside raw storage and distinguish policies, missing targets, and zeros after round-trip. Interrupted runs do not expose incomplete outputs as completed datasets. Equivalent inputs and settings yield equivalent logical outputs. Test schema and null preservation, partition readback, repeat execution, and publication failure behavior on Windows and Ubuntu.
- **Risk.** Partition choices can generate excessive small files. Publication and temporary-file handling must account for platform differences.

## M02.9 — Preprocessing CLI integration

- **Dependencies and deliverables.** Use M02.3–M02.8 stage contracts. Add an orchestration command with configurable periods, input and output locations, reconciliation policy, and resource settings. Document invocation and errors.
- **Acceptance and verification.** Existing commands retain their behavior. The new command provides useful validation errors and nonzero failure status. It uses managed resources, reports completed outputs, and works from explicit local inputs without downloading missing source files. Exercise successful and failing CLI paths with synthetic fixtures, including invalid periods and cleanup.
- **Risk.** CLI orchestration must preserve the read-only raw-data contract and clearly distinguish partial failures from completed runs.

## M02.10 — Integration tests and full-year execution

- **Dependencies and deliverables.** Use M02.9 and accepted coverage and storage contracts. Run a synthetic end-to-end regression and execute both policies against the twelve local 2025 inputs. Record commands, checkout, versions, settings, elapsed times, outputs, limitations, and discrepancies in the development log.
- **Acceptance criteria.** Test discovery through publication with no network dependency. Verify both policies, conservation and unique keys, DST and zero/missing semantics, output provenance, and logical reproducibility on repeated execution. Verify the raw inputs are unchanged. Compare baseline results against the scope-matched EDA, including 48,722,602 raw rows and 48,619,345 temporally and geographically eligible rows. Resolve or explain differences with evidence. Capture Windows and Ubuntu regression results.
- **Verification.** Run the quality gate below. Review full-year manifests, audit counts, partitions, and grid dimensions. Record observed run time and resource constraints and any coverage limitations.
- **Risk.** Full-year scans and spill files can exceed local resources. Confirm disk capacity and use bounded smoke runs before full execution.

## Quality gate

Each implementation milestone adds focused synthetic tests, actual DuckDB transformations where relevant, and proportionate real-data checks. Run `uv run pytest --cov --cov-report=term-missing`, `uv run ruff check .`, and `uv run ruff format --check .`. Keep the existing 90% combined coverage floor. Record actual commands, results, elapsed times, and limitations. CI covers Ubuntu and Windows. The [development log](../development-log.md) distinguishes historical evidence from new measurements.

## Open decisions

The owner approved the initial citywide coverage proxy and current reference ID-set policy in the autonomous development assignment. ADRs 010 and 011 record them. The items below describe future revisions and exceptional cases. All Phase 02 functionality and full-year Windows checks are implemented. M02.10 remains open for current Ubuntu execution, which is unavailable locally because WSL is not installed. The existing CI matrix can verify this after an owner-authorized push or in an available Ubuntu environment.

- **Source coverage before zero filling.** The owner must approve the operational definition if it establishes or changes research methodology. Decide which evidence can support adequacy, the time and geographical granularity, and how to represent unknown coverage. File presence and aggregate activity alone leave individual zone-hour completeness unverified. Keep absent combinations unavailable wherever adequacy cannot be defended.
- **Reference completeness for additional periods.** The 2025 lookup supports an explicit check for this scope. Before accepting a different geography or reference vintage, establish an authoritative expected-ID set and how its version is tied to the input periods. Escalate if a proposed fallback would redefine eligibility.
- **Impossible local timestamps.** The specification skips the nonexistent spring hour in the grid. If records with that local label are encountered, quantify and audit them. Obtain a methodology decision before excluding, shifting, or mapping them if the established rules do not resolve the case.
- **Storage and audit contracts.** Finalize the physical schema and partitioning in M02.8 and reconciliation audit representation in M02.5. Escalate decisions that change accepted methodology or architecture. Routine format decisions can be made from measured needs within the accepted specification.
