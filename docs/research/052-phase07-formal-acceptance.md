# Phase 07 formal acceptance and administrative closure

**Recorded:** 2026-12-10. **Owner disposition:** Checkpoint D independent
review Recommendation B accepted after targeted remediation (`H1`, `L1`, `L2`);
`M07.1`–`M07.10` and Phase 07 are **formally accepted and closed** under scope
freeze. Primary Phase 07 integration is committed cleanly on `main` via regular
PR #9 merge (`0d38f33`); final administrative manifest attestation in
`data/processed/phase07d-closure-v1/completion-manifest.json` follows closure
documentation CI and `main` synchronization without creating circular commit
hashes. No Phase 08 work starts.

## Milestone and remediation summary

All ten milestones (`M07.1`–`M07.10`) are accepted across the reviewed Checkpoint
C baseline (`23301e79e27ac7f0878940655c2ead01a88bebf1`) and subsequent remediation:
- **H1 (Completed publication paths):** `Decisions.publications` in
  `apps/backend/src/flowcast_app/decision_service.py` updated from
  `data/processed/phase07-final-v1/` to `data/processed/phase07-final-v4/`,
  verified by `test_default_final_publications_resolve_phase07_final_v4_and_handle_incomplete`,
  live loopback API checks across all 12 experiments (`35,380` final physical
  decisions, HTTP 200 on experiments and 1h result slices), and headless
  Chromium UI rendering on `/decisions` (`final-D00`: 270 rows, `final-D01`: 268
  rows, `final-H01`: 264 rows, zero console/page errors).
- **L1 (Witnessed infeasibility record):** Corrected `D00 P08` witnessed
  numerical infeasibility timestamp in
  [report050](050-phase07-checkpoint-c-completion.md) from `2026-02-08T05Z` to
  `2026-03-15T04:00:00Z` (`day-20260315-00`, `d041769f...`) without altering any
  sealed Checkpoint C member.
- **L2 (Immediate documentation):** Updated [README](../../README.md),
  [backend guide](../../apps/backend/README.md), [roadmap](../roadmap.md),
  [Phase 07 plan](../plans/phase-07.md),
  [development log](../development-log.md), and
  [technical debt](../technical-debt.md); broader reproduction packaging remains
  deferred to bounded Phase 08.
- **Hosted-runner test isolation:** Isolated overnight controller tests in
  `tests/decision/test_overnight_execution.py` from gitignored local seals and
  `host.lock` (`055b88f`, skipping only the local P08 JSON inspection when
  ignored artifacts are absent on clean CI) and mocked `shutil.disk_usage` (`40`
  GiB) in `tests/decision/test_resources.py` for GitHub Windows temp drives
  (`eb78d1e`).

## Pull request, regression, and hosted CI identities

- **Development branch preserved:** `development/phase-07` at
  `eb78d1e8d4f32ffc9d4d3edc952a373c0f98a722` (commits `4f3ddcd`, `055b88f`,
  `eb78d1e` atop reviewed `23301e7`).
- **Primary integration PR:**
  [PR #9](https://github.com/C00LOO5/flowcast/pull/9), regularly merged into
  `main` at `0d38f33ca97d93bf6f44f6eaa6bfd5a62cab38a4` (`main` prior head was
  `1fcde7b3f70ad9dff40db1b39d60e884efcc00e8`).

| Verification gate | Scope / head | Result | Coverage |
|---|---|---|---|
| Local implementation pre-PR (`4f3ddcd` / `055b88f`) | Scientific `.venv` (`451`), Backend `.venv` (`257`), Combined (`708`), Vitest (`37`), Playwright (`14`), Ruff, Prettier, OpenAPI, offline locks, docs (`115` files / `658` links) | Passed | `93.52%` sci / `92.52%` comb |
| PR #9 Windows (`48639140574` / `eb78d1e`) | Scientific (`450 passed, 1 skipped`), Combined (`707 passed, 1 skipped`), Vitest (`37`), Ruff, OpenAPI, Prettier, `tsc`/Vite build | Passed | `93.62%` sci / `92.52%` comb |
| PR #9 Ubuntu (`48639140574` / `eb78d1e`) | Scientific (`450`, `1 skipped`), Combined (`707`, `1 skipped`), Vitest (`37`), Playwright (`14`), Ruff, OpenAPI, Prettier, `tsc`/Vite build | Passed | `92.94%` sci / `92.15%` comb |
| Merged-main CI (`48641070315` / `0d38f33`) | Full hosted Windows and Ubuntu matrices (`707 passed, 1 skipped` each; `14` Ubuntu Playwright) | Passed | `92.40%` Win / `92.17%` Ubuntu |

Note: Hosted Playwright runs on Linux only per existing `.github/workflows/ci.yml`
policy; the `1` skipped scientific case on clean checkouts is the gitignored
local P08 JSON identity test (`test_blocked_p08_case_identity_is_the_assessment_record`).

## Preserved scientific summary and resource accounting

All completed Checkpoint C scientific results remain unchanged (`351/351`
partitions across all `10` frozen groups, `35,380` physical policy-epoch
decisions, `9,304,940` zone-hour rows, zero additional solver or training calls):
- **Primary Q1 (`D00`, `2,159` epochs):** Paired `ML03 - B05` exact allocation
  adds `+61,842` served proxies and `+56,841.7 J` realized net utility (`568417/10`).
  Proportional `P03` achieves higher Q1 realized utility than exact allocation
  (`P05`/`P06`) under low adjustment penalty `0.1`: `exact - proportional = -36,357.3 J`
  (`B05`) and `-30,527.1 J` (`ML03`).
- **Sensitivity (`D01`–`D07`, `503` epochs each):** `ML03` exceeds `B05` across
  every nonzero-budget scenario (`D01`–`D03`, `D05`–`D07`). Under reduced
  capacity `D01` with `ML03`, exact allocation serves `15,759` fewer proxies
  than proportional (`-15,759`) while gaining `+2,204.3 J` realized net utility
  (`22043/10`). Under high penalty `D07`, exact beats proportional in utility by
  `+78,945.5 J` (`B05`, `157891/2`) and `+95,212.0 J` (`ML03`, `95212`). Under
  blocked transfers `D04`, all forecast/algorithm pairs yield identical realized
  `0` difference.
- **Quantiles (`S01`, `503` epochs):** `q50` outperforms `q10` (`+12,253` served,
  `+15,321.3 J`) and `q90` (`+23,108` served, `+22,413.3 J`); `q90` trails `q10`
  (`-10,855` served, `-7,092.0 J`).
- **Hindsight & regret (`H01`):** On all `2,159` epochs, noncausal `H01` serves
  `7,087,468` (`64.0822%`, `7,029,455.4 J`), with causal `P03` achieving lowest
  full-support regret (`230,865.6 J`, `2308656/10`) and `2,044` non-reference-checked
  `H01` epochs explicitly disclosed. On the `115` native-verified `H01` epochs,
  `H01` serves `337,369` (`332,511.0 J`), `P03` lowest subset regret `15,402.9 J`.
- **Invocations & runtime:** Cumulative `812` primary MILPs, `819` secondary
  MILPs (`1,631` total MILPs), `96` historical LPs (`0/0` remaining); final
  runtime charge `13,941.07s` (`13941.066957197143s`) within the `18,000s`
  ceiling.
- **620-case reference census:** `451` corrected-protocol verified, `156`
  historical qualified, `12` numerical-artifact inconclusive, `1` witnessed
  numerical infeasibility (`D00 P08 2026-03-15T04:00:00Z`), `0` demonstrated
  genuine counterexamples. Negative findings (zero-penalty/low-penalty exact vs
  proportional disadvantage under `D00`/`D02`/`D03`/`D05`/`D06`, `q90`
  over-conservatism, floating-point reference limits, synthetic scope) are
  preserved without outcome-driven tuning or physical-fleet claims.

## Conservative cleanup and protected verification

Link-safe conservative cleanup after PR #9 merge removed `99` clearly disposable
Phase 07 temp/pytest/cache roots (`11,327` files, `101,508,391` logical bytes,
`1,740` link-only pytest symlinks unlinked) and preserved `6` synthetic `.git`
fixture directories, helper `.py` scripts, all environments, operational
databases, Git history (no GC), and all `data/processed/` directories
byte-identically (`3,024,310,697` bytes across `7,492` files). Pre- and post-cleanup
checks re-verified all `280/280` Checkpoint C members (`490b9b7a...`), all
`264/264` resumption members (`90f79034...`), all `9` Phase 07 manifests,
Phase 06 closure manifest (`452b1a80...`), and the unchanged `55/55` fit ledger
(`293c1177...`).

Phase 07 closes ready for bounded Phase 08 reproduction-guide packaging and
portfolio presentation, retaining the disclosed numerical reference limits,
non-reference-checked `H01` subset, and TD23 host memory pressure as explicit
non-blocking constraints.
