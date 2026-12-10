# Local application operator guide

Checkpoint B implements the historical API; Checkpoint C adds its compiled local frontend.
Read the [API contracts](../../docs/api-specification.md) and
[verification report](../../docs/research/021-phase05-backend-verification.md).
Frontend/integration evidence is in [report022](../../docs/research/022-phase05-frontend-integration-verification.md).

## Install and artifacts

Use Python3.12 and uv, from the repository root:

```powershell
uv sync --project apps/backend --locked
uv run --project apps/backend --locked python -m flowcast_app verify
```

The separate lock constrains scientific packages to the accepted root lock versions;
FlowCast is editable at `../..`. Keep the source checkout in place: its source-derived
PROJECT_ROOT and strict source/lock identities remain authoritative. Root `/uv.lock -text`
preserves its accepted exact bytes. Do not regenerate it to fix a checkout error.

Software installation does not supply the ignored publications. The tracked
`runtime-catalog.json` pins300 files and43 capabilities: observation partitions, original
and full-year bundles, saved statistical summaries, retained predictions/metrics,
reference data, geometry and validation supplement. Obtain artifacts only from an
owner-authorized local copy. No download/training fallback or redistribution is supplied.

```powershell
uv run --project apps/backend --locked python -m flowcast_app import --source-workspace E:/owner-approved-local-copy
uv run --project apps/backend --locked python -m flowcast_app verify
```

Import checks digests and bounded paths, never overwrites existing files, and copies
completion manifests last. Absent source files remain absent capabilities. Verification
returns exit1 if the default profile is not ready; optional capability failures are
explicit. Corrupt mandatory artifacts are not treated as an empty dataset. Keep immutable
source publications and their recorded identities; do not copy bundles from unknown sources.

For relocated artifacts use `--workspace E:/local-artifacts`. This changes artifact roots,
not the editable scientific source root. The default relative roots are `data/processed`,
`data/raw`, `data/reference`. The strict original reference digest remains required.
The catalog is application-controlled; HTTP clients cannot supply paths or bundles.

## Start and stop

```powershell
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Browse `http://127.0.0.1:8000/docs` for the local OpenAPI UI and
`http://127.0.0.1:8000/decisions` for the Decision Allocation — Simulation
dashboard. Product routes use `/api/v1` (with `/api/v1/decisions/capabilities`,
`/compute`, and `/experiments/{id}/results` serving synthetic single-epoch
planning and immutable `phase07-final-v4` / `phase07b-verification-v1`
experiment inspection); `/health/live` and `/health/ready` are separate. One
Uvicorn process binds loopback; Ctrl+C stops it and closes the model cache. Do
not expose this service publicly.
Ubuntu uses the same uv commands; native Ubuntu execution remains pending hosted checks.

An optional local JSON configuration can be supplied with `--config path/to/config.json`:

```json
{
  "workspace": "E:/github_projects/flowcast",
  "memory_limit": "1GB",
  "sql_threads": 2,
  "spill_bytes": 1073741824,
  "cache_bundles": 8,
  "operation_budget_seconds": 60
}
```

Paths in artifact roots and temp_relative must stay beneath the configured workspace;
symlinks, junctions and traversal are rejected. CLI workspace/catalog options override JSON.
No credentials are required. Configuration is local, not an HTTP mutation endpoint.
The elapsed-time budget is soft: an over-budget operation returns503 after native work
finishes; it does not kill a native estimator thread. Admission stays held until completion.

## Requests and troubleshooting

Submit computed inference explicitly; use retained replay for accepted saved predictions.
Example body for `POST /api/v1/forecasts`:

```json
{
  "origin_utc": "2026-01-02T03:00:00Z",
  "model_version": "full-2025",
  "model_ids": ["ML03", "B05"],
  "horizons": [1],
  "zones": {"zone_id": 1},
  "include_uncertainty": true
}
```

One active inference or two reads are admitted, with no waiting queue.429/Retry-After
means retry later.422 means narrow/fix the request; span and50000-row limits both apply
and results are never silently truncated.409 means a temporal/model capability conflict;
503 means unavailable artifacts/resources. Missing observations can instead be successful
rows with null values and explicit reasons. Use request IDs in local structured logs;
logs record operation/status/duration/row count, not result arrays.

For readiness failure inspect capability IDs with the local verify command. Preserve
corrupt files for diagnosis rather than overwriting them. A fresh clone cannot serve
without the accepted local artifacts. A root-lock identity error requires the accepted
Git bytes, not modified freeze fingerprints. A busy service requires bounded retry,
not extra workers. Large hourly ranges require narrower requests or explicit daily/monthly
aggregation. Geometries are local WGS84 GeoJSON; no basemap/API key/network tile service
is needed. Their source/terms remain separate from the project MIT license.

Routine tests use synthetic fixtures and no network or large publications:

```powershell
uv run --project apps/backend --locked python -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --basetemp=data/tmp/backend-local-tests -o cache_dir=data/tmp/backend-local-cache
uv run ruff check .
uv run ruff format --check .
```

The parity/performance scripts require retained artifacts and are explicit local
verification tools, not normal CI tasks. They perform no scientific fits. Containers,
streaming and external hosting remain deferred.

## Build and integrated deployment

Use the pinned Node24.23.0 baseline/npm11 for reproducible builds:

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
uv run --project apps/backend --locked python -m flowcast_app verify
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Open `http://127.0.0.1:8000/`. One backend worker serves compiled assets and all API/health
routes on this origin. There is no Vite/Node serving process and Node is unnecessary
after the build. Ctrl+C drains active work and stops the application. Windows verification
is actual; Ubuntu setup/CI design is documented but hosted execution remains pending.

The build is resolved from the editable scientific source checkout at apps/frontend/dist,
independent of relocated artifact workspace. Only `/`, `/explore`, `/forecast`, `/evidence`
and controlled generated asset filenames are served. Unknown routes/files/API paths remain
404 JSON errors; no catch-all exposes artifact directories. Links/junctions and traversal
are rejected. Index uses no-cache; hashed assets use immutable caching. A missing build
returns503 frontend_unavailable at UI routes while the existing backend readiness contract
continues to describe its model/data profile. Build the UI, not models, to resolve it.
Set `"serve_frontend": false` in local JSON config for API-only use. There is no HTTP
configuration mutation or arbitrary static-directory option.

Development uses two loopback processes: start the backend, then
`npm --prefix apps/frontend run dev`. Vite proxies `/api` and `/health` to backend8000;
no broad CORS setup is required. Stop both terminals with Ctrl+C. Port conflicts require
stopping the process you own or selecting a consistent local port/proxy configuration.

Essential production maps, charts, fonts and API flows require only local artifacts and
the loopback server. The optional FastAPI `/docs` developer UI can use external CDN assets;
it is not loaded by the product. Use `/openapi.json` for offline contract inspection.
No inference occurs until explicit submission.429 requires a bounded manual retry after
active work ends; aborting a browser fetch cannot kill a native estimator thread. Wrong
origin/version409, missing artifacts503, missing observation nulls and actuals not queried
are separate states. Import only authorized local artifacts; never disable identity checks.

Scientific/backend tests are unchanged in purpose. Frontend typecheck, unit/browser and
build commands are in the [frontend guide](../frontend/README.md). Local screenshots and
real-artifact verification remain ignored; no external distribution is authorized.

## Headless operational foundation (Checkpoint B)

Use the existing backend Python3.12 environment. Results explicitly identify SIMULATED
HISTORICAL OPERATION: exposed historical replay, without live TLC ingestion or fitting.
One Services/headless inference host owns the workspace. Stop the application before
run/resume/step/backup/restore. Lightweight status/pause/stop clients work while that
host runs and do not load models or claim inference ownership.

The completed authorized R01 command has explicit bounds. Do not repeat it or expand
experiments without authorization:

```powershell
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations run --start 2026-02-03T05:00:00Z --end 2026-02-05T05:00:00Z --speed 0
```

The generic end default is start+7days, not permission for a seven-day experiment.
Speed0 is unpaced;1/60/3600 pace logical advancement without skipping origins.
State lives under data/operations/phase06/<run-id>/run.sqlite. Retain DB/WAL together
after interruption. Never delete WAL or steal a host lock. Restart recovers paused at
committed boundaries; interrupted native jobs may compute again using original snapshots.

```powershell
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations status --run-id <run-id>
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations pause --run-id <run-id> --command-id <stable-command-id> --expected-state-revision <revision>
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations resume --run-id <run-id> --speed 0
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations step --run-id <run-id>
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations stop --run-id <run-id> --command-id <stable-command-id>
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations backup --run-id <paused-run-id> --destination E:/github_projects/flowcast/data/operations/phase06/backup.sqlite
apps/backend/.venv/Scripts/python.exe -B -m flowcast_app.operations restore --destination E:/github_projects/flowcast/data/operations/phase06/backup.sqlite
```

Pause/stop settle at cooperative safe boundaries, not inside native estimators. If the
revision is omitted, the client reads it immediately before issuing the command; explicit
revision provides caller concurrency control. Reusing the same command ID is idempotent;
stale/conflicting commands fail. Paused stop can settle without an inference host.
Backup requires a quiescent paused run and fresh destination. Hash/integrity checks
protect restore, which creates a fresh paused generation and retains the original.
SQLite supports one writer; busy clients may need a bounded retry. Unique transactional
publication does not establish end-to-end exactly-once processing.

Admission preserves1GB DuckDB/two threads, eight cached bundles, sequential horizons/
quantiles,2GiB DB+WAL and10GiB aggregate storage. Larger-run projections fail the required
storage margin. Do not start monthly/fault experiments before an owner-approved capacity
resolution. See report026 and the Phase06 inventory. Operations HTTP routes, dashboard,
detectors and the alert lifecycle remain future work.
# Checkpoint C operational controls

The native loopback server adds Operations — Simulation at `/operations`. It does not
start a run on navigation. Writes require the per-host control token plus the exact
configured local Host/Origin. Default native URL is `http://127.0.0.1:8000`; when using
a separately served development frontend, explicitly configure its exact loopback origin.
Keep one host only. Status readers remain separate from the single heavy worker.

The frozen experiment driver is `scripts/run_operational_experiment.py R04` (then R02,
R03 and authorized data faults only after admission). Use the existing backend Python
from the repository root. Resume a partial run with `--resume RUN_ID`, preserving its
configuration. Never start a second copy or overwrite accepted evidence. SQLite schema1
Checkpoint B evidence is read-only; schema2 new runs retain WAL/FULL durability. Backups
and restores preserve original logical identities in a fresh physical generation.
Pause/stop acts at safe boundaries; close the server gracefully to checkpoint its worker.

Review reports027–029, ADR029 and the Phase06 plan before a large run. Conditional
storage limits are ceilings, not targets; memory/concurrency remain unchanged. No
automatic retraining, external notifications or live TLC ingestion is implemented.

Frozen failure presets use F06a/F06b/F06c/F06d for before/after ingestion/publication,
F08 for ML03h3 failure and F09c for the three late-truth deadlines. F06 exits only its
owned worker with code73 after durable pre-exit capture; confirm that exit and resume
the SAME run identity. A SQLite one-shot marker survives restore. No arbitrary fault
script/SQL is accepted over HTTP. The driver defaults to a3600s cooperative segment
(60..7200s permitted); a paused segment is partial evidence, not a completed experiment.


### Current M06.9 continuation admission

R02 remains the same paused run4462215a1cc94d7f810a00546142bb5c at2026-02-06T16Z/phase0,
131/672 origins, after a real available-memory stop. Do not recreate it or retry the
same environmental failure. V5 storage projection also exceeds the unchanged7.75GiB
90% gate; explicit readmission cannot silently raise accepted caps. Preserve DB/WAL and
alert history. Further affected execution needs suitable memory and owner resource-policy
review. Backup of paused evidence remains supported. Report028 records exact measurements;
no source/model/reference/threshold change or M06.10 authorization.


### Protocol030 resource-constrained execution

The owner-authorized fixed amendment is docs/research/030-phase06-resource-constrained-experiment-protocol.md
(committed bd8b443 before execution). The existing R02 birth configuration never changes.
Use scripts/run_resource_constrained_experiment.py primary --install-scope for its first
admitted segment; later primary segments reload the persistent scope automatically.
Normal HTTP/headless resumes also honor that scope. It stops February16 00Z at phase3,
before the original pending forecast, and finalizes only due existing windows. R02 stays
Paused, not Completed; a separate windowed publication describes primary336+auxiliary19
origins and right-censoring. Only this completed bounded boundary can be explicitly parked
under workspace ownership, with an index audit; ordinary paused reservations cannot.

The operator driver supports fixed C12/F01–F06/F08/F09c12h cases and records versioned
event-policy metadata/anchors, original legacy IDs separately, actual source head, attempt
identity and process/system diagnostics. F07 uses its dedicated real control-race harness.
No arbitrary new API path/model/config override. New fault caps2.5GiB/control2GiB are the
smallest justified quarter-GiB caps under explicit owner conditional authority; aggregate20GiB
and all memory/concurrency safeguards remain. Diagnostics use stdlib Windows counters;
summed RSS may share pages, system cache is not process-specific, tracemalloc is bounded
and adds overhead. No leak inference from available memory alone, no new dependency.

`scripts/run_resource_constrained_matrix.py` is the fixed Windows assignment supervisor,
not an application service. `--wait-primary-attempt <opaque-attempt-id>` waits for the
already managed primary segment, then continues the same R02 only if its normal pause
and resource checks permit. It verifies the derived publication before reservation
parking, runs C12 then the separate frozen cases sequentially, and performs comparisons
before proceeding. Deliberate F06 exit73 resumes the same physical run once; environmental
failures and failed gates stop the sequence without retry. Children are awaited, commands,
PIDs, exit codes and append-only fsynced progress retained; no detached worker is created.
The bounded supervisor wall window is a planning limit, not a forecast-period change.
It refuses an existing C12 attempt: continue/verify retained physical runs explicitly,
never restart the matrix to repeat controls. Completion of its execution list alone is
not M06.9 acceptance, Phase06 closure or authorization for M06.10. Other supported hosts
retain the individual operator drivers; private/tree telemetry is Windows-specific.


For an explicitly planned pause of the first matching control, use
`run_resource_constrained_matrix.py --resume-control <same-C12-run-id>` after resource
admission and verification. It accepts only the exact frozen C12 config/event policy
in planned paused state, refuses completed/resource-paused/mismatched runs, and resumes
that physical database without reinitializing source history. An already parked R02
is verified against its publication instead of stealing the control reservation.
This does not turn an unexpected resource stop into an automatic retry. Old supervisor
progress/attempts remain retained; the new supervisor records its separate identity.

Resource inventories still enumerate all configured roots afresh at every accepted
check. Cached DirEntry metadata within each walk avoids redundant Windows path-stat
calls; no persistent byte-count cache, skipped root, changed cap/margin, memory sampler
change or WAL/FULL relaxation. Logical bytes ignore symlinks/junctions as before; live
walks remain cooperative observations rather than atomic filesystem snapshots.
