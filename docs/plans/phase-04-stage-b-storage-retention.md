# Phase 04 Stage B storage retention checkpoint

**Date:** 2026-12-02. **Status:** Inventory and proposal only; no deletion authorized or performed.

Measured logical regular-file sizes without following symbolic links or junctions, after experimental/test jobs and model validation finished. This checkpoint precedes inventory/report/Git growth. Detailed evidence: data/tmp/phase04-stage-b/storage-inventory.json. Physical recovered disk space is not claimed.

Workspace: **4538414710 bytes**; new Stage B publication: **705571518 bytes**; active Stage B spill: **0 bytes**. New retained derived output remains below 5 GiB. No new raw acquisition occurred.

## Retained scientific evidence and reproducibility inputs

Retain all attempted/completed fit records, immutable results, predictions, support, model bundles, selection tables, ledger snapshots, transforms, reference summaries/scales, uncertainty/importance samples, freeze and provenance. Retain the three local milestone commits, source/tests, named coverage databases and test logs, protected-artifact integrity report, dependencies/lockfiles, all Stage A artifacts and all Phase 02/03 evidence. Shared feature caches are reproducibility inputs, not duplicated full-year copies per estimator. The15 freeze-referenced models are directly reusable in Experiment A; Experiment B requires separately authorized fixed full-2025 refits, not reuse as if already refitted.

| Stage B path under data/processed/phase04-stage-b-v1 | Bytes |
|---|---:|
| `ablation-selection-v1` | 1811 |
| `development-selection-v1` | 127769 |
| `experiment-freeze-v1` | 362371 |
| `features` | 259599951 |
| `final-validation-v1` | 2030511 |
| `fit-ledger.json` | 287651 |
| `fits` | 392001318 |
| `interpretability-validation-v1` | 85477 |
| `references` | 27384593 |
| `scheduler-pauses` | 140 |
| `uncertainty-validation-v1` | 23689926 |

## Exact proposed disposable roots

These are synthetic/corruption test fixtures and pytest caches, not canonical-data fits. Keep named coverage, test logs and source tests as reproducibility evidence. Regeneration uses the corresponding pytest selection/full suite with a fresh workspace --basetemp/cache_dir; no experimental model retraining is required. Approval of exact paths plus fresh idle/path/link checks is required before any deletion.

| Exact candidate path | Bytes |
|---|---:|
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

New candidates total **30144639 bytes**; estimated net savings is the same logical byte count, assuming named evidence outside these roots is retained. The earlier **209874025-byte** Stage A candidate list remains untouched and requires separate exact approval; see [Stage A inventory](phase-04-stage-a-storage-retention.md). Combined gross proposals are **240018664 bytes**, not recovered space. Actual recovered space **0 bytes**.

## Retention and regeneration boundaries

The inventory JSON contains group/file/link counts and exact candidate regeneration commands. Development/ablation/point/quantile workers are reproducible through scripts/run_ml_stage_b.py and retained task/selection contracts; running new or repeated canonical fits still requires the fit ledger and owner-approved remaining allocation, and current completed entries are not automatically retried. Feature caches can be reconstructed from explicit canonical partition hashes using stage_b.cached_features, without changing original publications. Final validation/freeze publication functions require fresh destinations and are not overwrite/retraining commands. Preserve existing immutable publications rather than regenerating accepted evidence merely to recover space.
