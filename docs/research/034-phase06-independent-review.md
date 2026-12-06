# Phase 06 independent review record

**Record date:** 2026-12-06. Original review sealed2026-12-05T21:41:36Z. **Original source:** clean `development/phase-06` at
`10a05e4d582167ad4b40ff53f9caea7f1ce164d9`. **Verdict: C — Reject pending material
correction.** The owner accepts this verdict. Phase 06 is not formally accepted.
This document summarizes the retained review; it is not another independent review.

## Immutable review evidence

Original full report: `data/processed/phase06-independent-review-v1/review.md`.
Original manifest: `data/processed/phase06-independent-review-v1/review-manifest.json`,
SHA-256 `6a0298e4c71c8dc6804f1bca8025d15d91663f6148705c8d412952fdf0e41fa5`,
133 members. All members matched exact bytes at remediation preflight. Original report,
fixtures, scripts, calculations, logs and screenshots remain unchanged.
Checkpoint C manifest SHA-256
`4ede19cd777220182026389f163f45be99042671037af4e189791a9946b43a5c`, 318 exact members
at preflight; Checkpoint B had 71 exact members. Main/local origin remain
`c308c9ae96b6d624566b572e012d2fb8aaa4bc21`.

## Mandatory findings

| ID | Severity | Independent reproduction and impact |
|---|---|---|
| H1 | High | Exit73 between evidence commit and alert observation leaves evidence without its breach. Same-window retry skips it; the second consecutive high remains Pending/severity1 instead of Open/severity2. |
| M1 | Medium | A stale start of A returns409 but reserves A. Valid B then returns409 active_run_conflict before any worker starts. |
| M2 | Medium | Same suppression ID/body succeeds initially but fails after simulated expiry, despite its committed result. |
| M3 | Medium | One controlled503 stops status polling. Manual refresh reads status but does not restore scheduled polling. |
| M4 | Medium | Revision-publication order produces six backward finite chart segments for each model on real R02 data. |
| L1 | Low | Roadmap and leading specification status sections still describe old partial R02 checkpoints as current. |

No critical finding was established. H1 and M1–M4 block acceptance. L1 is nonblocking
but is included in this authorized remediation. The findings do not invalidate sampled
frozen inference, independently checked metrics or the specifically executed thirteen
fault interventions. Their scope is operational recovery, controls and presentation.

Primary reproduction files: `repro_monitor.py`, `repro_stale_control.py`,
`repro_suppression.py`, adjacent `repro-*.log`, `browser-poll-results.json`,
`chart-order.json`, `operations-R02-monitoring-390.png`. Original polling observations
were two reads before manual refresh and four afterwards, with no scheduled reads in
each subsequent11s interval. Read-only browser harnesses served accepted databases
through immutable readers and an in-memory index; no simulation or training was rerun.

## Independent numerical and scientific verification

The review reconstructed all332 protected identities with zero differences, exact
dependency locks and 131-,308-,332-origin R02 raw prefixes. The ledger stayed55/55,
SHA-256 `293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
All1420 R02 and312 revised-case publication hashes matched. Independent frozen inference
reproduced7101 rows with maximum absolute difference0:2893 ML03,2893 B05,1315 U01.
The five sampled issuances cover R02, delayed F02, outage F03, recovered F06c and R04 DST.
The declared tolerance was1e-8 absolute plus1e-9 relative. F02 excluded63 then-unavailable
zone-hours in the sampled snapshot; F03/R04 retained526 unavailable entries. Source and
delivery cutoffs, snapshot digests, availability masks and both NY fall-back folds were
examined without changing accepted inputs.

Across E9/E15,86 independently calculated metric/weighted-monitoring comparisons met
1e-12 tolerance. Fixed-bin base-2 JS and equal mass among common zone/calendar/bin cells
matched retained distances and support. Reference activation was Jan1 05Z for full-2025
features and Feb2 05Z for January prediction/error/U01. Reference identity:
`ff5fc5d416dd381bb0b79bd3138a6900124ce7e78c17e27fb6de6f1d0103309d`.

| Window | Status | ML03h1 MAE | B05h1 MAE | U01 coverage | U01 width | Lag-0 feature JS | ML03 prediction JS |
|---|---|---:|---:|---:|---:|---:|---:|
| E9 | Final at C16 |3.219617298802|4.256802259484|0.863955277929|12.398095439655|0.650074299371|0.735663451855|
| E15 | Provisional |3.369235457403|4.275965771379|0.857550244432|12.276722867003|0.652947004113|0.736663132837|

Both h1 windows contain44184 paired zone-hours; weighted reference coverage
0.855634392540. F03 crossing populations remain distinct:133/2630 available-target and
210/3156 all-finite. F09c has6 eligible late associations and3 beyond-deadline unscored,
with all3 late events excluded from history. F08 retains23 completed jobs,1 failed job,
263 typed failures and15517 unaffected rows exact to C12. The thirteen case comparisons
support their declared engineering properties, not untested interruption boundaries.

## Revised experiment and resource interpretation

The amendment was committed prospectively at `bd8b443`, before implementation/execution.
No evidence of result-dependent selection, fitting or threshold/reference tuning was
found. Original R02 remains parked Paused355/672 at C16 (February16 00Z/phase3),
840285 records,1420 hashes,824505 matched outcomes and15780 pending. E9 alone is final
among E9–15. Remaining317 original origins, full-prefix drain and original seven-day
matrix remain deferred. The bounded derived publication is complete within its scope.

Retained observations independently recovered worker peak RSS1622085632 bytes, minimum
two-second available memory3577339904 and sampled WAL359132192; terminal WAL/spill0.
Logical Phase06 storage10568438001 bytes matched a quiescent recount. These samples
cannot rule out unsampled extrema or identify a cause of shared memory pressure.
F08's desktop interruption leaves censored telemetry. TD22's approved refinement and
resource envelope remain; TD23 remains residual shared-headroom debt.

## Historical independent verification gates

| Gate | Review result |
|---|---|
| Scientific |327 passed;93.08% combined coverage|
| Combined |547 passed;92.025226% combined,93.890590% statements,85.979292% branches|
| Operational |160 passed,60 deselected|
| Frontend |27 unit/runtime tests; strictTypeScript/format/build passed|
| Browser |10 passed; genuine retained R02/F08 captures at1440×900 and390×844,100% zoom|
| Other |Ruff, OpenAPI/runtime, locks, whitespace passed;170 relative file links valid|

The unchanged90% combined gate passed. Known TestClient/httpx deprecation and frontend
bundle-size observations remain separate debt. Initial sandbox socket-pair/browser
locator failures and their corrected native executions were retained, not omitted.
Review elapsed about22min; native frozen-inference sample peak381440000 bytes and
minimum available6389395456, per its retained200ms sampling evidence. These are review
measurements, distinct from historical experiment telemetry and new remediation gates.

## Limitations and next boundary

No live ingestion, fresh independent forecasting performance, exactly-once computation,
production readiness, general detector effectiveness, calibrated false-positive rate,
original month completion or permanent memory fix is established. Seven overlapping
daily windows are correlated. Synthetic M01–M04 evidence remains separately classified.
Full matrix reruns, complete reference rebuild, inference over every row and hosted CI
were outside the review. The review performed no remediation or commit.

The owner authorizes only targeted remediation and applicable fresh verification now.
See [report035](035-phase06-targeted-remediation.md). Preserve this original verdict;
subsequent focused independent verification must assess the corrections before formal
acceptance. No Phase06 closure or Phase07 work is authorized.
