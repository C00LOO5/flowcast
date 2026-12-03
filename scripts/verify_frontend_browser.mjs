/** Bounded actual-artifact browser evidence. No mocked API, fitting or external assets. */
import { chromium } from '../apps/frontend/node_modules/playwright-core/index.mjs';
import { spawn } from 'node:child_process';
import { mkdir, writeFile, readFile } from 'node:fs/promises';
import { createWriteStream } from 'node:fs';
import { resolve } from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';
import assert from 'node:assert/strict';

const root = resolve(import.meta.dirname, '..');
const evidence = resolve(root, 'data/processed/phase05-frontend-verification-v1');
await mkdir(evidence, { recursive: true });
const prefix = process.env.FLOWCAST_EVIDENCE_PREFIX ?? 'm057';
const resources = resolve(evidence, `${prefix}-server-resources.json`);
await writeFile(resources.replace('.json', '.stop'), 'run');
const log = createWriteStream(resolve(evidence, `${prefix}-server.log`));
const backend = spawn(resolve(root, 'apps/backend/.venv/Scripts/python.exe'), ['-B', 'scripts/run_application_server.py', '--port', '8000', '--report', resources], { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
backend.stdout.pipe(log, { end: false }); backend.stderr.pipe(log, { end: false });
const frontend = spawn(process.execPath, ['node_modules/vite/bin/vite.js', 'preview', '--host', '127.0.0.1', '--port', '4173', '--strictPort'], { cwd: resolve(root, 'apps/frontend'), stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
frontend.stdout.pipe(log, { end: false }); frontend.stderr.pipe(log, { end: false });
const report = { revision: process.env.FLOWCAST_REVISION ?? 'working tree', prefix, browser: '', screenshots: [], requests: [], externalRequests: [], consoleErrors: [], pageErrors: [], viewports: [], observations: {} };
let browser;
try {
  for (const url of ['http://127.0.0.1:8000/health/ready', 'http://127.0.0.1:4173/']) {
    let ready = false;
    for (let i = 0; i < 120; i++) { try { const r = await fetch(url); if (r.ok) { ready = true; break; } } catch {} await pause(500); }
    assert(ready, `Local server did not become ready: ${url}`);
  }
  browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); report.browser = browser.version();
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, serviceWorkers: 'block' });
  await context.route('**/*', route => {
    const url = route.request().url();
    if (/^https?:/.test(url) && !url.startsWith('http://127.0.0.1:4173/')) { report.externalRequests.push(url); return route.abort(); }
    return route.continue();
  });
  const page = await context.newPage();
  page.on('console', message => { if (message.type() === 'error') report.consoleErrors.push(message.text()); });
  page.on('pageerror', error => report.pageErrors.push(error.message));
  page.on('response', r => { report.requests.push({ url: r.url(), status: r.status() }); });
  const screenshot = async name => { const path = resolve(evidence, `${prefix}-${name}.png`); await page.screenshot({ path, fullPage: true }); report.screenshots.push(path); };
  await page.goto('http://127.0.0.1:4173/');
  await page.locator('.map-frame[data-render-state="ready"]').waitFor({ timeout: 60000 });
  await page.locator('.time-chart canvas').waitFor(); await pause(700);
  assert.equal(await page.locator('.map-frame').getAttribute('data-zone-count'), '263');
  assert.equal(await page.getByRole('group', { name: 'Select a mapped zone' }).getByRole('button').count(), 263);
  report.viewports.push({ width: 1440, height: 1000 });
  report.observations.initialHour = await page.locator('.map-panel .tag').textContent();
  await screenshot('explore-desktop');
  await page.getByLabel('Search zones').fill('Newark'); await page.getByRole('group', { name: 'Select a mapped zone' }).getByRole('button', { name: /Newark/ }).click();
  await page.getByLabel('Search zones').fill('');
  await page.getByLabel('Observation hour · UTC').fill('2025-11-02T05:00');
  await page.getByRole('button', { name: 'Explore hour', exact: true }).click();
  await page.getByText('Unavailable · dst_ambiguous', { exact: true }).waitFor({ timeout: 30000 });
  await screenshot('missing-dst');
  report.observations.missing = await page.locator('.availability').textContent();
  await page.setViewportSize({ width: 390, height: 844 }); await pause(400); report.viewports.push({ width: 390, height: 844 });
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); await screenshot('explore-narrow');
  report.observations.runtimeResources = await page.evaluate(() => performance.getEntriesByType('resource').map(e => ({ name: e.name, duration: e.duration, transferSize: e.transferSize, encodedBodySize: e.encodedBodySize })));
  report.observations.browserHeap = await page.evaluate(() => 'memory' in performance ? performance.memory : null);
  assert.deepEqual(report.externalRequests, []); assert.deepEqual(report.pageErrors, []); assert.deepEqual(report.consoleErrors, []);
  report.status = 'passed';
} catch (error) { report.status = 'failed'; report.failure = error.stack; throw error; }
finally {
  if (browser) await browser.close();
  await writeFile(resources.replace('.json', '.stop'), 'stop');
  await Promise.race([new Promise(done => backend.once('exit', done)), pause(30000, undefined, { ref: false })]);
  if (backend.exitCode === null) backend.kill();
  frontend.kill(); log.end();
  await writeFile(resolve(evidence, `${prefix}-browser.json`), JSON.stringify(report, null, 2));
}
console.log(`Actual browser verification: ${report.status}; screenshots ${report.screenshots.length}`);
