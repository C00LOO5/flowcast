# FlowCast Phase 02 final targeted verification

**Approved pending Windows and Ubuntu CI.**

I verified findings N1–N5 at `a723fd8` on `development/phase-02` against the [independent re-audit](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/005-phase02-independent-reaudit.md#L30) and the [remediation record](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/006-phase02-final-remediation.md#L9). I found no remaining material correctness defect in the supported cases tested. Phase 02 remains open until the required current CI runs pass. [Acceptance plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-02.md#L3)

## N1–N5

| Finding | Targeted result |
|---|---|
| **N1 · R3 monetary overflow — resolved** | Independently replayed the 37-digit `DECIMAL(37,0)` same-sign extra amounts in an opposite-fare pair, the cancelling control, and the 32-row group. The same-sign pair and larger group rejected without error and retained all eligible rows. The cancelling pair accepted and excluded only source row 1. A one-dollar residual rejected. Residuals of +0.009, +0.010 and −0.011 USD yielded accept, reject and reject. The existing per-component boundary tests also passed. Materializing pairs before arithmetic and comparing at the residual’s scale preserves ADR 005’s strict threshold and ADR 012’s precision range. [Reconciliation](../../src/flowcast/preprocessing/reconciliation.py#L29) · [ADR 005](../architecture-decisions.md#adr-005) · [ADR 012](../architecture-decisions.md#adr-012) · [Regression assertions](../../tests/preprocessing/test_final_remediation.py#L30) |
| **N2 · Caller-dependent Git provenance — resolved** | In an ignored scratch directory, unqualified `git rev-parse HEAD` returned 128. The real CLI with absolute paths exited zero and recorded the actual FlowCast revision `a723fd8cb14de8b6dffc6f9e22b76a081142cff0`. Regression controls for absent and failing Git recorded null provenance and confirmed that preprocessing can proceed without Git metadata. [Provenance](../../src/flowcast/preprocessing/pipeline.py#L31) · [Regression assertions](../../tests/preprocessing/test_final_remediation.py#L80) |
| **N3 · Incomplete publication verification — resolved** | An intact, explicitly scoped January run passed. Independent mutations were rejected for unsupported manifest version, timezone and coverage policy, false volume summaries and diagnostics, wrong reference contract, nested manifest, reversed UTC order, wrong coverage CSV header, and wrong baseline-only audit schema. Edited artifacts were rehashed before verification. The one-month fixture was rejected when a full year was expected, and a policy mismatch was rejected separately. The regression tests use a valid control and check rejection messages. [Verifier](../../scripts/verify_preprocessing.py#L53) · [Regression assertions](../../tests/preprocessing/test_final_remediation.py#L158) |
| **N4 · Invalid R3 matching values — resolved** | Replayed the matched pair with NaN vendor, passenger and payment values and infinite distance. It produced zero accepted pairs and zero exclusions, retaining both eligible rows. A control with zero passenger and payment codes and finite negative distance still reconciled, excluding only source row 1. Regression cases assert baseline retention for individual nonfinite, fractional and negative codes. These checks implement the documented R3 input domain while preserving baseline eligibility. [Matching contract](../preprocessing-specification.md#L163) · [Regression assertions](../../tests/preprocessing/test_final_remediation.py#L54) |
| **N5 · Optional metadata typing — resolved** | Struct-valued `RatecodeID` and integer `store_and_fwd_flag` were rejected before publication. A duplicate spelled `pulocationid` was named in the error. A valid Arrow `large_string` flag passed publication and verification. The regression tests also cover an exact-spelling duplicate. [Preflight](../../src/flowcast/preprocessing/inputs.py#L105) · [Regression assertions](../../tests/preprocessing/test_final_remediation.py#L126) |

## Checks executed

```powershell
$env:COVERAGE_FILE = 'data/tmp/.coverage-phase02-final-verification-20261201'
.venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/phase02-final-verification-pytest-20261201 -o cache_dir=data/tmp/phase02-final-verification-pytest-cache --cov --cov-report=term-missing
.venv/Scripts/ruff.exe check --no-cache .
.venv/Scripts/ruff.exe format --check --no-cache .
.venv/Scripts/python.exe -B scripts/verify_preprocessing.py data/processed/phase02-remediation-2025-v1 --expected-year 2025 --expected-policies baseline r3
git diff --check 46803e7..a723fd8
```

- **Windows local regression** passed all **213 tests in 68.50 seconds** on Python 3.12.10, with **95.36%** combined statement and branch coverage against the 90% gate. Ruff lint and formatting passed. The remediation Git diff passed its whitespace check.
- **Annual source reconstruction** exited zero in **244.501 seconds** and verified the saved twelve-month publication with both policies and the default TLC reference contract. It returned **48,722,602 input rows**, **103,257 exclusions**, **48,619,345 baseline pickups**, and **47,935,766 R3 pickups**. The baseline-to-R3 difference was **683,579 pickups**. The verifier checked source and artifact hashes, scoped inventory, audits, schemas, values, coverage masks, and UTC order. No annual publication was repeated.
- **Historical preservation** was confirmed with Git and SHA-256. Reports 002 and 004 are unchanged from `46803e7`. Reports 003 and 005 are now tracked and their working-file SHA-256 digests match the independent originals, `9f900b112dba11e5caf2ff4aa00c9b8eabe2d6671d6d746381ffa6621d6e3cca` and `3dc89f406af501e02da53f841e52edba6509c80dad512cac38a15f02bc5f1ed7`. [Preservation record](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/006-phase02-final-remediation.md#L7)

## Nonblocking limitations

The verifier shares production reconstruction routines. Independent fixtures supply the semantic checks for these five findings. The citywide-positive proxy still leaves partial vendor and zone reporting unknown. R3 remains retrospective, the fall local hour cannot be disambiguated from the source timestamps, and overnight volume flags remain diagnostic. Peak process memory remains unmeasured. The local Windows result is separate from the required current Windows and Ubuntu CI. [Recorded limitations](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/006-phase02-final-remediation.md#L43)
