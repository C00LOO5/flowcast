# FlowCast frontend

Standalone React/TypeScript/Vite application. Node **24.23.0** is the verification
baseline (`.node-version`, engines24.x); npm11.x, exact package versions and package-lock
are committed. System Node26 was left untouched; local verification uses an isolated
Node24 runtime under ignored data/tmp/phase05-node24. No Python lock is changed.

From the repository root, with Node24/npm11 on PATH:

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run dev
npm --prefix apps/frontend run typecheck
npm --prefix apps/frontend test
npm --prefix apps/frontend run build
```

Vite binds127.0.0.1 and proxies /api and /health to the loopback backend on8000. Start
the backend using its [operator guide](../backend/README.md). Production integration
comes in M05.9; Vite is a development server, not a public deployment.

Contracts come from actual `create_app().openapi()` using the small maintained exporter:

```powershell
apps/backend/.venv/Scripts/python.exe -B scripts/export_application_contracts.py
apps/backend/.venv/Scripts/python.exe -B scripts/export_application_contracts.py --check
```

Generated TypeScript and JSON schemas are tracked; runtime API validation checks required
fields, shapes, unions/enums and finite numeric types before typed consumers receive data.
Untyped catalog metadata has its own explicit runtime shape. Tests verify malformed data,
null/zero, errors and cancellation/generation guards. Contract checks require the backend
software environment, not retained scientific artifacts. No large code-generation system.

Browser tests use synthetic API responses, not ignored publications or downloads:

```powershell
npx --prefix apps/frontend playwright install chromium --only-shell
npm --prefix apps/frontend run test:browser
```

Playwright uses a compiled Vite preview on127.0.0.1:4173 and one browser worker.
The software-rendered WebGL arguments support CPU-first local testing. Browser installation
is a separate setup operation. Local browser files/evidence stay ignored and are never
redistributed. Real-artifact visual verification is separate from mocked browser tests.
