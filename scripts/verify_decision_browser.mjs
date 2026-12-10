/** Actual backend, accepted geometry and retained November parity. No final evaluation. */
import { chromium } from '../apps/frontend/node_modules/playwright-core/index.mjs';
import { spawn } from 'node:child_process';
import { createWriteStream } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';
import assert from 'node:assert/strict';

const root = resolve(import.meta.dirname, '..');
const evidence = resolve(root, 'data/processed/phase07c-verification-v1');
const out = resolve(evidence, process.env.FLOWCAST_DECISION_BROWSER_ID ?? 'browser-real-01');
await mkdir(out);
const resources = resolve(out, 'server-resources.json');
await writeFile(resources.replace('.json', '.stop'), 'run', { flag: 'wx' });
const log = createWriteStream(resolve(out, 'server.log'), { flags: 'wx' });
const backend = spawn(resolve(root, 'apps/backend/.venv/Scripts/python.exe'),
  ['-B', resolve(evidence, 'run-browser-server.py'), '--report', resources],
  { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
backend.stdout.pipe(log, { end: false }); backend.stderr.pipe(log, { end: false });
const report = { actualBackend: true, finalEvaluationExecuted: false, computations: 0,
  specializedApplicationVerificationCalls: 0, realReferenceSolverCalls: 0,
  screenshots: [], externalRequests: [], pageErrors: [], consoleErrors: [], parity: [], viewportChecks: [] };
let browser;
try {
  let ready = false;
  for (let i = 0; i < 100; i++) {
    try { if ((await fetch('http://127.0.0.1:8000/health/ready')).ok) { ready = true; break; } } catch {}
    await pause(500);
  }
  assert(ready, 'Actual application did not become ready');
  browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  page.on('pageerror', error => report.pageErrors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') report.consoleErrors.push(message.text()); });
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    if (!['127.0.0.1', 'localhost'].includes(url.hostname)) {
      report.externalRequests.push(url.href); return route.abort();
    }
    if (url.pathname === '/api/v1/decisions/compute') report.computations++;
    return route.continue();
  });
  await page.goto('http://127.0.0.1:8000/decisions');
  await page.getByRole('button', { name: 'Compute allocation', exact: true }).waitFor();
  await page.waitForFunction(() => !document.querySelector('button.primary')?.disabled);
  assert.equal(report.computations, 0, 'Opening the view launched compute');
  await page.getByLabel('Forecast model version').selectOption('original-2025-jan-aug');
  await page.getByLabel('Decision origin hour · UTC').fill('2025-11-03T04:00');
  const computation = page.waitForResponse(response => response.url().endsWith('/api/v1/decisions/compute'));
  await page.getByRole('button', { name: 'Compute allocation', exact: true }).click();
  const response = await computation; const payload = await response.json();
  assert.equal(response.status(), 200, JSON.stringify(payload));
  await writeFile(resolve(out, 'computed-response.json'), JSON.stringify(payload, null, 2), { flag: 'wx' });
  assert.equal(payload.data.decisions.length, 7); assert.deepEqual(payload.data.failures, {});
  report.specializedApplicationVerificationCalls = payload.data.decisions.filter(row => row.method === 'exact_marginal').length;
  assert.equal(report.specializedApplicationVerificationCalls, 4);
  await page.locator('.map-frame[data-render-state="ready"]').waitFor();
  assert.equal(await page.locator('.map-frame').getAttribute('data-zone-count'), '263');
  await page.getByRole('button', { name: 'Load retrospective comparison', exact: true }).click();
  await page.getByText('Completed retrospective evaluation loaded.', { exact: false }).waitFor();
  for (const decision of payload.data.decisions) {
    const params = new URLSearchParams({ start_utc: '2025-11-03T04:00:00Z', end_utc: '2025-11-03T05:00:00Z', policy_id: decision.physical_policy_id, limit: '263' });
    const result = await page.request.get(`http://127.0.0.1:8000/api/v1/decisions/experiments/development/results?${params}`);
    assert.equal(result.status(), 200); const retained = (await result.json()).data;
    assert.equal(retained.total_selected_rows, 263);
    assert.equal(retained.rows[0].decision_id, decision.decision_id);
    assert.deepEqual(retained.rows.map(row => row.allocation), decision.allocation);
    assert.equal(retained.rows[0].planning_objective.numerator, decision.planning_objective.numerator);
    assert.equal(retained.rows[0].evaluation.comparison_reason, 'included');
    assert(retained.rows[0].evaluation.totals !== null);
    report.parity.push({ policy: decision.physical_policy_id, canonicalID: decision.decision_id, allocationExact: true, objectiveExact: true });
  }
  for (const [width, height] of [[1920, 1080], [1440, 900], [1366, 768], [390, 844]]) {
    await page.setViewportSize({ width, height }); await page.evaluate(() => window.scrollTo(0, 0));
    await pause(150);
    const dimensions = await page.evaluate(() => ({ width: innerWidth, height: innerHeight, scrollWidth: document.documentElement.scrollWidth, zoom: getComputedStyle(document.body).zoom, font: getComputedStyle(document.body).fontSize }));
    assert(dimensions.scrollWidth <= width, JSON.stringify(dimensions)); assert.equal(dimensions.zoom, '1');
    const path = resolve(out, `decisions-${width}x${height}.png`);
    await page.screenshot({ path, fullPage: true }); report.screenshots.push(path);
    await page.locator('.map-frame').screenshot({ path: resolve(out, `allocation-map-${width}.png`) });
    report.viewportChecks.push(dimensions);
  }
  assert.equal(report.computations, 1); assert.deepEqual(report.externalRequests, []);
  assert.deepEqual(report.pageErrors, []); assert.deepEqual(report.consoleErrors, []);
  report.passed = true;
} catch (error) {
  report.passed = false; report.failure = error.stack; process.exitCode = 1;
} finally {
  await browser?.close();
  await writeFile(resources.replace('.json', '.stop'), 'stop');
  if (backend.exitCode === null) await new Promise(resolve => backend.once('exit', resolve));
  log.end();
  await writeFile(resolve(out, 'browser-report.json'), JSON.stringify(report, null, 2), { flag: 'wx' });
  console.log(JSON.stringify(report, null, 2));
}
