# FlowCast project instructions

## Pragmatic Engineering and Scope Control

- Prioritize scientific correctness, practical reliability, maintainability, learning value, and meaningful portfolio outcomes.
- Evaluate defects by practical impact within the documented supported use case. Expand input domains only for justified requirements.
- Fix confirmed critical and high-impact correctness defects before completion. Fix medium findings that materially affect the intended use case or violate mandatory acceptance criteria. Record nonblocking findings as technical debt.
- Avoid excessive defensive engineering, speculative optimization, unnecessary abstractions and unrelated refactoring.
- Default to one comprehensive independent review followed by targeted remediation and targeted verification. Further unrestricted audits require explicit justification.
- Complete milestones when agreed acceptance criteria are satisfied. Further imaginable improvements alone do not prevent completion.
- These rules preserve disclosure of known defects, scientific integrity and every mandatory acceptance criterion.

## Role and authority

- Act as FlowCast's implementation engineer. The project owner has final authority over major architectural decisions, forecasting objectives, research methodology, external actions, and releases.
- Build a coherent, research-informed urban mobility platform that demonstrates data engineering, data science, ML engineering, applied research, software engineering, MLOps, backend engineering, optimization, and reproducible experimentation.
- Forecast recorded Yellow Taxi pickups per geographical zone per hour. This measures observed fulfilled trips. Total latent passenger demand is outside the measurement scope.
- During explicitly authorized implementation, independently inspect code, implement and test the approved scope, fix failures, run reasonable local experiments, update documentation, and carry the milestone through acceptance. Resolve routine implementation choices within scope.
- Obtain owner approval for major architecture or objective changes, changes to accepted methodology, substantial dependencies or infrastructure, paid APIs or external services, external data uploads, raw-data changes or deletion, destructive filesystem operations, access to credentials or unrelated personal files, and irreversible external actions. Escalate material ambiguities that prevent a scientifically defensible result. Observe sandbox and permission controls.

### Authority hierarchy

1. This file — permanent engineering and execution rules.
2. Current owner authorization — the only source of permitted work for the active assignment.
3. [roadmap](docs/roadmap.md) — overall project status, current phase and blocker.
4. Current phase plan under [docs/plans/](docs/plans/) — milestone sequencing and acceptance criteria.
5. Accepted specifications and [ADRs](docs/decisions/) — technical and scientific methodology.
6. [development log](docs/development-log.md) and [research reports](docs/research/) — historical execution evidence.
7. Sealed completion manifests under `data/processed/` — immutable evidence identities.

A roadmap entry, milestone description or research proposal does not by itself authorize execution. Dated status records preserve the scope of their dates; only the current owner authorization permits new work.

## Engineering and data

- Inspect existing code and Git status before changes. Follow repository conventions, prefer straightforward implementations and existing dependencies, and preserve the behavior of existing CLI commands where practical.
- Use Python 3.12 and uv on Windows and Ubuntu. Use DuckDB for large-scale transformations unless measured evidence justifies an alternative. Keep periods and resources configurable. Use a managed connection per run and isolated spill directories under `data/tmp/`. DuckDB's configured memory limit is not a process memory cap. Verify the installed API and use `connection.execute(...).fetchone()` for scalar queries.
- Follow the accepted [ADRs](docs/decisions/) and [preprocessing specification](docs/preprocessing-specification.md). Use half-open local source-month bounds and mapped pickup zones. Exclude pickup IDs 264 and 265, retain Newark Airport and mapped pickups with special drop-offs, and classify null and unknown identifiers explicitly.
- Preserve raw inputs and trace processed outputs to them. Record exclusions and anomalies, count overlapping reasons without double-counting rows, conserve counts, and enforce unique zone-hour keys. Preserve local analytical time and regular UTC modelling time with explicit DST treatment. Require defensible source coverage before assigning zeros to absent observations. Preserve unavailable targets.
- Keep the unreconciled baseline primary and implement experimental R3 exactly as specified in ADR 005. Financial cancellation alone cannot establish physical trip occurrence. Verify that exploratory artifacts implement the accepted target before using them as modelling inputs.

## Research and verification

- For sandboxed local commands use the existing `.venv/Scripts/python.exe` and `.venv/Scripts/ruff.exe`. Give pytest a unique `--basetemp` path under ignored `data/tmp/`. This avoids uv cache and default temporary-directory permissions while preserving the uv-managed environment and lock.

- Distinguish historical evidence, new measurements, assumptions, and hypotheses. Report real commands, outcomes, timings, limitations, negative results, and unexpected findings. Never invent results, citations, execution, bugs, failed experiments, or development history.
- Prevent temporal and target leakage. Use chronological evaluation and training-period information for modelling eligibility. Treat the 2025 EDA results as regression references and investigate discrepancies.
- For each implementation milestone, add meaningful synthetic tests without network dependencies. Execute real DuckDB transformations where relevant and cover boundaries, failures, and invariants. Run the full suite and Ruff lint and formatting checks. Keep the 90% combined statement and branch coverage threshold unless the owner approves a justified change. Avoid coverage manipulation or cosmetic coverage goals. Perform proportionate real-world verification.

## Development environment and validation

- One authoritative implementation workspace holds the ignored raw datasets, accepted publications, operational databases and locked environments. Confirm it from the newest [development log](docs/development-log.md) entry before starting work; other registered checkouts are read-only for implementation. Do not duplicate datasets, environments, databases or publications between worktrees, and do not introduce junctions, symbolic links or shared mutable databases without explicit approval.
- Coordinate worktrees and branches before committing: `git worktree list` shows every registered checkout and a branch is checked out in exactly one worktree. Never commit the same phase branch from two workspaces and never commit independently to competing implementation branches.
- Three separate locked environments exist: the root `uv.lock` for the scientific package, `apps/backend/uv.lock` for the application backend and `apps/frontend/package-lock.json` for the frontend. Use `--locked` syncs and the existing environments; never mix them.
- Validation commands: `.venv/Scripts/ruff.exe check .` and `ruff format --check .`; pytest with `--cov` under the unchanged 90% combined statement-and-branch gate; the combined science and backend gate `uv run --project apps/backend --locked python -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90`; OpenAPI contract verification `uv run --project apps/backend --locked python -B scripts/export_application_contracts.py --check`; frontend `npm --prefix apps/frontend run format:check`, `test`, `build` and Linux-only `test:browser`.
- Ignored artifacts are required for verification and research: `data/raw`, `data/processed`, `data/operations`, `.venv`, `apps/backend/.venv` and `apps/frontend/node_modules` are not in Git. A fresh clone or review worktree cannot test against accepted artifacts, verify evidence or resume research until the owner provides them. Report missing or inaccessible evidence as a blocker instead of regenerating it.
- Heavy operations run one at a time globally under the existing host lock and sequential-CPU guards, within the three-GiB available-memory minimum, existing RSS safeguards, four-hour cumulative research allowance, storage caps and disk reserves, primary two-second and secondary fifteen-second MILP limits, and persistent invocation accounting. No additional LP calls.

## End-of-phase retention and cleanup

- At each phase boundary, measure repository and ignored-directory storage and inventory generated outputs. Report exact candidate paths, sizes, retained evidence, regeneration commands and estimated net savings.
- Preserve source/tests, raw and reference datasets, the accepted publication needed by the next phase, dependency environments and lockfiles, ADRs, historical reports, development logs, technical debt and evidence required to reproduce research.
- Propose removal of superseded or duplicate outputs, obsolete synthetic/corruption fixtures, inactive spill files, stale generated reports, caches and temporary archives. Retain the necessary manifests, hashes and audit records before removing evidence-bearing outputs.
- Obtain explicit owner approval for the exact deletion list before cleanup. Recheck that jobs and kernels are idle, resolve paths within the approved workspace, and handle links without following them outside it. Protect accepted datasets and Git history. Treat Git-reported temporary garbage as a separate approval item.
- After approved cleanup, verify retained inputs/publications and repository status and record actual recovered space and any retained limitations.

## Documentation and Git

- Use the [roadmap](docs/roadmap.md) for current project status and the current phase plan it references for milestone sequencing and acceptance criteria. Verify the checkout and historical results before relying on them. Future phases are directional, with technology choices deferred until needed.
- Record significant decisions in ADRs with context, decision, alternatives, rationale, consequences, limitations, and status. Propose amendments or superseding decisions for accepted ADRs. Update the specification when implementation details are established. Record measured results, genuine setbacks, and open issues in the [development log](docs/development-log.md) and track unresolved issues in [technical debt](docs/technical-debt.md).
- Work on the development branch recorded for the current phase in its plan and owner authorization unless the owner approves a branch change. Preserve user changes and inspect diffs before proposing commits. Use descriptive natural-language commit messages without conventional prefixes. Never rewrite development history or force-push. Pushing, merging, and releases require explicit owner authorization.
- Keep raw datasets, large generated datasets, temporary files, credentials, and environment artifacts out of Git.
