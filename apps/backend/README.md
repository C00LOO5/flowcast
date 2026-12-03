# Local backend

Checkpoint B implements the historical API. The frontend is a later checkpoint.
Read the [API contracts](../../docs/api-specification.md) and
[verification report](../../docs/research/021-phase05-backend-verification.md).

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

Browse `http://127.0.0.1:8000/docs` for the local OpenAPI UI. Product routes use `/api/v1`;
`/health/live` and `/health/ready` are separate. One Uvicorn process binds loopback;
Ctrl+C stops it and closes the model cache. Do not expose this service publicly.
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
verification tools, not normal CI tasks. They perform no fits. Development frontend
proxy/build and serving a compiled frontend belong to Checkpoint C. Containers remain
deferred. No frontend or externally hosted deployment is included here.
