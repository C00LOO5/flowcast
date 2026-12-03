# Phase05 independent review

**Reviewed revision:** b011d9f994ebfed2ac89dcbac1e8b9b648541680, development/phase-05.
**Review date:** 2026-12-03. **Owner-accepted verdict:** “Accept with targeted remediation.”
**Reported findings:** one Medium (M1), four Low (L1–L4). No additional audit was commissioned.
This record transcribes the owner-supplied verdict/findings and the retained independent
outputs. A separate prose review transcript was not present in the supplied directory;
this document does not invent review conversation, reviewer identity or additional findings.

## Scope and evidence

Independent evidence is from data/tmp/m0510-review-20261203, retained by byte-identical
copy under ignored data/processed/phase05-independent-review-v1. The47 selected files total
4,115,576 bytes: small review/reproduction scripts, API/numerical/integrity results,
regression/coverage/browser logs, coverage databases and representative actual screenshots.
No fixture directories, duplicate build output, spill trees or scientific publications were
copied. Originals were not removed. retention-manifest.json records every original/retained
path, byte size and SHA-256. Its SHA-256 is
1ef8f6356a75a9bf01a783ee12fea614b356f919049511f5bc1972864881dd03.

Newly executed **by the independent review**, reused here without rerunning its audit:

- Scientific327 tests passed/203.37s/93.08% combined statement+branch coverage;
  combined scientific/backend380 passed/171.81s/93.05%; unchanged90% gate.
- Six isolated synthetic Chromium tests passed/7.1s, actual native Chromium159 screenshots,
  real-artifact HTTP/temporal/availability/provenance checks and limited ML03/B05 A/B parity.
- Protected182 files, catalog300 entries/43 capabilities and30 model bundles checked;
  original freeze/generalization/Phase04 review/ledger anchors retained in integrity.json.
- Independent geography comparison: EPSG2263 to CRS84,263 matched zones, no network grids,
  coordinate tolerance1e-12 degrees. This conversion/comparison was **not rerun** in remediation.
- Reproductions in crossing.py/json, row_limit.py/row-limit.json and
  support_boundary.py/support-and-boundary.json establish the five findings below.

Earlier broad Phase04 benchmark/parity/performance evidence remains historical evidence,
not newly executed by this remediation or a new experimental population. Historical
protected-closure.json also records old retention-inventory discrepancies involving the
accepted exact-lock checkout correction and temporary junction targets. Those broad
inventories are not asserted to be immutable scientific publications; they were not repaired,
deleted or re-audited here. The specific accepted182-file identities remain the protection gate.

## Findings and owner-approved disposition

| Finding | Retained reproduction | Required correction |
|---|---|---|
|M1 Medium: U01 crossing populations|A all finite11,678/385,295 (rate0.030309243566617787); available targets11,593/384,769 (rate0.030129766171391147). API exposed only the latter without population distinction.|Expose both explicitly retained A/B pooled populations, exact counts/rates, distinct support/provenance; inspect validation/aggregation availability without inventing statistics.|
|L1 Low: own-support identity|A h24 native_own B03 has378,194 samples and ML03 has378,720, both originally A-2025:h24:native_own.|Include model identity in own support; preserve shared common support and all values.|
|L2 Low: configured forecast population|row_limit1 returned two requested single-zone B00/B05 points.|Reject oversized point+uncertainty populations before context or inference using existing population-limit error.|
|L3 Low: catalog contract|Unknown query parameters accepted; documented fit/selection cutoffs and retained metric dimensions absent.|Reject unknown parameters; expose verified metadata/dimensions with typed OpenAPI/frontend bindings.|
|L4 Low: mixed replay boundary|B origin2026-03-31T12:00Z API returns h1/h3/h6 and boundary_excluded h24; UI bounded mixed request by h24 and blocked submission.|Allow a mixed request if at least one requested horizon is eligible; render explicit gaps; retain single-horizon/computed eligibility.|

The owner authorized one bounded correction/verification pass, local commits, push and a
PR to main for hosted Windows/Ubuntu CI. No scientific estimator/features/dependencies,
training, calibration, evaluation methodology, accepted artifacts, redesign, bundle/replay
optimization, cleanup, second independent review or Phase06 work is authorized.

## Limitations and remaining gates

Independent browser evidence is Windows Chromium, not every platform/device or a full
assistive-technology audit. Local review does not establish hosted CI. Small sampled HTTP
parity checks do not replace the accepted broader Phase04 evidence. Review scripts reference
the checkout and original temporary paths; retain their exact provenance and run from this
checkout with the accepted local artifact/environment setup if reproducing a specific finding.
Do not rerun unrestricted audit scripts as a routine remediation command.

[Targeted remediation report024](024-phase05-targeted-remediation.md) records new implementation
and checks separately. M05.10 remains pending hosted CI and formal owner acceptance.
Do not merge, close Phase05, clean storage or begin Phase06 without further authorization.
