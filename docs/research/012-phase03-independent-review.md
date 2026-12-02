# Phase 03 independent technical and scientific review

**Date recorded:** 2026-12-02. **Recommendation:** Accept pending hosted CI.

**Reviewed revision:** `8e45da5211d194bc3b9b15e298be5fd94ca70386` on `development/phase-03`.

**Subsequent acceptance:** The owner formally accepted Phase 03 after direct confirmation of current Windows/Ubuntu success at 088d2c9, run 46854041673. See [report 013](013-phase03-formal-acceptance.md). The recommendation and review-time pending-CI statements below retain their original scope.

## Authorship and evidence attribution

The independent review was performed by the separate Codex reviewer in the **P03-Reviewer** chat (`01a235e5-b2bd-7002-a78f-060f84c60b70`), acting as reviewer rather than the original implementation agent. The project owner received and accepted its recommendation and confirmed that the independent review gate is satisfied. This repository record was prepared by the implementation agent from the owner's accepted summary and the reviewer's final report. It is not a new review or a claim that the implementation agent independently performed these checks.

The reviewer reported a clean tracked working tree before and after review. The retained benchmark records clean execution revision `588a8a7838970957d8fd1fa55a723ec1264f1a13`; later changes through the reviewed revision concern verification, tests and documentation rather than model logic. The reviewer did not modify source, documentation, canonical data or the completed publication, create commits, push, merge or delete artifacts. Ignored review fixtures and coverage evidence were created under `data/tmp/` and remain retained.

## Recommendation and findings

The reviewer found **no Critical, High or Medium defects** affecting the retained benchmark or scientific conclusions. One **Low, nonblocking portability finding** concerns the original absolute reference-file path. No blocking implementation remediation, additional unrestricted review cycle or benchmark rerun is required. The finding is recorded as **TD-15** in the [technical debt register](../technical-debt.md).

The independent technical and scientific review gate is satisfied for the retained 2025 experiment. **M03.10 and Phase 03 remain formally open pending current hosted Windows and Ubuntu CI and subsequent owner acceptance.** Local or independently reported checks must not be presented as hosted CI results.

## Independently reported verification

The following are results reported by the independent reviewer, not checks rerun during this documentation closure:

| Check | Independently reported result |
|---|---|
| Publication artifact hashes | All 120 verified |
| Consumed canonical partition hashes | All 24 verified |
| Canonical source grids | 2,303,880 source rows validated per policy, including keys, calendars and masks |
| Forecast reconstruction | 21,466,060 saved forecast rows independently reconstructed and compared, including history, ages and fallback behavior |
| Evaluation actuals | Matched canonical baseline targets for both historical input policies |
| Training MASE scales and common support | Independently reconstructed |
| Metric values | 296,800 independently matched across native/final, own/common, per-zone/pooled/macro summaries |
| SES candidate selection | All six candidate alpha scores reproduced |
| Primary validation model selection | All seven model scores reproduced |
| Frozen choices | SES alpha 1.0 and B05 selection reproduced |
| Independent comparison runtime | 115.38 seconds |
| Regression suite | 255 tests passed in 71.92 seconds |
| Combined statement/branch coverage | 97.11%, above the unchanged 90% gate |
| Ruff lint and formatting | Passed; 101 files already formatted |
| Publication contract | Schema, count, inventory and frozen-configuration validation passed |

The reviewer used separate inline pandas/NumPy/PyArrow calculations without production forecasting or metric routines for the independent reconstruction. Separate scalar SES controls covered all six alphas, missing observations, all four horizons and a zone without training observations. The reviewer also reported passing forecast CLI help and Git whitespace checks. No full production forecast benchmark or Phase 02 preprocessing pipeline was rerun for the review. Original benchmark runtime/memory remain retained execution evidence, not measurements repeated by the reviewer.

## Reviewer scratch-calculation corrections

The reviewer disclosed initial failures in its own scratch calculations involving **array mutability**, **undefined WAPE handling** and **floating-point comparison precision**. Those independent calculations were corrected, after which all assertions passed. These are review-workspace corrections, not production defects, implementation remediation, failed production experiments or changes to the retained benchmark.

## Scientific qualification: SES and persistence

SES alpha 1.0 and persistence are equivalent **for the retained canonical experiment because every zone has training observations**. SES then represents the latest assimilated available observation and holds through gaps, matching persistence. This equivalence is not universal: for a zone first observed during evaluation, persistence can begin using that observation while the accepted SES initialization rule leaves SES uninitialized for the experiment. Fallback behavior does not erase that native-prediction distinction.

The reviewer supported the reported negative generalization finding: validation-selected B05 has test h1 MAE 6.015756 versus persistence's 5.738318, and R3 inputs worsen B05 to 6.085223. B05 remains selected. Configuration identity, timestamps and Git history support freezing before test scoring; the reviewer found no evidence of test-informed reselection while noting that repository evidence cannot establish unrecorded activity.

## Deferred portability finding

The forecasting loader uses the manifest's original absolute reference path directly: `E:\github_projects\flowcast\data\raw\taxi_zone_lookup.csv`. A read-only reviewer simulation making that location unavailable caused loading to fail before reading a partition. The literal is not an absolute POSIX path; the reviewer did not execute an Ubuntu relocation scenario.

The local benchmark remains valid. Relocation to another checkout or operating system needs additional reference-path handling. Future remediation should add an explicit reference-path override, preserve the original manifest and require its recorded reference SHA-256. Implementation is deferred until cross-host replay, containerization or deployment makes it materially relevant. No loader, canonical manifest, publication or methodology change is authorized or needed for this Low finding now.

## Closure-task checks and remaining gate

This closure records accepted evidence, updates status/qualification/debt documentation, checks documentation links, whitespace and repository scope, and prepares the authorized development-branch push and pull request if needed for CI. It does not rerun reviewer calculations, regression tests, forecasts or preprocessing. Actual Git/hosted CI outcomes are recorded separately in the development log or closure report as observed; none of the independent results above constitutes evidence that current hosted Windows/Ubuntu jobs have passed.

Known limitations remain: assumed timely observations, citywide coverage proxy, unresolved autumn ambiguity, retrospective R3, prior test-month EDA exposure, limited annual history and the previously recorded fingerprint/verifier constraints. No material blocker requires Phase 02 to reopen. No Phase 04 work begins here.
