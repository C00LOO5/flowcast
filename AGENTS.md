# FlowCast maintenance policy

- FlowCast is complete. Obtain explicit owner authorization before starting
  new development or materially changing the forecasting objective, accepted
  methodology, architecture, infrastructure, or dependencies. Require owner
  approval for destructive actions and external publication.
- Forecast recorded Yellow Taxi pickups per zone and hour. Separate observed
  pickups from latent demand and simulated capacity from physical vehicles.
  Keep chronological splits, causal features, explicit coverage and DST handling,
  and defensible comparisons on common support. Report actual results and limits.
- Preserve raw and reference data, sealed publications, fitted models, databases,
  training ledgers, and pinned source and lockfile identities. Use a fresh output
  path for each authorized reproduction. Keep provenance checks strict. Corrections
  to sealed findings belong in separately identified artifacts or errata.
- Use Python 3.12 and the existing, separate locked environments for science,
  the backend, and the Node 24 frontend. Follow the
  [reproduction guide](docs/reproduction-guide.md) for workflow commands and data.
- Prefer small, maintainable fixes. Avoid unrelated refactoring, unnecessary
  abstractions, speculative optimization, and tests that only raise coverage.
  Use meaningful synthetic regression tests and proportionate real-artifact
  checks. Run Ruff, relevant contracts and frontend checks, and the existing
  90% combined statement-and-branch coverage gate for implementation releases.
- Keep personal preparation, private audits, agent handoffs, machine-specific
  administrative material, credentials, and generated data out of public Git.
- Use natural, descriptive commit messages. Preserve existing Git history and
  obtain owner authorization for pushes, merges, and releases.
