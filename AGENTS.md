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

## End-of-phase retention and cleanup

- At each phase boundary, measure repository and ignored-directory storage and inventory generated outputs. Report exact candidate paths, sizes, retained evidence, regeneration commands and estimated net savings.
- Preserve source/tests, raw and reference datasets, the accepted publication needed by the next phase, dependency environments and lockfiles, ADRs, historical reports, development logs, technical debt and evidence required to reproduce research.
- Propose removal of superseded or duplicate outputs, obsolete synthetic/corruption fixtures, inactive spill files, stale generated reports, caches and temporary archives. Retain the necessary manifests, hashes and audit records before removing evidence-bearing outputs.
- Obtain explicit owner approval for the exact deletion list before cleanup. Recheck that jobs and kernels are idle, resolve paths within the approved workspace, and handle links without following them outside it. Protect accepted datasets and Git history. Treat Git-reported temporary garbage as a separate approval item.
- After approved cleanup, verify retained inputs/publications and repository status and record actual recovered space and any retained limitations.

## Documentation and Git

- Use the [roadmap](docs/roadmap.md) and [Phase 02 plan](docs/plans/phase-02.md) for sequencing. Verify the checkout and historical results before relying on them. Future phases are directional, with technology choices deferred until needed.
- Record significant decisions in ADRs with context, decision, alternatives, rationale, consequences, limitations, and status. Propose amendments or superseding decisions for accepted ADRs. Update the specification when implementation details are established. Record measured results, genuine setbacks, and open issues in the [development log](docs/development-log.md) and track unresolved issues in [technical debt](docs/technical-debt.md).
- Work on `development/phase-02` for Phase 02 unless the owner authorizes a branch change. Preserve user changes and inspect diffs before proposing commits. Use descriptive natural-language commit messages without conventional prefixes. Never rewrite development history or force-push. Pushing, merging, and releases require explicit owner authorization.
- Keep raw datasets, large generated datasets, temporary files, credentials, and environment artifacts out of Git.
