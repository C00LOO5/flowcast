# FlowCast

## Current status — 2026-12-10

Phases 00–06 are formally accepted and administratively closed. Phase 07,
simulated resource allocation and optimization, has completed M07.1–M07.9
(mathematical specification, exact decision core, bounded decision API, fifth
dashboard view, and all 10 frozen comparative research groups across 351
partitions and 620 fixed reference cases) plus Checkpoint D remediation;
`M07.1`–`M07.10` are **complete and formally accepted** (`PR #9` merged into
`main` at `0d38f33`, hosted CI and conservative cleanup verified). See
[formal acceptance052](docs/research/052-phase07-formal-acceptance.md),
[report050](docs/research/050-phase07-checkpoint-c-completion.md),
[roadmap](docs/roadmap.md), [Phase 07 plan](docs/plans/phase-07.md), and
[development log](docs/development-log.md). Phase 08 has not started.

Dated sections below are historical records that retain their original scope;
they do not authorize further work.

## Phase 06 acceptance and closure record — 2026-12-06

The owner accepts independent verdict **A — Accept**, all six resolved findings and
M06.1–M06.10 technical evidence. Primary [PR7](https://github.com/C00LOO5/flowcast/pull/7)
merged regularly at `b2ba1c484ab2eaa0f9111a5623efcb14cf14ba09`. Exact PR run47645254213
and merged-main run47645934624 passed both platforms and the required frontend, OpenAPI,
lock and Linux browser gates. The 90% combined coverage gate is unchanged.

Controlled retention verification removed only 83 approved cache/empty paths,1,171,132
logical bytes; 106 other roots, all Git internals and all accepted evidence stay.
Protected332, B71, C318 with historical-source provenance, review133, remediation154,
focused44, all13 case databases and R02 prefixes131/308/332 verify. Ledger remains55/55.
Original R02 stays parked355/355 bounded and355/672 original,840285 predictions/1420 hashes
at C16 phase3; E9 final, E10–E15 provisional. Original317 origins/full-prefix drain and
original seven-day requirements remain deferred. No accepted experiment was resumed.
TD22 is mitigated for this workload; TD23's underlying memory pressure remains unresolved.
Separate-WAL power-loss and historical neutral-observation audit limitations remain.

Final administrative closure is attested by the write-once
`data/processed/phase06-closure-v1/completion-manifest.json` **only after** the small
closure-record PR and its final-main CI pass. Exact closing PR/head/merge/run identities
belong to that seal; this source record does not substitute for those checks. No Phase07
work is authorized; await the owner's next decision after closure.

[Independent acceptance036](docs/research/036-phase06-independent-remediation-verification.md); [formal acceptance037](docs/research/037-phase06-formal-acceptance.md).

The local application provides five views: Explore, Forecast and Replay, Evidence
and Provenance, Operations — Simulation, and **Decision Allocation — Simulation**
(`/decisions`, allowing explicit single-epoch synthetic capacity planning and
read-only inspection of the completed `development`, `dst-control`, and
`final-D00`–`final-H01` experiment publications). Persistent simulation labeling,
bounded loopback controls and frozen local artifacts remain mandatory. Runtime
maps/charts/fonts need no external service. Local setup remains in
[apps/backend/README.md](apps/backend/README.md) and
[apps/frontend/README.md](apps/frontend/README.md).

Earlier dated checkpoints below retain their historical scope.
![Continuous Integration](https://github.com/C00LOO5/flowcast/actions/workflows/ci.yml/badge.svg)

## Phase 05 local application

Phase 04 is accepted and administratively closed. The owner formally accepted all
Phase 05 milestones, including M05.10. Phase05 administrative closure checks are complete: regular PR5 merge, merged-main CI
and approved-only retention verification passed. The closure documentation follows the
required follow-up PR and final-main CI gates.
See [formal acceptance025](docs/research/025-phase05-formal-acceptance.md),
[independent review023](docs/research/023-phase05-independent-review.md),
[remediation024](docs/research/024-phase05-targeted-remediation.md) and the
[retention inventory](docs/plans/phase-05-storage-retention.md).
The [application specification](docs/application-specification.md),
[API specification](docs/api-specification.md), [plan](docs/plans/phase-05.md) and ADRs020–023
remain authoritative. [Backend operator guide](apps/backend/README.md) and
[frontend guide](apps/frontend/README.md) describe local setup.

The approved local stack is FastAPI/Pydantic/Uvicorn with React/TypeScript/Vite,
MapLibre GL JS and Apache ECharts, reusing DuckDB/Parquet and fitted FlowCast models.
Explore, Forecast and Replay, and Evidence and Provenance are the three product views.
ML03 Poisson/F04 and B05 remain defaults. Historical TLC observations are not live data;
recorded fulfilled pickups do not measure latent passenger demand. U01 h1 intervals
remain separate from the Poisson estimator. All 55 experimental fits remain consumed.

The ten-endpoint backend uses a separate dependency lock, verified local artifact catalog,
bounded causal inference and locally acquired authoritative taxi-zone geometry. TD-17's
exact-lock checkout correction is locally verified on Windows; hosted Ubuntu/Windows
checkout and regression evidence is recorded in report025. Fresh-clone use requires owner-provided accepted artifacts;
no training fallback or external redistribution is authorized. The three views use the
compiled frontend from the same loopback origin as the API, with one backend worker.
Runtime maps/charts/fonts require no external service.

With Python3.12/uv, Node24.23.0/npm11 and accepted local artifacts:

```powershell
uv sync --project apps/backend --locked
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
uv run --project apps/backend --locked python -m flowcast_app verify
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Open `http://127.0.0.1:8000/` (or `http://127.0.0.1:8000/decisions` for the
Decision Allocation view and `http://127.0.0.1:8000/docs` for the OpenAPI UI);
stop with Ctrl+C. Node is needed to build, not to serve the compiled
application. No public deployment, containers, streaming or new scientific fits.
Historical checkpoint descriptions below do not authorize further work.

An end-to-end predictive intelligence platform for urban mobility, combining data engineering, machine learning, real-time analytics, and resource optimization.

## Project Overview

FlowCast aims to transform historical urban mobility data into actionable operational intelligence through scalable data pipelines, demand forecasting, anomaly detection, and decision optimization.

The project uses publicly available New York City Taxi and Limousine Commission (NYC TLC) trip records as its initial data source.

The initial forecasting target is recorded Yellow Taxi pickups per zone per hour, a measure of observed fulfilled trips.

## Objectives

- Build reproducible and automated data engineering pipelines.
- Forecast hourly taxi trip volumes across geographical zones.
- Compare statistical and machine learning forecasting approaches.
- Quantify predictive uncertainty.
- Detect anomalous mobility patterns.
- Simulate real-time data processing.
- Investigate uncertainty-aware resource allocation.
- Implement model deployment, monitoring, and evaluation.

## Development Roadmap

- [x] Phase 00 â€” Project initialization and engineering foundation
- [x] Phase 01 â€” Data acquisition and exploratory data analysis
- [x] Phase 02 â€” Data engineering and reproducible preprocessing
  - [x] M02.1 â€” Preprocessing architecture and configuration
  - [x] M02.2 â€” Automated taxi zone lookup ingestion
  - [x] M02.3â€“M02.9 â€” Input eligibility, quality indicators, R3, aggregation, calendars, storage, and CLI
  - [x] M02.10 â€” Integration, annual verification, targeted independent verification, and Windows/Ubuntu CI

- [x] Phase 03 ? Statistical forecasting and baseline evaluation (M03.1-M03.10 accepted)

Phase 04 (ML forecasting and uncertainty), Phase 05 (prediction API and
dashboard) and Phase 06 (streaming simulation, monitoring and MLOps) are
complete and formally accepted. Phase 07 (simulated resource allocation and
optimization, `M07.1`–`M07.10`) is complete and formally accepted. Phase 08
has not started.

See the [project roadmap](docs/roadmap.md) for current status, the [Phase 07 plan](docs/plans/phase-07.md) for active milestones and acceptance criteria, and the archived [Phase 02 plan](docs/plans/phase-02.md) for the closed preprocessing phase.

Preprocess the available local months under both policies into a new destination.

```powershell
.venv/Scripts/python.exe -c "from flowcast.cli import main; raise SystemExit(main())" preprocess --year 2025 --destination data/processed/my-run
.venv/Scripts/python.exe scripts/verify_preprocessing.py data/processed/my-run
```

Use --months for a subset, --policy baseline or --policy r3 to select outputs, and --raw-dir, --memory-limit and --threads to configure execution. Both policies use the baseline coverage mask. Sources are processed sequentially. See the [verification report](docs/research/002-phase02-verification.md) for results and limitations.

## Technology Stack

Python, SQL, DuckDB, Pandas, PyArrow, Matplotlib, uv, Pytest, and Ruff.

The technology stack will evolve as the project develops.

## Data Source

NYC Taxi and Limousine Commission Trip Record Data:
https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

## Getting Started

### Installation

Clone the repository and install dependencies using uv.

```bash
git clone https://github.com/C00LOO5/flowcast.git
cd flowcast
uv sync
```

### Usage

Display available commands:

```bash
uv run flowcast --help
```

Download monthly Yellow Taxi trip data:

```bash
uv run flowcast download --year 2025 --month 1
```

Validate an existing dataset:

```bash
uv run flowcast validate --year 2025 --month 1
```

Force a fresh download:

```bash
uv run flowcast download --year 2025 --month 1 --overwrite
```
### Taxi Zone Lookup

Download and validate the official NYC TLC taxi zone lookup:

```bash
uv run flowcast download-zones
```

Validate an existing lookup:

```bash
uv run flowcast validate-zones
```

Force a fresh download:

```bash
uv run flowcast download-zones --overwrite
```

By default, the lookup is stored at `data/raw/taxi_zone_lookup.csv`.

The validator checks required columns, unique positive geographical identifiers, non-empty required metadata and CSV structure. Special geographical identifiers are preserved during ingestion and handled separately during preprocessing.

An existing valid lookup is reused unless the overwrite option is specified.

### Development

Run automated tests:

```bash
uv run pytest -q
```

Check code quality:

```bash
uv run ruff check .
uv run ruff format --check .
```
### Code Coverage

Run automated tests with statement and branch coverage:

```bash
uv run pytest --cov
```

Generate an HTML coverage report:

```bash
uv run pytest --cov --cov-report=html
```

The project enforces a minimum combined coverage of 90%.

## Frozen forecasting benchmark

The Phase 03 [forecasting specification](docs/forecasting-specification.md) defines the
retrospective observation assumptions, baselines, chronological splits and scoring support.
Validation selection is recorded before held-out scoring. Run an already frozen configuration
into a new destination:

```powershell
.venv/Scripts/python.exe -c "from flowcast.cli import main; raise SystemExit(main())" forecast --configuration data/processed/phase03-validation-v1/frozen-configuration.json --destination data/processed/phase03-test-v1
```

`--split validation` supports publication checks using development data. The default split is
test. The command preserves canonical inputs, verifies selection/source identity and writes
the completion manifest last. Failed incomplete destinations require inspection and a new
destination for retry. This command does not establish operational real-time availability.

## Phase 04 machine learning specification

Phase 04 M04.1 documents global direct-horizon Ridge and LightGBM forecasting,
bounded h1 quantile uncertainty, causal feature contracts and separate 2025 historical
comparison/2026 generalization experiments. See the [Phase 04 plan](docs/plans/phase-04.md),
[ML forecasting specification](docs/ml-forecasting-specification.md) and ADRs 016-019.
M04.1 methodology is formally accepted. Stage A (M04.2-M04.5) is locally implemented
and verified, including approved dependencies and three bounded CPU pilots; see the
[verification report](docs/research/014-phase04-stage-a-verification.md). November-December
2025 are exposed historical evaluation. The owner confirmed 2026 non-exposure; January-March
2026 are reserved, with access gated on M04.9 authorization and the completed freeze.
The accepted Phase 02/03 publications and original frozen configuration remain unchanged.
TD-13 can reject exact frozen CLI replay after line-ending conversion; preserve its original
fingerprints and consult the [debt register](docs/technical-debt.md) before replay.

## Limitations

Recorded taxi trips represent observed fulfilled demand rather than total customer demand. Future resource allocation experiments will use explicitly documented simulation assumptions.

## Project Status

Phase 02 is complete. All ten milestones passed their acceptance criteria, including targeted independent verification and hosted Windows/Ubuntu CI. See the [closure record](docs/development-log.md), [final verification report](docs/research/007-phase02-final-verification.md), [acceptance CI run](https://github.com/C00LOO5/flowcast/actions/runs/46747470795) and [preprocessing specification](docs/preprocessing-specification.md).

Phase 03/M03.1-M03.10 are accepted and merged into main at 97b553b. The [formal acceptance record](docs/research/013-phase03-formal-acceptance.md), [independent review](docs/research/012-phase03-independent-review.md), [benchmark results](docs/research/010-phase03-final-benchmark.md) and retained closure evidence distinguish local/reviewer checks from hosted CI. The [Phase 03 plan](docs/plans/phase-03.md), [forecasting specification](docs/forecasting-specification.md) and [local review record](docs/research/011-phase03-local-review.md) preserve the accepted methodology and limitations.

Phase 04 and M04.10 are **formally accepted and complete** on2026-12-03. See [formal acceptance020](docs/research/020-phase04-formal-acceptance.md), [benchmark016](docs/research/016-phase04-final-benchmark.md), [independent review018](docs/research/018-phase04-independent-review.md) and [supplement019](docs/research/019-phase04-validation-uncertainty-supplement.md). Frozen ML03 Poisson/F04 improves Q1-2026 MAE against preselected B05 by32.4828%/17.9223%/10.9142%/7.7745% at1/3/6/24h. These observed results retain all scientific qualifications. All55 experimental fits completed; no further experiments. Accepted hosted Windows/Ubuntu run46993581521 passed327 tests on each,93.04%/92.24% combined coverage and Ruff. TD-16 reporting is supplemented; its implementation correction remains deferred. PR3 was regularly merged at50e0872 and merged-main CI passed. Authorized cleanup removed all77 roots, recovered273,830,595 logical bytes and preserved all protected hashes/links. Actual outcomes are tracked in the [development log](docs/development-log.md) and [retention record](docs/plans/phase-04-storage-retention.md). Phase 05, Phase 06, and Phase 07 (`M07.1`–`M07.10`) are complete and formally accepted; Phase 07 closure is recorded in [formal acceptance052](docs/research/052-phase07-formal-acceptance.md), the [development log](docs/development-log.md), and [roadmap](docs/roadmap.md).

## License

MIT License for original project code. Third-party datasets remain subject to their respective terms.


Phase05 is formally accepted and administratively verified closed: PR5 two-parent merge
07e2def, hosted main run47182839435,42 removed/20 retained roots,56,429,500 logical bytes
removed, protected identities/links unchanged and43 capabilities ready. M05.10 is complete;
55/55 ledger and all deferred debt remain unchanged. See [final acceptance record](docs/research/025-phase05-formal-acceptance.md)
and its immutable local completion manifest for final documentation PR/main CI identities.
Phase06 is formally accepted and closed at main commit `1fcde7b`; see
[acceptance037](docs/research/037-phase06-formal-acceptance.md).
