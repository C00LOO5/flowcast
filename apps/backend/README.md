# FlowCast local backend

One FastAPI process serves both the compiled React dashboard and the retained scientific evidence on loopback (`127.0.0.1`). You need Python 3.12 and `uv`. Building the dashboard also needs Node.js 24.23.0 (or a later Node 24 release) and npm 11. Run all commands below from the repository root.

## Install and verify artifacts

```powershell
uv sync --project apps/backend --locked
```

The backend lockfile is kept separate from the scientific lockfile, because the forecasting bundles pin the root checkout's source files and root `uv.lock`. Data, trained models, and completed publications are supplied separately.

To import a local copy of the retained artifacts and verify it against the catalog:

```powershell
uv run --project apps/backend --locked python -m flowcast_app import --source-workspace path/to/retained-artifacts
uv run --project apps/backend --locked python -m flowcast_app verify
```

Import checks file digests and skips files that are already valid. The catalog lists the observation data, frozen models, predictions, metrics, and geography files; the Operations and Decisions views also read their retained publications. Pass `--workspace path/to/artifact-workspace` to point at a different artifact folder, or `--config path/to/config.json` for local server settings.

## Run the server

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Open [the dashboard](http://127.0.0.1:8000) or [the OpenAPI docs](http://127.0.0.1:8000/docs), and stop the server with Ctrl+C.

- `/health/live` checks whether the process is up.
- `/health/ready` checks whether required artifacts are ready.
- Saved results live under the retained replay and completed-experiment endpoints.
- On-demand forecasting and single-epoch capacity allocation only run on explicit requests with bounded inputs.

See the [API specification](../../docs/api-specification.md), the [frontend guide](../frontend/README.md), and the [reproduction guide](../../docs/reproduction-guide.md).
