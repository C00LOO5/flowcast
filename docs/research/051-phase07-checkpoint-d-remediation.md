# Phase 07 Checkpoint D independent review disposition and targeted remediation

**Recorded:** 2026-12-10. **Owner decision:** Accept Recommendation B (accept
after narrowly scoped material remediation of H1, L1, and immediate L2) and
proceed through formal M07.10 acceptance, regression/hosted CI, merge into
`main`, conservative storage cleanup, and final closure evidence under scope
freeze. Zero new native solver invocations, zero training changes, and zero
methodology or UI redesigns were performed.

## Preserved Checkpoint C evidence boundary

Before edits on `development/phase-07`, the authoritative baseline verified:
- `data/processed/phase07c-completion-v1/completion-manifest.json`: 280 members,
  SHA-256 `490b9b7ad7a25adc101d7ff4aae0f004c0f63e40abf45eb68f6d5bcd163d7910`.
- `data/processed/phase04-stage-b-v1/fit-ledger.json` and
  `data/processed/phase04-stage-c-v1/refitted-models-v1/fit-ledger.json`:
  55/55 ledger, SHA-256
  `293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
- Completed publication outputs remain untouched under
  `data/processed/phase07-final-v4/`.

## Finding remediation

| Finding | Defect summary | Applied correction | Verification |
|---|---|---|---|
| H1 (High) | `Decisions.publications` pointed final groups (`D00`–`D07`, `S01`, `H01`) to incomplete `data/processed/phase07-final-v1/` instead of completed `data/processed/phase07-final-v4/` | Updated `apps/backend/src/flowcast_app/decision_service.py` default final publication directory to `phase07-final-v4/`; added regression test `test_default_final_publications_resolve_phase07_final_v4_and_handle_incomplete` in `apps/backend/tests/test_decision_api.py` | Unit regression test passes; live `TestClient` loopback check returns HTTP 200 for all 12 experiments and 1h result slices; headless Chromium loads `/decisions` and renders `final-D00` (270 rows), `final-D01` (268 rows), and `final-H01` (264 rows) with zero console/page errors |
| L1 (Low) | [Report050](050-phase07-checkpoint-c-completion.md) identified the single witnessed numerical infeasibility as `D00 P08 2026-02-08T05Z` | Verified `day-20260315-00` `P08 2026-03-15T04:00:00+00:00` (`d041769f...`) is the sole status-2 case in retained `D00/independent-metrics/`; corrected [report050](050-phase07-checkpoint-c-completion.md) to `D00 P08 2026-03-15T04:00:00Z` without modifying any sealed manifest | Retained evidence scan and documentation check |
| L2 (Low) | Active docs contained stale `blocked by TD25` / incomplete M07.9 summaries and lacked explicit `/decisions` usage guidance | Updated [README](../../README.md), [backend guide](../../apps/backend/README.md), [roadmap](../roadmap.md), [Phase 07 plan](../plans/phase-07.md), [development log](../development-log.md), and [technical debt](../technical-debt.md); broader reproduction packaging remains deferred to bounded Phase 08 | Link, arithmetic, and documentation consistency checks |

## Real API and Decision Allocation dashboard verification

All 12 default publications resolve cleanly from retained artifacts through the
loopback backend (`127.0.0.1:8000`) with HTTP 200 on both
`/api/v1/decisions/experiments` and `/api/v1/decisions/experiments/{id}/results`
(`1h` window at `target_start_utc`):

| Experiment ID | Source path | Scenario | Completed | Physical decisions |
|---|---|---|---:|---:|
| `development` | `phase07b-verification-v1/development/` | `D00` | `true` | 1,176 |
| `dst-control` | `phase07b-verification-v1/dst/` | `D00` | `true` | 175 |
| `final-D00` | `phase07-final-v4/D00/` | `D00` | `true` | 15,113 |
| `final-D01` | `phase07-final-v4/D01/` | `D01` | `true` | 2,515 |
| `final-D02` | `phase07-final-v4/D02/` | `D02` | `true` | 2,515 |
| `final-D03` | `phase07-final-v4/D03/` | `D03` | `true` | 2,515 |
| `final-D04` | `phase07-final-v4/D04/` | `D04` | `true` | 2,515 |
| `final-D05` | `phase07-final-v4/D05/` | `D05` | `true` | 2,515 |
| `final-D06` | `phase07-final-v4/D06/` | `D06` | `true` | 2,515 |
| `final-D07` | `phase07-final-v4/D07/` | `D07` | `true` | 2,515 |
| `final-S01` | `phase07-final-v4/S01/` | `D00` | `true` | 503 |
| `final-H01` | `phase07-final-v4/H01/` | `D00` | `true` | 2,159 |

Real Chromium verification of `/decisions` confirmed all 12 entries in the
`Completed decision experiment` selector and interactive loading of `final-D00`
(270 table rows), `final-D01` (268 table rows), and `final-H01` (264 table rows)
with zero `pageerror` or `console.error` events and peak native RSS `358,846,464`
bytes (`6.15s` server lifetime).

## Scope-preserved limitations

No mathematical claims or reference dispositions changed from Checkpoint C: `12`
numerical-artifact-inconclusive cases, `1` witnessed numerical infeasibility
(`D00 day-20260315-00 P08 2026-03-15T04:00:00Z`), `156` historical qualified
secondaries, `2,044` non-reference-checked `H01` epochs, and TD23 shared-host
memory pressure remain documented non-blocking limitations.

## Local full-gate regression prior to pull request

- Scientific suite (`.venv`): `451 passed` in `135.59s`, `93.52%` branch coverage (`>= 90%`).
- Backend suite (`apps/backend/.venv`): `257 passed` in `92.17s`.
- Combined scientific and backend coverage run: `708 passed` in `265.96s`, `92.52%` combined branch coverage (`>= 90%`).
- Ruff lint and formatting: clean across `350` Python files.
- OpenAPI contract export and offline `uv` lock checks (`124` root / `51` backend packages): clean.
- Frontend gates (Node `24.23.0`): Prettier clean, `37` Vitest tests passed, `tsc --noEmit` and Vite production build passed, `14` Playwright browser tests passed (`26.0s`).
- Documentation verification: `115` Markdown files, `658` relative links, zero broken links, all `27` arithmetic/scope/whitespace checks passed.

Hosted Windows/Ubuntu CI, PR integration into `main`, conservative cleanup, and
the formal Phase 07 closure record follow next.
