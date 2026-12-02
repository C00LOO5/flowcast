# Phase 03 formal acceptance and closure

**Status:** Accepted by the project owner on 2026-12-02 after confirmation of independent review and current hosted Windows/Ubuntu CI. **M03.1-M03.10 and Phase 03 are complete.** Phase 04 implementation is not authorized by this closure.

## Accepted evidence

The owner accepted the independent review of `8e45da5211d194bc3b9b15e298be5fd94ca70386`, recorded with separate reviewer authorship in [report 012](012-phase03-independent-review.md). That review recommended Accept pending hosted CI, with no Critical/High/Medium findings and one Low portability finding, deferred as TD-15.

This closure directly queried GitHub Actions for [PR #2](https://github.com/C00LOO5/flowcast/pull/2). The workflow's actual reported source/head revision is **`088d2c9732ddcba134cf9ef95816d6ca1e9a40c4`**, exactly the revision specified by the owner. [Workflow run 46854041673](https://github.com/C00LOO5/flowcast/actions/runs/46854041673) completed with **success**. Both job results, timestamps and durations were verified from the GitHub API, rather than inferred from local results or owner-supplied screenshots.

| Hosted Python 3.12 job | Result | Started (Europe/Berlin, 2026-12-02) | Completed | Job wall duration | Evidence |
|---|---|---|---|---:|---|
| windows-latest | Success | 10:44:31 CET | 10:45:48 CET | 77 seconds | [Job 143365839687](https://github.com/C00LOO5/flowcast/actions/runs/46854041673/job/143365839687) |
| ubuntu-latest | Success | 10:44:32 CET | 10:45:15 CET | 43 seconds | [Job 143365839961](https://github.com/C00LOO5/flowcast/actions/runs/46854041673/job/143365839961) |

Both jobs report successful checkout, Python/uv setup, locked dependency installation, Ruff lint, Ruff formatting, and pytest with coverage under the unchanged 90% gate. These are job durations, not separately measured pytest durations. Historical local/reviewer test counts, timings and 97.11% coverage remain attributed to their original reports; they were not rerun locally for documentation closure.

The API reported PR base `2808ba6d1a062f0c844704802522ec96a99f7eb1` and PR merge/test ref `b0cb158d9b3f6fb92758791173a145cf37643594` at this checkpoint. The reported Actions head SHA above identifies the tested source revision; the temporary PR test ref must not be confused with the eventual regular merge commit. Raw observed API evidence is retained at `data/tmp/phase03-final-closure-evidence/ci-acceptance-088d2c9.json`.

## Final closure commit and merge gate

The owner authorized a descriptive documentation closure commit on `development/phase-03`, pushing it to origin, and merging PR #2 only after **both current hosted jobs pass for that final PR head**. The pre-closure run above establishes formal milestone acceptance but is not substituted for final-head merge gating. Do not merge a failing or stale-tested revision.

Final-head run/job identifiers, tested SHA, results and durations are retained in `data/tmp/phase03-final-closure-evidence/ci-final-pr-head.json` after observation and reported in the closure handoff. The final PR checks remain available through [PR #2 checks](https://github.com/C00LOO5/flowcast/pull/2/checks). A regular merge commit is required where repository settings permit; milestone commits, development branches and Git history must remain intact. Synchronize local main by fast-forwarding to origin/main after the remote merge and verify the merge tree/history. No force-push or history rewrite is authorized.

## Approved cleanup and retained evidence

The owner approved removal only within the original 32 exact candidate roots listed in the [storage retention record](../plans/phase-03-storage-retention.md). All 32 were present and still matched their original total **46,451,807 bytes**. All were removed; none were skipped. No additional paths, Git garbage, branches or retained publications were selected.

| Cleanup checkpoint | Logical regular-file bytes |
|---|---:|
| Workspace before removal | 3,724,856,751 |
| Workspace after removal and retained execution record | 3,678,457,752 |
| Gross disposable payload removed | 46,451,807 |
| New retained cleanup execution record | 52,808 |
| Net logical storage recovered | 46,398,999 |

Measurements exclude filesystem allocation metadata and do not claim physical free-space recovery. They precede later documentation, CI-record and Git bookkeeping growth. Before/after regular-file counts were 24,957/20,676; skipped links/junctions were 915/165. The approved removal unlinked child links without following their targets. The protected metadata fingerprint matched for **20,672 retained files**. **258 raw/reference/canonical/Phase 03 files** matched SHA-256 before and after cleanup.

Relevant job/process checks found no active forecasting, test, notebook, DuckDB or Git job; the cleanup helper and its verified `.venv` launcher were distinguished from unrelated Python jobs. Every candidate regular file passed a read-only exclusive-open check, and process checks were repeated before deletion. Root paths resolved within the approved workspace; linked ancestors were rejected. A saved PowerShell helper was refused before inspection/deletion; the existing Python environment performed bounded native filesystem operations instead, without changing execution policy. The exact inspection/removal paths, sizes, retained hashes, activity checks and safety record remain in `data/tmp/phase03-final-closure-evidence/cleanup-execution.json` and `inspection.json`.

Retain all raw/reference data, `phase02-remediation-2025-v1`, all four Phase 03 publications (`phase03-validation-v1`, `phase03-sensitivity-validation-v1`, `phase03-test-v1`, `phase03-final-analysis-v1`), frozen selection/configuration, manifests/provenance, research reports, independent review fixtures/coverage, named verification/resource evidence, environments/lockfiles and source/tests. No forecasts or preprocessing were regenerated for cleanup verification.

## Scope, limitations and handoff

No forecasting source, methodology, parameters, selection, evaluation population, dependencies or benchmark results changed. TD-13, TD-14 and TD-15 remain deferred as documented. In particular, TD-15's original absolute reference-path dependency does not invalidate the accepted local experiment and is not remediated here.

Recorded pickups measure fulfilled trips; timely hourly observations remain assumed, coverage is a proxy, autumn ambiguity remains unavailable, R3 remains retrospective, full-year EDA included test months, and annual history is limited. SES alpha 1.0 equals persistence for this retained experiment because every zone has training observations; it is not universal for zones first observed during evaluation under the accepted SES initialization rule. The negative B05 test generalization finding and original frozen selection remain unchanged.

Phase 03 is ready to support separately authorized Phase 04 planning. No additional comprehensive audit, benchmark run, dependency addition or Phase 04 implementation is part of this closure.
