# FlowCast frontend

The React and TypeScript dashboard has Explore, Forecast and Replay, Evidence and
Provenance, Operations, and Decision Allocation views. MapLibre and ECharts
assets are bundled for local use.

## Build and develop

Use Node.js 24.23.0 or a later Node 24 release and npm 11. Run these commands
from the repository root.

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
```

The FastAPI server serves the production build. Follow the
[backend operator guide](../backend/README.md) to start it with retained artifacts.
For frontend development, `npm --prefix apps/frontend run dev` starts Vite on
loopback and proxies API and health requests to the backend on port 8000.

## Verify

```powershell
npm --prefix apps/frontend run format:check
npm --prefix apps/frontend run typecheck
npm --prefix apps/frontend test
uv run --project apps/backend --locked python -B scripts/export_application_contracts.py --check
```

The checked-in TypeScript and JSON contracts come from the backend OpenAPI
export. Runtime checks validate API responses before the views use them.
The synthetic tests and contract check work without retained research data.

Browser smoke tests require the frontend build and Playwright Chromium.

```powershell
cd apps/frontend
npx playwright install chromium --only-shell
npm run test:browser
```

The browser tests use synthetic API responses and a loopback Vite preview.
Hosted CI runs these tests on Ubuntu. The
[application specification](../../docs/application-specification.md) describes
the interactions and data semantics.
