# Phase05 formal acceptance

**Owner decision:** Phase05 and M05.1–M05.10 formally accepted,2026-12-03.
**M05.10:** accepted and complete. **Administrative status at acceptance commit:** pending
regular PR5 merge, successful exact-head/merged-main CI and verified storage closure.
No additional comprehensive review, scientific experiment or Phase06 work is authorized.
The final administrative record will be appended only after those checks finish.

## Accepted scope and architecture

Checkpoint A (M05.1) established product/application/API specifications and ADRs020–023.
Checkpoint B (M05.2–M05.5) delivered isolated backend dependencies, exact-lock portability,
verified artifact lifecycle, bounded DuckDB/Parquet historical access, official geography,
forecast/replay/evaluation/provenance services and FastAPI/Pydantic/Uvicorn endpoints.
Checkpoint C (M05.6–M05.9) delivered React/TypeScript/Vite, MapLibre and ECharts views,
typed native-fetch integration, browser verification and native same-origin deployment.
The bounded readability/model-label/color/issuance refinement is accepted with C.

Supported views: Explore, Forecast and Replay, Evidence and Provenance. Historical
observations cover canonical2025 and Q1-2026; replay uses retained validation/A/B evidence,
while explicit submitted inference computes from frozen original/full-2025 models. B00–B06,
ML01 Ridge, ML02 LightGBM L1 and primary ML03 LightGBM Poisson support h1/h3/h6/h24;
U01 remains independent h1 quantiles. F04 and preselected comparator B05 remain frozen.
263 mapped zones include Newark;264/265 are excluded. Target is unreconciled recorded
fulfilled Yellow Taxi pickups, not latent demand or live operational observations.

Accepted safeguards: completed origin hour, issuance=o+1 elapsed UTC hour, h target=o+h,
UTC authority/New York labels with offsets, causal672-position ML context including
all-zone F04 aggregates for single-zone output, frozen transformations/versions, missing
observations distinct from zero, explicit prediction/gap/fallback/clipping/native/final
states. Future actuals are separately retrieved retrospective comparisons, never features.
Original/full-2025 serving gates and DST availability semantics remain unchanged.
U01 nominal80% intervals are uncalibrated separate estimators, need not contain ML03,
and are never summed into citywide intervals. Validation remains research diagnostics.

One loopback ASGI worker serves compiled UI and API; CPU-first, bounded admission/cache/
query/temp policies. Separate scientific/backend/frontend/geographical locks and editable
local FlowCast package remain. No database server, Redis, distributed queues, containers,
authentication service, paid maps, cloud deployment or streaming infrastructure.
Node is needed for development/build, not compiled runtime. Local artifact import verifies
accepted identities; no automatic training/publication regeneration fallback. External
model/geographical/scientific artifact redistribution remains unauthorized; project MIT
licensing does not establish geographical redistribution rights. See the [operator guide](../../apps/backend/README.md).

## Independent review and accepted remediation

[Review023](023-phase05-independent-review.md) records independent review of
b011d9f994ebfed2ac89dcbac1e8b9b648541680, owner-accepted verdict “Accept with targeted
remediation,” one Medium/four Low findings, scope, limitations and retained source evidence.
The independent review was completed once; no replacement comprehensive review occurred.
[Remediation024](024-phase05-targeted-remediation.md) records the bounded corrections:

| Finding | Accepted disposition |
|---|---|
|M1 U01 populations|Both retained A/B pooled crossing populations labelled with exact counts/rates, distinct support IDs and verified sources; unsupported validation/group/macro sufficient statistics not invented.|
|L1 own supports|Model identity included; A h24 native_own B03=378,194 and ML03=378,720 samples remain distinct and metric values unchanged.|
|L2 forecast limit|Configured response population checked before context/model work; point and optional interval rows counted, exact-limit successes and oversized rejections verified.|
|L3 catalog|Unknown parameters rejected; typed fitting/selection metadata and retained evaluation dimensions sourced from verified artifacts.|
|L4 mixed replay|Eligible h1/h3/h6 retained at B2026-03-31T12:00Z, h24 explicitly boundary_excluded; single-horizon/computed gates and selected issuance retained.|

Accepted A crossing values: all finite **11,678/385,295**, ratio
**0.030309243566617787** (approximately3.030924%); available targets **11,593/384,769**,
ratio **0.030129766171391147** (approximately3.012977%). B has18,018/567,817 for each,
ratio0.03173205451756464, with distinct identities despite numerical coincidence.
A population JSON: provenance A-2025-1b2614be1e30, SHA-256
d87cc95b8fdb0ff84fa914b7cea5ee3abe9fe5fd4e9e30f34b36cb14c664cdb5.
A metric Parquet: provenance A-2025-6709f2999236, SHA-256
d4a7332f5b5af2b1fe6ca04b9d164413bbfbf84542b7a6e2387a4708fbb9fbe4.
No scientific metric/publication was recalculated or replaced.

## Verification provenance

Historical accepted evidence: backend report021, frontend/integration report022,
independent review023 and remediation024. Local final gates:327 scientific tests,
387 combined tests/92.82% statement+branch coverage (unchanged90% minimum),24 frontend
unit tests, eight browser tests, strict types/build/format/Ruff/lock/contract/link checks.
Actual retained-artifact browser workflows at desktop/narrow sizes were visually inspected;
no external product-runtime requests or browser errors were observed. Limited serving
samples are not full benchmark reruns; earlier broad parity/performance evidence is reused.

Initial PR5 run47176358927 at2208d76 passed both Python suites on both platforms but
Windows Prettier failed due CRLF frontend checkout. The scoped correction at1a1dc58
adds /apps/frontend/** text=auto eol=lf, preserving /uv.lock -text. No formatter rule,
coverage gate, dependency or scientific behavior was weakened.

Owner-accepted run [47178090836](https://github.com/C00LOO5/flowcast/actions/runs/47178090836)
at1a1dc5897bf2133d15d7fb55c57f9ee339fd4dd4 succeeded:
Windows387 combined tests/93.11%; Ubuntu387/92.52% and eight browser tests. Native hosted
synthetic regression is distinguished from retained-artifact operation verified locally.
The new acceptance documentation commit must receive its own exact-head PR CI and merged
main CI; these are not substituted by the historical accepted run.

New closure checks are verification-only: current Git/remote/PR/CI state,182 protected
file hashes,300 catalog entries, retained review/remediation manifests and members,
geography and ledger identities. No new fits, recalibration, benchmark populations,
independent geometry reprojection or comprehensive audit. Actual cleanup counts/bytes,
link verification and final state will be recorded after execution.

## Accepted identities and retained evidence

| Anchor | SHA-256 |
|---|---|
|Scientific root lock|7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555|
|Runtime catalog (300 entries/43 capabilities/30 bundles)|b3e68de594df97e0f11117e4546de4ac79910bb4279b654abd9ee2f760228608|
|Freeze configuration|2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217|
|Freeze completion|157210d9de421a89d2bb4616a67b4610f4a21d34bdf06efc94a42205d7a607c4|
|Generalization completion|6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674|
|Phase04 independent review|644682666f74f4fac119910e1f80b69aa8ac07f70876ecde07c9dfcd4b43a02f|
|Phase05 independent retention manifest|1ef8f6356a75a9bf01a783ee12fea614b356f919049511f5bc1972864881dd03|
|Remediation evidence manifest|017b4f8c9eef38ab3ec447a2d72d3ba569ec7f5d32e7f0ac493ee6c3c3c55bcc|
|Official geometry original bytes|f6d711917bb4340f8f644d5366c51665489eb2d426dd1a4a55677721ae5adf17|
|Derived geometry|e04a9fcee14b03e2dd88ee77ab8a7196ef48bfcfd47bce973a01bea2ceec887a|
|Experimental ledger,55/55|293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d|

Original publications, weights, fitted transforms, predictions, evaluation evidence,
source snapshots and reproducibility inputs remain retained. Ignored immutable closure
evidence is at data/processed/phase05-closure-v1; the completion manifest is created only
after merge, CI and retention verification. Review/remediation evidence stays in its
accepted directories; closure operations do not overwrite those accepted manifests.

## Accepted limitations and remaining administration

TD13/15 identity/reference behavior remains; TD17's strict root-lock correction is
preserved and hosted checkout/regression evidence now exists on both platforms. This
does not claim hosted retained-bundle inference where ignored publications were absent.
TD14 (SES parameter generalization), TD16 underlying macro-pinball reporting correction,
TD18/19 tool warnings and TD20/21 replay/bundle performance limitations stay deferred.
Supplementary validation evidence is consumed with source identity; nulls are not zeros.
Earlier measured resources/latency remain historical, not remeasured closure guarantees.
Browser verification is targeted Chromium/keyboard checking, not a full accessibility/
all-browser/device audit. TLC observation timeliness and future generalization are not
established; accepted research results are aggregate, not significance or universal claims.

The owner formally accepts all Phase05 milestones. Administrative closure requires regular
two-parent PR5 merge, branch preservation, successful exact PR/main CI, approved-only
cleanup with unchanged protected files/links and readiness, then final clean synchronized
main and immutable completion record. Any post-merge tracked cleanup documentation must
use a follow-up PR and existing CI gates. No Phase06 onboarding or implementation starts.


## Administrative closure verification — 2026-12-03

Acceptance documentation commit0cbefc00fefafe6918b9a810e3758f662cec0d6f received successful
Windows/Ubuntu run47181810124. PR5 was regularly merged at
07e2def560c6dddb82eb3bf8737a39c510183815, exactly two parents:
69d0bc205f6e36c104905e305be6d16610986124 and0cbefc00fefafe6918b9a810e3758f662cec0d6f.
The development branch is preserved locally/remotely. Merged-main run47182839435 passed
both platforms. These are newly verified closure checks, not substitutes for the older
accepted implementation evidence.

Owner-authorized retention reconciliation considered only62 roots explicitly listed in
the current C/M05.10 inventory.42 verified disposable roots were removed;20 roots containing
nested Git metadata or supporting retained links were conservatively retained. No repository
Git internal/temporary object, environment, scientific/model/geographical publication,
accepted review/remediation evidence or unclassified root was removed.42 roots had verified
ownership and8,058 candidate records. Deletion enumerated no reparse target; links were
unlinked directly. Source documentation for the native non-recursive deletion primitive:
https://learn.microsoft.com/en-us/dotnet/api/system.io.directory.delete.

Removed logical bytes: **56,429,500**. Workspace before **8,084,320,211** and after
**8,027,907,535** logical bytes, at recorded cleanup measurement points. The net workspace
decrease56,412,676 is16,824 bytes less than gross removal because retained closure evidence
was added during cleanup. Later documentation/CI/closure records add further bytes. These
are logical sizes; physical allocation/reclaimed disk blocks were not measured.

Post-cleanup:2,283 protected accepted-data/source/lock/review files hash-match,1,718 retained
link targets match, six dependency environment roots retain identities/counts/logical sizes,
all42 removed roots are absent and all20 skipped roots remain. Installed dependency files
were not exhaustively rehashed; they are outside every deletion root, and their size/count/
identity/link records are preserved. Accepted182-file/300-entry identities are covered by
the separate exact checks. Lightweight existing application verification reports ready with
all43 capabilities. No benchmark or new scientific fit was used for cleanup verification.

The first broad inventory attempt was interrupted before deletion; hashing was narrowed to
accepted data/evidence and tracked source/locks, with efficient metadata records for preserved
environments. No incomplete baseline authorized deletion. Exact before/after inventories,
file hashes, link text, ownership/process/containment checks, deletion script/results and
readiness are retained under data/processed/phase05-closure-v1. Reports/scripts of the
accepted independent review/remediation were not overwritten. Original Git garbage remains
explicitly outside cleanup authorization. Known deferred debt/limitations remain unchanged.

Phase05/M05.1–M05.10 are **formally accepted and administratively verified closed** after the
required product merge, merged-main CI and retention checks. This small follow-up documentation
PR records the observed outcomes and must pass unchanged hosted gates before its regular
merge; the final main revision must also pass hosted CI. The immutable completion-manifest.json
is written only after that final verification and records all exact commits/runs/hashes.
No Phase06 onboarding or implementation has started. Stop after final closure synchronization.
