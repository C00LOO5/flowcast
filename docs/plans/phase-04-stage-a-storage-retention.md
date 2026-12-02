# Phase 04 Stage A storage retention checkpoint

**Status:** Inventory/proposal only, 2026-12-02. No deletion authorized or performed.

Measured logical regular-file lengths without following symbolic links/junctions. Final test jobs were finished; this precedes final documentation/Git growth. Workspace checkpoint: **3783627290 bytes**. Detailed group/file/link counts are retained in data/tmp/phase04-stage-a/storage-inventory.json. Physical free-space change is not claimed.

## Retain

Preserve raw/reference data, canonical Phase 02 and all Phase 03 publications, environment/lockfiles, source/tests, history, ADRs/reports/logs, named coverage databases, compatibility evidence and the pilot ledger including blocked preflight. Keep January v3 and all three successful pilot directories/models/results/supervisor logs. Native pilot peaks are authoritative; Ridge original supervisor RSS sampled the launcher only. Keep the 372-byte Ridge v1 blocked-preflight record. Keep source/manifest identities and the copied v1/v2 manifests/diagnostic in data/tmp/phase04-stage-a/retention.

| Accepted Stage A output | Bytes |
|---|---:|
| `data/processed/phase04-stage-a-january-v3` | 6932453 |
| `data/processed/phase04-stage-a-ridge-pilot-v2` | 53383 |
| `data/processed/phase04-stage-a-l1-pilot-v1` | 201437 |
| `data/processed/phase04-stage-a-poisson-pilot-v1` | 238714 |

## Exact proposed disposable roots

Owner approval of the exact list is required before deletion. These are superseded January outputs, synthetic/corruption test fixtures and dependency/test caches. Preserve named coverage/results and the copied evidence before removing any evidence-bearing root. Recheck idle jobs, resolved workspace paths and links at execution time.

| Exact candidate path | Bytes |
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

Gross candidates: **209874025 bytes**. Retained evidence copies: **301365 bytes**. Estimated net relative to the pre-copy state: **209572660 bytes**. Actual recovered space: **0 bytes**.

Regenerate synthetic fixtures with `.venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/stage-a-regenerated-<unique> -o cache_dir=data/tmp/stage-a-cache-<unique> --cov`, using a new ignored COVERAGE_FILE. Recreate dependency cache with an authorized `uv sync --locked --cache-dir data/tmp/uv-phase04` when required. Reproduce bounded January features with `.venv/Scripts/python.exe -B scripts/measure_ml_features.py data/processed/<fresh-january-destination>`; runtime/source identity metadata need not match byte-for-byte. Superseded intermediate manifests remain historical evidence, not accepted inputs.

Do not rerun experimental pilots merely to restore storage: all three allocations are consumed, fitted models remain retained and reruns would need authority. No 2026 data or final evaluation regeneration belongs to this retention task. No .git garbage, development branches, accepted datasets or environment is proposed for removal.
