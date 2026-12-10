# Phase 07 Checkpoint C — application integration

Date: 2026-12-07. Owner-authorized M07.7–M07.9; M07.10 remains excluded.
Starting checkout: clean `development/phase-07`,
`010ada837a3b16aef37eb6a8835ff59934195927`. Local main/origin-main remain
`1fcde7b3f70ad9dff40db1b39d60e884efcc00e8`; live remote verification remains outstanding.
This report records implementation; the separate final execution report records admission
and research disposition. Historical reports 039/040 and their evidence are immutable.

## API and ownership

The additive `/api/v1/decisions` API exposes capabilities, explicit single-epoch compute,
completed experiments, bounded result pages and provenance. Pydantic/OpenAPI contracts
preserve exact rationals as numerator/denominator strings with separate approximate values.
Normal computation uses the existing specialized algorithm, never MILP or LP. H01 is
read-only and excluded from causal compute. Missing inputs fail explicitly without source
substitution. Causal policy inputs contain no future outcomes or outcome masks.

Compute validates catalog, version, issuance, horizon, policies and scenario before ownership.
It shares host locking and heavy admission; a paused or otherwise nonterminal operational
run blocks decisions. Conversely decision ownership blocks operational commands, activation
and starts before mutable state changes. Ownership remains inside native work until completion
on HTTP cancellation. No runner, operational schema or mutable decision database was added.
Loopback Host/Origin checks, JSON control token, 16KiB body bound and typed errors apply.
Compute retains existing admission limits and a 60-second cooperative request bound.

Reads accept only server-indexed completed publications, verify hashes and bound the whole
selected population to 50,000 rows before paging (5,000 maximum page, 744-hour interval).
Ordering is origin/decision/zone. Outcomes appear only in a separate retrospective contract;
primary and point-only supports remain explicit, with nullable denominators/undefined reasons.
Provenance includes artifact/model hashes, source identity/dirty state, source file hashes,
three lock hashes and package versions. In-memory provenance retains 64 recent entries.

## Dashboard and actual rendering

The fifth view is **Decision Allocation — Simulation**, with explicit compute, cancellation,
duplicate prevention and stale-response protection. It presents source/epoch/scenario/policy,
reference/recommended vectors, exact planning evidence, feasibility, actual adjustment/cost,
runtime and provenance. Eight logical primary policies use seven physical vectors: P04=P06.
The all-zone map/table shares accepted offline geometry; gold/green differences are capacity
units, without routes or moving vehicles. Quantiles are marginal and uncalibrated. Retained
retrospective comparisons never recompute decisions; causal and noncausal results are labelled.

Actual Chromium + Uvicorn evidence is retained under
`data/processed/phase07c-verification-v1/browser-real-02/`. Inspected full-page screenshots at
1920×1080, 1440×900, 1366×768 and 390×844 show readable 15px text, 100% zoom, no document
horizontal overflow and scrollable bounded tables. The map has all 263 mapped zones.
Both actual browser runs each explicitly computed one development epoch: seven physical
decisions, four specialized calls and three baseline calls; all seven vectors/IDs/exact F
matched retained B decisions. Thus application verification consumed eight specialized calls,
six baseline calls, zero real MILP and zero LP. Browser reports record no external requests,
page errors or console errors. Server walls were 15.4288621s and 15.4002991s; peaks
356,786,176/357,883,904 bytes; minimum available 4,138,303,488/3,871,993,856 bytes; no breach.

## Findings and corrections

Initial browser tests exposed fifth-navigation overflow on narrow screens: flex wrapping
fixed it, and seven targeted navigation/decision/operational tests passed. Initial cancellation
verification awaited a shielded cancellation before releasing its controlled native worker;
the test ordering was corrected and ownership was proven held throughout native work.

Visual inspection of the first real browser run caught missing optimized retrospective metrics.
B prelude decisions are stored separately from their epoch evaluation. Result retrieval now
finds evaluation partitions by epoch across all policies. A dedicated cross-partition test and
the second real browser run require all seven physical metrics to be included and nonnull.
The first screenshots/reports and failed test attempts are retained, not overwritten.

## Publication storage and measured implementation overhead

A lossless re-encoding pilot reconstructed all 1,176 B development decisions, 309,288 rows,
evaluation metadata and ledgers. Existing plain JSON/snappy default reads/writes remain
supported. Opt-in gzip JSON (deterministic mtime, level 6) and zstd Parquet produce v2
publications with full member hashes and exact readback. Source 20,222,907 bytes became
1,389,435 bytes. Pilot wall was 198.5186111s including verification, carried into admission.
This is a development-schema projection, not a measured Q1 output size.

The pilot also exposed repeated decision-ID hashing once per zone. Hoisting the unchanged
identity once per vector preserves identical 1,841 sample rows: measured repeated construction
0.152304/0.150419/0.152571s versus hoisted 0.000815/0.000788/0.000797s. This measures row
construction only, not a claimed whole-pipeline speedup or optimizer change. Complete
publication validation still performs full lossless readback. Required evidence/precision
and physical rows are preserved; nothing was deleted.

## Verification evidence

Evidence root: `data/processed/phase07c-verification-v1/`. Initial combined native regression
passed 663 tests in 280.17s (supervised wall 283.1141965s), combined coverage 92.54%, above
the unchanged 90% gate. Subsequent provenance/publication/research-runner changes require
the final current-source bounded regression recorded in the execution report.
Current targeted decision tests: 84 passed in 3.42s, including frozen schedule, cache exact
reconstruction/corruption, pre-invocation budget persistence, failed/interrupted counting and
cached timeout refusal; these tests use mocked native references. Frontend: 37 unit tests,
strict TypeScript and production build passed. Existing bundle-size and upstream deprecation
warnings remain disclosed. No dependencies, locks, training, calibration or input data changed.

Final current-source verification: scientific411 passed (162.58s; supervised164.1214648s),
backend256 passed (160.51s), merged statement/branch coverage92.53% with unchanged90%
gate. Final browser14 passed (25.1s), frontend37 passed, strict types/build/Prettier,
Ruff lint/format (335 files), actual OpenAPI export and whitespace passed. The root
scientific environment separately passed all4 research recovery tests after making backend
catalog imports lazy, preserving root-only CI dependency isolation. An initial supervisor
command used the backend interpreter lacking psutil; it failed before tests/solver work;
the unchanged root supervisor environment was then used successfully. The historical B
document checker correctly rejected C paths under its old B-only scope; a C checker
retains link/equation/whitespace checks with the authorized C path scope and passes.
