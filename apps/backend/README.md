# FlowCast local backend

The FastAPI application serves retained scientific evidence and the compiled
frontend from one loopback process. Use Python 3.12 and uv. The dashboard build
requires Node.js 24.23.0 or a later Node 24 release and npm 11. Run commands
from the repository root.

## Install and verify artifacts

```powershell
uv sync --project apps/backend --locked
```

The backend lock is separate from the scientific lock. The forecasting bundles
bind the root checkout's source and root lockfile identities. The software
installation leaves retained data and models to be supplied separately.

Import and verify an owner-authorized local artifact copy with these commands.

```powershell
uv run --project apps/backend --locked python -m flowcast_app import --source-workspace path/to/retained-artifacts
uv run --project apps/backend --locked python -m flowcast_app verify
```

Import validates digests and skips existing valid files. The catalog describes
the required observation data, frozen models, predictions, metrics, and
geography. Operations and decision views also read their retained publications.
Use `--workspace path/to/artifact-workspace` to select an alternate artifact
workspace, or `--config path/to/config.json` for local server settings.

## Serve the dashboard

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Open [the dashboard](http://127.0.0.1:8000) or
[the OpenAPI UI](http://127.0.0.1:8000/docs). Use Ctrl+C to stop the server.
`/health/live` reports process liveness and `/health/ready` reports artifact
readiness. Use the retained replay and completed-experiment endpoints to inspect
saved results. Forecast and single-epoch allocation computation are explicit
requests with bounded inputs.

See the [API specification](../../docs/api-specification.md), the
[frontend guide](../frontend/README.md), and the
[reproduction guide](../../docs/reproduction-guide.md).
