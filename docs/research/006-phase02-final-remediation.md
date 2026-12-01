# Final Phase 02 remediation

## Scope and status

This work addresses only re-audit findings N1–N5 and the agreed acceptance checks. No unrestricted audit or new annual publication was initiated. Phase 02 remains open pending current Windows and Ubuntu CI results and targeted independent verification.

The historical audit and re-audit are preserved and committed. Their working-file SHA-256 digests are 9f900b112dba11e5caf2ff4aa00c9b8eabe2d6671d6d746381ffa6621d6e3cca and 3dc89f406af501e02da53f841e52edba6509c80dad512cac38a15f02bc5f1ed7 respectively.

## Corrections

| Finding | Root cause | Correction and targeted evidence |
|---|---|---|
| N1 | Financial sums ran before pair-size checks, and comparison coerced large residuals to scale two. | Materialize group sizes and perform monetary arithmetic only for pairs. Preserve the existing precision range. Scale zero/one requires exact zero; higher scales compare with 0.01 at the same scale. The 37-digit same-sign pair rejects, the cancelling control accepts, and the 32-row group rejects without summing it. |
| N2 | Git commands inherited the invoking directory and failures escaped. | Resolve Git metadata using the actual code checkout. Record null revision/dirty state if Git is missing or fails. The real CLI succeeds from a bounded scratch directory with absolute paths. Missing-Git and nonzero-Git controls pass. |
| N3 | Verification checked values but omitted parts of the publication contract. | Validate manifest version, timezone, coverage identifier, citywide summary and diagnostics, CSV names/types, exact file inventory, baseline-only audit schema and physical UTC ordering. Accept independently specified expected year, months, policies and reference. Each mutation has a valid control and an expected rejection message. |
| N4 | Non-null matching allowed nonfinite or fractional codes. | Require finite positive whole vendor IDs, finite nonnegative whole passenger counts/payment codes and finite recorded distance. Keep zero counts/codes and finite distance anomalies within the documented policy. Invalid pairs remain baseline pickups and cannot trigger R3 exclusions. |
| N5 | Optional metadata had no present-column type checks; duplicate errors omitted duplicate names. | Validate integer rate codes and string/large_string store-and-forward flags. Report case-insensitive duplicate names explicitly. Absent metadata remains supported. |

No dependency, monetary domain or forecasting objective change was introduced. ADR 012 has an implementation clarification. AGENTS.md now contains the permanent Pragmatic Engineering and Scope Control policy.

## Regression verification

The complete Windows regression suite passed 213 tests in 56.97 seconds with 95.36% combined statement and branch coverage. The 90% threshold is unchanged. Ruff lint and formatting passed.

The suite includes 24 new targeted cases with explicit expected outcomes and rejection reasons. These cover the two overflow probes and a valid range control, invalid R3 matching values with retained baseline rows, real CLI execution outside the checkout, unavailable Git, malformed optional metadata, a large_string control, duplicate names, and all demonstrated N3 false positives. Intentional subset controls verify successfully, while independently requesting a full year rejects the subset.

Initial nonfinite fixtures accidentally used DuckDB decimal literals for matching columns. Four fixture setup failures were corrected by explicitly declaring floating types. The first annual verifier attempt rejected the real source's large_string metadata because the initial check accepted only string. The implementation and a valid large_string control were corrected before the final checks. These were genuine failures, with no acceptance criteria weakened.

## Dataset impact and annual verification

Before changing production matching rules, a projected source/audit join across all twelve months found zero accepted groups containing values invalid under the new matching contract. No target-changing condition was identified.

The final verifier is run against the existing corrected annual publication with independent scope.

```powershell
.venv/Scripts/python.exe scripts/verify_preprocessing.py data/processed/phase02-remediation-2025-v1 --expected-year 2025 --expected-policies baseline r3
```

The final verifier passed with exit zero in 235.592 seconds. It reconstructed all twelve months and returned 48,722,602 input rows, 103,257 exclusions, 48,619,345 baseline pickups and 47,935,766 R3 pickups. It checked the existing publication's source/reference identities, artifact hashes, audits, schemas, values, masks, UTC order and declared semantics against independent expected annual scope.

Production corrections do not change the saved annual targets or R3 acceptance decisions. No annual publisher rerun was needed. Raw files and historical publications remain preserved.

## Acceptance limitations

Current hosted Windows and Ubuntu CI have not been executed for these commits. The local Windows suite is separate evidence. WSL is unavailable and pushing, merging or publishing is outside the authorized scope. Owner-authorized CI execution remains required.

The verifier shares production reconstruction functions. Fixed expected identities, arithmetic controls and explicit corruption reasons provide targeted semantic checks. This work does not claim another comprehensive independent review.

Existing nonblocking limits remain the citywide-positive coverage proxy, retrospective R3 availability, timezone-naive fall observations, overnight-confounded diagnostics and unmeasured peak process memory. No speculative performance work was undertaken.
