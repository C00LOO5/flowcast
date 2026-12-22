# FlowCast frontend

This React and TypeScript dashboard has five views: Explore, Forecast and Replay, Evidence and Provenance, Operations, and Decision Allocation. MapLibre and ECharts assets are bundled locally so the app works without external tile or font services.

## Build and develop

You need Node.js 24.23.0 (or a later Node 24 release) and npm 11. Run these commands from the repository root:

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
```

In normal use, the FastAPI server serves the production build (see the [backend operator guide](../backend/README.md)). While working on the UI, `npm --prefix apps/frontend run dev` starts Vite on loopback and proxies API and health calls to the backend on port 8000.

## Checks and tests

```powershell
npm --prefix apps/frontend run format:check
npm --prefix apps/frontend run typecheck
npm --prefix apps/frontend test
uv run --project apps/backend --locked python -B scripts/export_application_contracts.py --check
```

The checked-in TypeScript types and JSON schemas are generated from the backend OpenAPI export, and the client validates responses at runtime before passing them to a view. The unit tests and contract check run on synthetic data and don't need retained research artifacts.

To run the Playwright smoke tests, build the frontend first and install Chromium:

```powershell
cd apps/frontend
npx playwright install chromium --only-shell
npm run test:browser
```

The browser tests run against synthetic API responses and a loopback Vite preview. Hosted CI runs them on Ubuntu. See the [application specification](../../docs/application-specification.md) for view behavior and data caveats.
