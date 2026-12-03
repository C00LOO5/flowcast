# Phase 04 consolidated storage retention checkpoint

## Actual authorized cleanup completed,2026-12-03

The owner formally accepted Phase04/M04.10 and authorized the exact77-root inventory. PR3 was regularly merged at `50e0872c400b3959382723d83f6cf641ddc40914` after successful final-revision CI; [merged-main run47017721549](https://github.com/C00LOO5/flowcast/actions/runs/47017721549) also passed Windows/Ubuntu before deletion. Local main and origin/main were synchronized and clean. The development branch and complete milestone history remain preserved.

**Removed77 approved roots; skipped0. Actual logical recovery:273,830,595 bytes.** Every approved root matched its recorded bytes, regular-file count and skipped-link count. All77 paths are now absent. No extra root or newly discovered file outside those roots was deleted. Full per-root outcomes and exact paths are retained in `data/processed/phase04-closure-v1/cleanup/outcomes.json`; the original immutable77-root authority remains unchanged at `phase04-review-retention-v1/inventory.json`, SHA-256 `3904f4e534b243a42ce2e8f037df2735102c150454c22bd6aea1ad153430d09c`.

| Actual measurement | Logical regular-file bytes |
|---|---:|
| Workspace immediately before removal | 6,252,876,886 |
| Workspace immediately after removal | 5,979,046,291 |
| Measured difference | 273,830,595 |
| Sum of removed roots | 273,830,595 |

No audit-file writes intervened between the paired workspace measurements. Subsequent outcome manifests, documentation and Git/CI evidence add retained storage afterward; these numbers are the cleanup checkpoint, not a promise about later workspace size. Physical allocated/free-space recovery is not claimed.

Native PowerShell revalidated absolute paths inside the workspace, rejected traversal/root/ancestor links, confirmed idle training/verification/notebook processes, verified retained reviewer children/anchors and copied superseded StageA manifests/measurement, and saved `protected-before.json`. It removed regular files/directories and unlinked950 existing link/junction entries without traversing targets. Post-checks verified **2,551 protected file hashes and165 protected link targets, zero mismatches**. Freeze, generalization and independent-review manifest anchors remain the accepted hashes. All required raw/reference/canonical/Phase03/StageA-B-C/model/transform/freeze/ledger/resource/prediction/reviewer/supplement/hosted evidence and reproducibility inputs remain retained. The Python environment, original authority/manifests, Git history and branches were preserved; no Git GC or broad cleanup occurred.

Required cleanup evidence: `data/processed/phase04-closure-v1/cleanup/` contains the exact authority copy and digest, executed PowerShell source, merged-main CI gate, per-root preflight with link targets, protected pre-hashes, actual per-root outcomes and completion manifest. Outcomes SHA-256: `a218ea910fb280b1a3abdd6aa28cf7045bf27ac34e1be909fadaa03c29fb4d22`; completion manifest: `bc5cca633265cc0befde884747e641511097c07c16836237a828fe44b2305fe3`. This is required retained verification evidence, not a disposable fixture. Closure-specific hosted logs/manifests are retained alongside it in `phase04-closure-v1/ci/`.

The historical proposal tables below remain for provenance and regeneration; their77 approved roots have now been removed and must not be interpreted as a fresh deletion list. No further deletion is authorized. Actual-outcome documentation follows a normal branch/PR/CI process. Phase05 has not started.

## Owner-authorized closure cleanup,2026-12-03

The owner formally accepted Phase04 and authorized removal of **only the77 exact roots /273,830,595 logical bytes** in `data/processed/phase04-review-retention-v1/inventory.json`, after successful regular PR3 merge and merged-main verification. Original inventory/publications/manifests stay immutable. This supersedes earlier no-deletion authority below, not the exact path list or evidence protections. Actual removal/skips, bytes and before/after workspace measurements will be recorded after execution; no prospective savings are claimed as recovered. Preserve reviewer/supplement/hosted evidence, raw/reference/canonical inputs, required StageA/B/C artifacts, models, freeze, ledgers and reproducibility inputs. Revalidate path populations and links, confirm idle processes and retain pre/post protected hashes. Materially changed roots must be skipped. No broad cleanup, Git GC, branch deletion or Phase05 work is authorized.

## Independent-review retention update, 2026-12-03

Post-inventory required evidence now also includes `data/processed/phase04-hosted-ci-v1/`: immutable run-specific API metadata, original Windows/Ubuntu logs, PR identity/body and completion manifests. First successful run:46992975470 at34931d6. Preserve subsequent current-HEAD run records too. These are new retained verification evidence after the measurement checkpoint, excluded from its byte totals and from all77 disposable roots. No cleanup or additional disposable proposal is implied.

The original inventory below remains a historical checkpoint: **74 candidate roots / 260,979,377 logical bytes**, unchanged. The new immutable inventory is `data/processed/phase04-review-retention-v1/inventory.json`, with completion manifest and its measurement script. It remeasured every prior candidate (same bytes/file counts), added the following three roots, and did not follow symbolic links/junctions. **Current proposal:77 roots / 273,830,595 logical bytes**; increment **12,851,218 bytes**. No deletion is authorized or performed; actual recovered space remains **0 bytes**. Physical recovery is not inferred from logical sizes.

| Additional exact candidate path | Logical bytes | Regular files | Skipped links/junctions |
|---|---:|---:|---:|
| `E:/github_projects/flowcast/data/tmp/independent-phase04-20261202` | 12,805,994 | 1,066 | 112 |
| `E:/github_projects/flowcast/data/tmp/independent-phase04-cache` | 29,799 | 4 | 0 |
| `E:/github_projects/flowcast/data/tmp/phase04-reporting-check-v1` | 15,425 | 1 | 0 |

These are synthetic/corruption test fixtures, pytest cache and the supplementary calculator's synthetic fixture. They are distinct from retained scientific evidence. Regeneration uses the existing regression suite with a fresh workspace `--basetemp`/cache path, or the retained `verify_phase04_reporting.py` in a fresh fixture/publication destination. These instructions are not permission to overwrite evidence or delete anything. Exact-path approval and fresh idle/path/link checks are still required before cleanup; skipped links must not be followed outside the workspace.

**New required evidence:** `data/processed/phase04-independent-review-v1/` retains byte-identical reviewer scripts, numerical results, run output and coverage database, plus original-path/mtime/hash provenance and the preservation script. Original `data/tmp/independent_phase04_review.py`, `independent_phase04_controls.py`, `independent-phase04-results.json`, `independent-phase04-run.txt` and `.coverage-independent-phase04` also remain; none is proposed disposable here. The final scratch scripts are retained unmodified; no missing intermediate failed versions are invented. See [review018](../research/018-phase04-independent-review.md) for all hashes and attribution.

Retain `phase04-validation-uncertainty-supplement-v1` (source identities, zone population, six means and second-method checks), `phase04-reporting-verification-v1` (bounded check results and verifier) and this new inventory publication. All Stage A/B/C inputs, caches needed for reproduction, model bundles, original manifests/freeze and scientific evidence remain protected. TD-16 correction is deferred; neither supplementation nor review authorizes model regeneration under the exhausted55-fit budget.

This measurement checkpoint recorded workspace **6,250,889,399 bytes / 36,540 regular files**, skipping1,115 links/junctions. Existing and newly retained Phase04 derived publications before inventory/report/Git growth totaled **2,213,408,644 bytes**, still below5GiB. The measurement precedes this inventory's own files and subsequent documentation/commit growth; it is not a claim about exact post-commit storage. No broad cleanup or deletion was performed. Independent review is accepted; hosted CI and formal owner acceptance remain pending.

## Earlier Stage C checkpoint

**Date:** 2026-12-02. **Status:** Inventory/proposal only. No deletion authorized or performed.

Measured logical regular-file sizes without following symbolic links/junctions, after all fitting, evaluation, verification and test jobs finished. This checkpoint precedes inventory/report/Git growth; physical recovered disk space is not claimed. Detailed inventory: data/tmp/phase04-stage-c/consolidated-storage.json.

Workspace: **6,237,033,001 bytes**; Stage B checkpoint: **4,538,414,710**; measured growth: **1,698,618,291 bytes**. New raw Q1 sources occupy **190,739,682 bytes**. All Phase 04 derived publications, including preserved superseded Stage A outputs, total **2,213,037,258 bytes**, below the5GiB envelope. Stage C active spill/independent-check temporary files were0 bytes.

## Required scientific evidence, reusable artifacts and inputs

Retain raw/reference datasets, canonical2025 and new baselineQ1 publication, all Phase 03/Stage A/Stage B evidence, original freeze/model bundles and transforms, appended master ledger plus its immutable snapshots, acquisition records, all final A/B predictions/scoring rows/support/metrics, refitted models/index, analytical tables/figures, execution/source snapshots, named coverage databases/test logs, local verification evidence, source/tests/docs/ADRs and dependency environment/lockfiles.

The original Stage B root grew only through the explicitly authorized mutable master-ledger append. Its original 37 entries and frozen ledger snapshot are unchanged; completed candidate artifacts remain immutable. Stage C reuses verified Stage B feature caches for January-October rather than duplicating full-year feature bases. These caches are reproducibility inputs. All fifteen new model bundles are reusable fitted artifacts, distinct from the original Experiment A models.

| Retained Phase 04 publication under data/processed | Logical bytes | Files |
|---|---:|---:|
| `phase04-acquisition-2026-q1-v1` | 10483 | 5 |
| `phase04-baseline-2026-q1-v1` | 13490740 | 22 |
| `phase04-stage-a-january-v1` | 6932114 | 12 |
| `phase04-stage-a-january-v2` | 6931551 | 11 |
| `phase04-stage-a-january-v3` | 6932453 | 11 |
| `phase04-stage-a-l1-pilot-v1` | 201437 | 7 |
| `phase04-stage-a-poisson-pilot-v1` | 238714 | 7 |
| `phase04-stage-a-ridge-pilot-v1` | 372 | 1 |
| `phase04-stage-a-ridge-pilot-v2` | 53383 | 6 |
| `phase04-stage-b-v1` | 705645930 | 577 |
| `phase04-stage-c-v1` | 1472600081 | 287 |

## Exact proposed disposable roots

The table includes all earlier209.87MB Stage A and30.14MB Stage B proposals plus new synthetic/corruption fixtures and pytest caches. Preserve named coverage/logs and source tests before cleanup. No canonical fit, source dataset, model, freeze, scientific result or execution snapshot is proposed for removal. Owner approval of exact paths plus fresh idle/path/link checks is required. Git storage/history is preserved; any Git temporary garbage is a separate approval item.

| Exact candidate path | Current logical bytes |
|---|---:|
| `E:/github_projects/flowcast/data/processed/phase04-stage-a-january-v1` | 6932114 |
| `E:/github_projects/flowcast/data/processed/phase04-stage-a-january-v2` | 6931551 |
| `E:/github_projects/flowcast/data/tmp/m042-cache-01` | 1422 |
| `E:/github_projects/flowcast/data/tmp/m042-cache-full` | 23832 |
| `E:/github_projects/flowcast/data/tmp/m042-full-01` | 6992657 |
| `E:/github_projects/flowcast/data/tmp/m043-cache-01` | 1991 |
| `E:/github_projects/flowcast/data/tmp/m043-cache-02` | 2086 |
| `E:/github_projects/flowcast/data/tmp/m043-cache-03` | 1991 |
| `E:/github_projects/flowcast/data/tmp/m043-cache-full` | 25290 |
| `E:/github_projects/flowcast/data/tmp/m043-full-01` | 7143702 |
| `E:/github_projects/flowcast/data/tmp/m043-target-01` | 149656 |
| `E:/github_projects/flowcast/data/tmp/m043-target-02` | 127034 |
| `E:/github_projects/flowcast/data/tmp/m043-target-03` | 206802 |
| `E:/github_projects/flowcast/data/tmp/m044-cache-01` | 1200 |
| `E:/github_projects/flowcast/data/tmp/m044-cache-02` | 1267 |
| `E:/github_projects/flowcast/data/tmp/m044-cache-03` | 707 |
| `E:/github_projects/flowcast/data/tmp/m044-cache-full` | 26024 |
| `E:/github_projects/flowcast/data/tmp/m044-full-01` | 7297260 |
| `E:/github_projects/flowcast/data/tmp/m044-resource-03` | 2023 |
| `E:/github_projects/flowcast/data/tmp/m044-target-01` | 90136 |
| `E:/github_projects/flowcast/data/tmp/m044-target-02` | 91236 |
| `E:/github_projects/flowcast/data/tmp/m045-cache-01` | 1381 |
| `E:/github_projects/flowcast/data/tmp/m045-target-01` | 208962 |
| `E:/github_projects/flowcast/data/tmp/stage-a-cache-final` | 26872 |
| `E:/github_projects/flowcast/data/tmp/stage-a-final-01` | 7508069 |
| `E:/github_projects/flowcast/data/tmp/stage-a-resource-cache` | 804 |
| `E:/github_projects/flowcast/data/tmp/stage-a-resource-cache-02` | 707 |
| `E:/github_projects/flowcast/data/tmp/stage-a-resource-final` | 2460 |
| `E:/github_projects/flowcast/data/tmp/stage-a-resource-final-02` | 2495 |
| `E:/github_projects/flowcast/data/tmp/uv-phase04` | 166072294 |
| `E:/github_projects/flowcast/data/tmp/m046-cache-01` | 803 |
| `E:/github_projects/flowcast/data/tmp/m046-cache-02` | 1033 |
| `E:/github_projects/flowcast/data/tmp/m046-cache-03` | 763 |
| `E:/github_projects/flowcast/data/tmp/m046-cache-04` | 618 |
| `E:/github_projects/flowcast/data/tmp/m046-cache-full` | 27372 |
| `E:/github_projects/flowcast/data/tmp/m046-cached-01` | 167797 |
| `E:/github_projects/flowcast/data/tmp/m046-full-01` | 7683165 |
| `E:/github_projects/flowcast/data/tmp/m046-readback-01` | 151618 |
| `E:/github_projects/flowcast/data/tmp/m046-target-01` | 167752 |
| `E:/github_projects/flowcast/data/tmp/m047-cache-01` | 1069 |
| `E:/github_projects/flowcast/data/tmp/m047-cache-02` | 1539 |
| `E:/github_projects/flowcast/data/tmp/m047-target-01` | 216861 |
| `E:/github_projects/flowcast/data/tmp/m047-target-02` | 590559 |
| `E:/github_projects/flowcast/data/tmp/m048-contract-cache` | 1083 |
| `E:/github_projects/flowcast/data/tmp/m048-contract-cache-02` | 887 |
| `E:/github_projects/flowcast/data/tmp/m048-control-cache` | 626 |
| `E:/github_projects/flowcast/data/tmp/m048-final-contracts-01` | 1504703 |
| `E:/github_projects/flowcast/data/tmp/m048-final-contracts-02` | 1669520 |
| `E:/github_projects/flowcast/data/tmp/m048-registry-01` | 133 |
| `E:/github_projects/flowcast/data/tmp/m048-registry-cache` | 613 |
| `E:/github_projects/flowcast/data/tmp/pytest-cache-m047` | 28108 |
| `E:/github_projects/flowcast/data/tmp/pytest-m047-final` | 8113787 |
| `E:/github_projects/flowcast/data/tmp/stage-b-cache-final` | 28462 |
| `E:/github_projects/flowcast/data/tmp/stage-b-final-01` | 9785768 |
| `E:/github_projects/flowcast/data/tmp/phase04-stage-c-cache-final` | 29799 |
| `E:/github_projects/flowcast/data/tmp/phase04-stage-c-final-01` | 12805215 |
| `E:/github_projects/flowcast/data/tmp/stage-c-all-cache-01` | 1768 |
| `E:/github_projects/flowcast/data/tmp/stage-c-all-contracts-01` | 2455533 |
| `E:/github_projects/flowcast/data/tmp/stage-c-cache-01` | 827 |
| `E:/github_projects/flowcast/data/tmp/stage-c-cache-02` | 827 |
| `E:/github_projects/flowcast/data/tmp/stage-c-contracts-01` | 75832 |
| `E:/github_projects/flowcast/data/tmp/stage-c-contracts-02` | 74861 |
| `E:/github_projects/flowcast/data/tmp/stage-c-evaluation-01` | 1979561 |
| `E:/github_projects/flowcast/data/tmp/stage-c-evaluation-cache-01` | 882 |
| `E:/github_projects/flowcast/data/tmp/stage-c-historical-cache-01` | 651 |
| `E:/github_projects/flowcast/data/tmp/stage-c-historical-control-01` | 526455 |
| `E:/github_projects/flowcast/data/tmp/stage-c-model-cache-01` | 656 |
| `E:/github_projects/flowcast/data/tmp/stage-c-model-publication-01` | 23591 |
| `E:/github_projects/flowcast/data/tmp/stage-c-publication-02` | 1035535 |
| `E:/github_projects/flowcast/data/tmp/stage-c-publication-03` | 1940220 |
| `E:/github_projects/flowcast/data/tmp/stage-c-publication-cache-02` | 905 |
| `E:/github_projects/flowcast/data/tmp/stage-c-publication-cache-03` | 775 |
| `E:/github_projects/flowcast/data/tmp/stage-c-stat-cache-02` | 663 |
| `E:/github_projects/flowcast/data/tmp/stage-c-stat-controls-02` | 6157 |

New Stage C candidates: **20,960,713 bytes**. Combined gross logical candidate size: **260,979,377 bytes**. Estimated net relative to the pre-Stage-A-evidence-copy state is **260,678,012 bytes**, retaining the previously recorded301,365-byte evidence copies. From the current state the candidate roots themselves total260,979,377 logical bytes; actual physical recovery may differ. **Actual recovered space:0 bytes.**

## Regeneration and execution boundaries

Synthetic roots/caches can be regenerated with the maintained pytest selections/full suite using fresh --basetemp/cache_dir paths under data/tmp; retain named .coverage-phase04-stage-c-final and full-regression.txt. The new native-fit fixtures are tiny synthetic verification, not canonical-data experiments. No network is needed for tests.

Canonical feature caches are reproducible from immutable input scopes/hashes through ml_stage_c_data.cache_paths. Original and refitted native model bundles must be retained: the55-fit experimental budget is exhausted. Re-running training requires explicit owner-approved budget authority and fresh immutable destinations, even when configurations are frozen. Analytical outputs can be reproduced from retained prediction/scoring tables with scripts/analyze_ml_stage_c.py in a new publication destination; do not overwrite completed evidence.

Source snapshots retain exact A/B execution bytes and remain required scientific evidence. The inventory JSON records group/file/link counts, raw growth, retained-publication sizes and empty active spill directories. Cleanup remains a future separately approved task.
