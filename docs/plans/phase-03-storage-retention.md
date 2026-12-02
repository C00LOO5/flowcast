# Phase 03 storage retention checkpoint

**Status:** Original 32-path scope approved and completed on 2026-12-02. All 32 listed roots were removed; none were skipped. The inventory/proposal below is preserved as the approval record. No additional cleanup, Git garbage removal or branch deletion was performed.

Logical regular-file lengths were measured without following symbolic links/junctions. This checkpoint precedes the final documentation/commit; it is not physical free-space measurement. External caches are outside scope.

Workspace: **3,717,550,636 bytes**, 24,340 regular files; skipped 829 links/junctions.

| Major group | Bytes |
|---|---:|
| `.git` | 1,917,584,679 |
| `.github` | 947 |
| `.venv` | 522,200,332 |
| `data` | 1,276,395,141 |
| `docs` | 246,407 |
| `notebooks` | 279,917 |
| `root files` | 516,751 |
| `scripts` | 53,529 |
| `src` | 178,317 |
| `tests` | 94,616 |

## Retain

Preserve raw/reference data, the full canonical Phase 02 publication, retained Phase 02 evidence, environment/lockfiles, source/tests, all historical reports/ADRs/logs and Git history. The canonical manifest digest still matches the onboarding checkpoint. Keep the final named coverage database and earlier named milestone coverage records, bounded resource JSON, successful verification JSON and this inventory JSON under data/tmp.

| Required Phase 03 evidence directory | Bytes | Reason |
|---|---:|---|
| `E:/github_projects/flowcast/data/processed/phase03-final-analysis-v1` | 119,178 | Actual-result figures and source publication digests. |
| `E:/github_projects/flowcast/data/processed/phase03-sensitivity-validation-v1` | 37,902,238 | Paired validation sensitivity and original execution/input provenance. |
| `E:/github_projects/flowcast/data/processed/phase03-test-v1` | 250,757,295 | Complete held-out prediction/evaluation publication and manifest required by Phase 04. |
| `E:/github_projects/flowcast/data/processed/phase03-validation-v1` | 20,281,732 | Original selection configuration, candidate/validation metrics, execution hashes and plot; required for frozen-config validation. |

## Proposed removable test/cache paths

These are obsolete synthetic regression/corruption fixtures and caches, not canonical inputs or accepted predictions. Source/tests, historical measured results, named coverage and research evidence remain retained. **Owner approval of the exact paths is required before any removal.** Recheck idle jobs, resolve targets inside the workspace and handle links without following them before cleanup.

| Exact candidate path | Bytes |
|---|---:|
| `E:/github_projects/flowcast/data/tmp/m0310-cache-full` | 22,943 |
| `E:/github_projects/flowcast/data/tmp/m0310-full-01` | 6,991,376 |
| `E:/github_projects/flowcast/data/tmp/m032-cache-01` | 2,309 |
| `E:/github_projects/flowcast/data/tmp/m032-cache-02` | 21,017 |
| `E:/github_projects/flowcast/data/tmp/m032-full-02` | 3,952,721 |
| `E:/github_projects/flowcast/data/tmp/m032-target-01` | 724,627 |
| `E:/github_projects/flowcast/data/tmp/m033-cache-01` | 2,583 |
| `E:/github_projects/flowcast/data/tmp/m033-cache-02` | 21,273 |
| `E:/github_projects/flowcast/data/tmp/m033-cache-03` | 789 |
| `E:/github_projects/flowcast/data/tmp/m033-full-02` | 3,952,727 |
| `E:/github_projects/flowcast/data/tmp/m033-target-01` | 724,627 |
| `E:/github_projects/flowcast/data/tmp/m034-cache-01` | 776 |
| `E:/github_projects/flowcast/data/tmp/m034-cache-full` | 21,516 |
| `E:/github_projects/flowcast/data/tmp/m034-full-01` | 3,952,731 |
| `E:/github_projects/flowcast/data/tmp/m035-cache-01` | 716 |
| `E:/github_projects/flowcast/data/tmp/m035-cache-full` | 21,768 |
| `E:/github_projects/flowcast/data/tmp/m035-full-01` | 3,952,737 |
| `E:/github_projects/flowcast/data/tmp/m036-cache-01` | 724 |
| `E:/github_projects/flowcast/data/tmp/m036-cache-full` | 21,959 |
| `E:/github_projects/flowcast/data/tmp/m036-full-01` | 3,952,737 |
| `E:/github_projects/flowcast/data/tmp/m037-cache-01` | 618 |
| `E:/github_projects/flowcast/data/tmp/m037-cache-full` | 22,044 |
| `E:/github_projects/flowcast/data/tmp/m037-full-01` | 4,003,695 |
| `E:/github_projects/flowcast/data/tmp/m037-target-01` | 50,967 |
| `E:/github_projects/flowcast/data/tmp/m038-cache-01` | 629 |
| `E:/github_projects/flowcast/data/tmp/m038-cache-full` | 22,140 |
| `E:/github_projects/flowcast/data/tmp/m038-full-01` | 4,003,712 |
| `E:/github_projects/flowcast/data/tmp/m039-cache-01` | 1,229 |
| `E:/github_projects/flowcast/data/tmp/m039-cache-full` | 22,836 |
| `E:/github_projects/flowcast/data/tmp/m039-full-01` | 6,991,260 |
| `E:/github_projects/flowcast/data/tmp/m039-target-01` | 2,987,554 |
| `E:/github_projects/flowcast/data/tmp/uv-cache` | 2,467 |

Estimated net logical savings: **46,451,807 bytes**; no evidence copy is required for these fixture/cache candidates. No space was recovered during this task.

Regenerate fixtures/caches with `.venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/phase03-regenerated-<unique> -o cache_dir=data/tmp/phase03-cache-<unique> --cov`, directing COVERAGE_FILE to a new ignored path. The small uv resolver cache can be recreated by `uv lock --check --offline --cache-dir data/tmp/uv-cache` when existing lock metadata suffices. Actual future fixture sizes/timings are not promised.

Do not rerun forecasts merely to restore storage. Original selected configuration and measured run metadata cannot be regenerated byte-for-byte; retain them. If a new benchmark is scientifically necessary, use the preserved frozen configuration with `forecast --configuration data/processed/phase03-validation-v1/frozen-configuration.json --destination data/processed/<fresh-run>`, then verify it with `scripts/verify_forecasting.py`. Report that execution separately.

Deferred Phase 02 Git garbage remains a separate approval item; no Git cleanup, history rewrite, pruning or deletion was performed. The ignored inventory JSON retains exact checkpoint values.

## Approved execution results: 2026-12-02

Owner approval covered only the 32 exact candidate paths in the table above. Each was still present with the originally measured bytes; all 32 were removed. The table therefore records the actual removed paths and payload sizes as well as the original proposal. No additional root was selected.

| Measurement | Logical bytes |
|---|---:|
| Workspace before cleanup | 3,724,856,751 |
| Workspace after cleanup and retained execution record | 3,678,457,752 |
| Gross approved payload removed | 46,451,807 |
| New retained execution record | 52,808 |
| Net recovered logical storage | 46,398,999 |

These are regular-file lengths without reparse traversal, before later documentation/CI evidence/Git growth; physical free-space change was not measured. Approved payload comprised 4,282 regular files. Child links were removed as links, without following targets; before/after skipped-link counts were 915/165. The protected metadata fingerprint matched for 20,672 files; all 258 retained raw/reference/canonical/Phase 03 SHA-256 values matched before and after. No forecast or preprocessing computation was rerun.

Activity checks rejected unrelated active Python/pytest/uv/Ruff/Jupyter/ipykernel/DuckDB/Git jobs, recognized only the cleanup helper and its verified .venv launcher, and read-opened each candidate regular file exclusively. Checks were repeated before deletion. All approved roots resolved inside data/tmp with linked ancestors rejected. A saved PowerShell helper was refused before any inspection/deletion; the existing .venv Python performed safe native filesystem operations instead, without changing execution policy.

Keep `data/tmp/phase03-final-closure-evidence/cleanup-execution.json` (exact removed paths/sizes, retained hashes, before/after inventories and safety evidence), `inspection.json`, original named coverage/resource/verification records and independent-review outputs. The reviewed fixture/coverage paths beginning phase03-independent-review were outside the approved 32 roots and remain retained. Canonical and all four Phase 03 publications, frozen configuration, provenance, source/tests, environments and Git history remain intact. Deferred Phase 02 Git garbage and every development branch remain untouched. See [formal acceptance](../research/013-phase03-formal-acceptance.md).
