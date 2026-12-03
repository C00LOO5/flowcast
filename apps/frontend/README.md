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

## Explore behavior

The map uses the backend's official263-feature GeoJSON, including Newark. MapLibre's
worker is an explicit bundled local asset; no tiles, sprites, remote fonts or basemap.
Map selection and the keyboard-accessible zone list share selection with history/table.
Search/borough filters affect display only. All-zone observations are one hour/263 rows;
selected-zone history is48 hours or explicit preceding28 daily/12 monthly buckets.
Daily/monthly bounds are New York calendar midnights; UTC queries stay authoritative.

Fixed shared hourly bins: zero, >0–<10,10–<50,50–<100,100–<250,250–<500,500+.
Gray means unavailable, pale means genuine zero, faded means filtered. The same scale
is retained for forecast comparisons. Incomplete aggregated totals remain null; tables
show observed-hour support and explicitly partial subtotals. Sparse data is not interpolated.
UTC controls submit explicitly; local labels include GMT offsets and never drive arithmetic.

Prettier3.10.2 is development-only formatting tooling; `npm run format:check` checks the
hand-maintained TypeScript/JSX/CSS. Generated schema/types retain exporter formatting.
Initial real browser inspection caught a worker URL resolving to HTML; explicit local
worker bundling fixed it. Desktop1440×1000 and390×844 captures are retained locally under
data/processed/phase05-frontend-verification-v1/m057-responsive-*.png. All263 zones render,
Newark is selectable, unavailable autumn observations remain gray/null, no external
runtime requests or browser-console errors were observed in the successful check.
