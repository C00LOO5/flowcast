# Phase 03 local implementation review and targeted verification

**Date:** 2026-12-02. **Authorship:** implementing agent. This is the session's comprehensive implementation review and separate computational verification record; it is not an external independent reviewer approval.

**Subsequent status:** The owner accepted the separate independent review of 8e45da5, recorded in [report 012](012-phase03-independent-review.md). That gate is now satisfied; subsequent hosted Windows/Ubuntu CI at 088d2c9 passed and the owner formally accepted Phase 03, as recorded in [report 013](013-phase03-formal-acceptance.md). The local review narrative below retains its historical scope and authorship.

## Review scope

Reviewed the accepted specification and M03.2-M03.10 local deliverables against the code, tests, frozen configuration and saved benchmark. Inspected canonical loader contracts and nullable masks, split/issuance/horizon arithmetic, training-only fits/scales, sequential state and immutable predictions, terminal fallback rules, validation-only alpha/model selection, failure population retention, native/final common support, pooled/per-zone/macro formulas, paired R3 scoring targets, physical artifact schemas, provenance and retention boundaries.

The test run used the frozen configuration from validation and clean implementation revision 588a8a7. Subsequent changes add only verification/tests/documentation, not model logic or choices. There was one held-out forecast execution. Inspection found no remaining material implementation defect in the supported 2025 experiment. This is a scoped finding, not a guarantee or independent acceptance approval.

## Genuine verifier integration issues and targeted resolution

1. The first SQL verifier attempted parameterized CREATE VIEW. DuckDB rejected prepared parameters for that statement. Replaced path binding with the installed relation `read_parquet(...).create_view(...)` API and used parameterized temporary tables for training aggregates.
2. The next check flagged 1,578 history-age rows. Targeted condition counts isolated only history-age arithmetic; sampled rows crossed Europe's autumn transition. DuckDB inherited Europe/Berlin, so date_diff on TIMESTAMPTZ counted local hour boundaries. The production forecasts and stored age indices use elapsed UTC correctly. Setting the verifier session timezone to UTC resolved the false positives. A real DuckDB regression test now checks the 167-hour history interval across the European transition. No target, forecast or metric changed.
3. Before reading the next relation, DuckDB reported an unfinished scalar result. Added explicit connection.complete() at the relation-switch boundary, matching the established installed-API requirement. No forecasting rerun was needed.

These are verifier integration corrections, not invented production defects. After targeted corrections, the command completed successfully with all full-population consistency checks, 560 pooled metric reconstructions and 40,710 SQL native/fallback prediction samples. The script uses a managed connection, 4GB/four-thread settings and an isolated data/tmp spill directory; connection/spill cleanup follows the existing context manager. Its resource settings are not a process memory cap.

## Coverage of scientific controls

- Complete explicit UTC input partitions, hashes, supported reference IDs, schema and mask errors are tested synthetically and real canonical partitions were consumed without reconstruction.
- Training-only means/scales and frozen selections are separate from observation updates; future mutation tests leave earlier predictions unchanged. Test-period selection timestamps are rejected by the alpha selector.
- Daily/weekly lags use exact UTC offsets and retain missing rows. The fall ambiguity remains null in scoring targets; exact missing seasonal history invokes fitted fallback.
- Native/final values, fallback identities, history timestamps and statuses round-trip through Parquet. Failed model rows remain visible in an incomplete destination without a completion manifest.
- Metrics use declared support and report undefined denominators. Full output SQL reconstruction verifies common-support population, errors and pooled metrics. Canonical controls also check target scope and sampled forecasts against separate processed-input SQL means/lags/ASOF lookups.
- Rehashed schema/count/scope corruption, unexpected files and direct digest/configuration/source tampering are rejected in tests. No comparison silently drops failed models.

## Remaining limitations and gates

The independent SQL path supplies semantic evidence but is not a complete independent code review. Forecast samples are deterministic, not exhaustive; whole-population keys/errors/support and pooled metrics were checked. Its SES closed-form control is specific to the actual selected alpha 1.0. Other selected alphas would require an additional independent recurrence control before applying that verifier to another experiment.

No additional unrestricted audit was run. An external independent reviewer approval remains outstanding under the phase plan. Current hosted Windows/Ubuntu CI also remains outstanding because push/remote publication was not authorized. The implementing agent's 255-test Windows result and 97.11% coverage are explicitly local. Low-impact source-fingerprint portability and verifier-scope constraints are recorded in technical debt. No material blocker requires Phase 02 to reopen.
