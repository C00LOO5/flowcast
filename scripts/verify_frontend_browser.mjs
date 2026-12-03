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
const integrated = process.env.FLOWCAST_INTEGRATED === '1';
const baseURL = integrated ? 'http://127.0.0.1:8000' : 'http://127.0.0.1:4173';
const resources = resolve(evidence, `${prefix}-server-resources.json`);
await writeFile(resources.replace('.json', '.stop'), 'run');
const log = createWriteStream(resolve(evidence, `${prefix}-server.log`));
const backend = spawn(resolve(root, 'apps/backend/.venv/Scripts/python.exe'), ['-B', 'scripts/run_application_server.py', '--port', '8000', '--report', resources], { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
backend.stdout.pipe(log, { end: false }); backend.stderr.pipe(log, { end: false });
const frontend = integrated ? undefined : spawn(process.execPath, ['node_modules/vite/bin/vite.js', 'preview', '--host', '127.0.0.1', '--port', '4173', '--strictPort'], { cwd: resolve(root, 'apps/frontend'), stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
if (frontend) { frontend.stdout.pipe(log, { end: false }); frontend.stderr.pipe(log, { end: false }); }
const report = { captured_at_utc: new Date().toISOString(), revision: process.env.FLOWCAST_REVISION ?? 'working tree', prefix, integrated, frontendServerSpawned:!!frontend, baseURL, browser: '', screenshots: [], screenshotContext: [], requests: [], externalRequests: [], consoleErrors: [], pageErrors: [], webSockets:[], viewports: [], observations: {}, identities: {}, heapSnapshots: [], interactions:{} };
let browser;
try {
  for (const url of ['http://127.0.0.1:8000/health/ready', baseURL+'/']) {
    let ready = false;
    for (let i = 0; i < 120; i++) { try { const r = await fetch(url); if (r.ok) { ready = true; break; } } catch {} await pause(500); }
    assert(ready, `Local server did not become ready: ${url}`);
  }
  browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); report.browser = browser.version();
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, serviceWorkers: 'block' });
  await context.route('**/*', route => {
    const url = route.request().url();
    if (/^https?:/.test(url) && !url.startsWith(baseURL+'/')) { report.externalRequests.push(url); return route.abort(); }
    return route.continue();
  });
  const page = await context.newPage();
  const cdp = await context.newCDPSession(page); await cdp.send('Performance.enable');
  page.on('console', message => { if (message.type() === 'error') report.consoleErrors.push(message.text()); });
  page.on('pageerror', error => report.pageErrors.push(error.message));
  page.on('websocket', socket => report.webSockets.push(socket.url()));
  page.on('response', r => { report.requests.push({ url: r.url(), status: r.status() });
    if (r.url().endsWith('/api/v1/catalog')) void r.json().then(v=>{report.identities.catalog_sha256=v.data.catalog_sha256;}).catch(()=>{});
    if (r.url().endsWith('/api/v1/zones/geometry')) void r.json().then(v=>{report.identities.geometry={version:v.geometry_version,derived_sha256:v.derived_sha256,source_sha256:v.source_sha256,features:v.features.length};}).catch(()=>{});
  });
  const screenshot = async name => { const path = resolve(evidence, `${prefix}-${name}.png`); await page.evaluate(()=>window.scrollTo(0,0));await pause(150); await page.screenshot({ path, fullPage: true }); report.screenshots.push(path); report.screenshotContext.push({name, captured_at_utc:new Date().toISOString(),viewport:page.viewportSize(), heading:await page.locator('h1').textContent()}); const metrics=await cdp.send('Performance.getMetrics');report.heapSnapshots.push({name,...Object.fromEntries(metrics.metrics.filter(m=>m.name.startsWith('JSHeap')).map(m=>[m.name,m.value]))}); };
  const refinementViews = async name => {
    if (process.env.FLOWCAST_REFINEMENT !== '1') return;
    if (process.env.FLOWCAST_REFINEMENT_VIEWS && !process.env.FLOWCAST_REFINEMENT_VIEWS.split(',').includes(name)) return;
    for (const [width,height] of [[1920,1080],[1440,900],[1366,768],[390,844]]) {
      await page.setViewportSize({width,height});await pause(250);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth), `${name}: overflow at ${width}`);
      const typography=await page.evaluate(()=>({body:getComputedStyle(document.body).fontSize,root:getComputedStyle(document.documentElement).fontSize,zoom:getComputedStyle(document.body).zoom,visualScale:visualViewport.scale,devicePixelRatio,control:document.querySelector('main select,input') ? getComputedStyle(document.querySelector('main select,input')).fontSize:null}));
      assert.equal(typography.body,'15px');assert.equal(typography.root,'16px');assert.equal(typography.zoom,'1');assert.equal(typography.visualScale,1);assert.equal(typography.devicePixelRatio,1);
      report.viewports.push({name,width,height,typography});
      await page.evaluate(()=>window.scrollTo(0,0));await pause(100);
      const label=`${name}-${width}x${height}`;
      const path=resolve(evidence,`${prefix}-${label}-viewport.png`);
      await page.screenshot({path,fullPage:false});report.screenshots.push(path);report.screenshotContext.push({name:label+'-viewport',captured_at_utc:new Date().toISOString(),viewport:page.viewportSize(),zoom:100,heading:await page.locator('h1').textContent()});
      await screenshot(label+'-full');
      if(name==='forecast'||name==='replay') {
        const path=resolve(evidence,`${prefix}-${label}-comparison.png`);
        await page.locator('.series-panel').screenshot({path});report.screenshots.push(path);report.screenshotContext.push({name:label+'-comparison',captured_at_utc:new Date().toISOString(),viewport:page.viewportSize(),zoom:100});
      }
    }
    await page.setViewportSize({width:1440,height:900});await pause(200);
  };
  const initialStart=performance.now();await page.goto(baseURL+'/');
  await page.locator('.map-frame[data-render-state="ready"]').waitFor({ timeout: 60000 });
  await page.locator('.time-chart canvas').waitFor();report.interactions.initialMapAndChartReadyMs=performance.now()-initialStart; await pause(700);
  assert.equal(await page.locator('.map-frame').getAttribute('data-zone-count'), '263');
  assert.equal(await page.getByRole('group', { name: 'Select a mapped zone' }).getByRole('button').count(), 263);
  report.viewports.push({ width: 1440, height: 1000 });
  report.observations.initialHour = await page.locator('.map-panel .tag').textContent();
  await screenshot('explore-desktop');await refinementViews('explore');
  const mapElement=await page.locator('.map-canvas').elementHandle(),chartElement=await page.locator('.time-chart').elementHandle();
  let actionStart=performance.now();await page.getByLabel('Search zones').fill('Newark');await page.getByRole('group',{name:'Select a mapped zone'}).getByRole('button').first().waitFor();report.interactions.zoneFilterAutomationMs=performance.now()-actionStart;
  actionStart=performance.now();await page.getByRole('group', { name: 'Select a mapped zone' }).getByRole('button', { name: /Newark/ }).click();await page.locator('.series-panel .loading').waitFor({state:'hidden'});report.interactions.zoneHistoryAutomationMs=performance.now()-actionStart;
  await page.getByLabel('Search zones').fill('');
  if (process.env.FLOWCAST_POINTER_CHECK === '1') {
    const box=await page.locator('.map-canvas').boundingBox();let inspected='';
    for (const [x,y] of [[.5,.4],[.5,.5],[.55,.45],[.6,.5],[.45,.65]]) {
      await page.mouse.move(box.x+box.width*x,box.y+box.height*y);await pause(80);
      if (await page.locator('.map-hover').count()) {inspected=await page.locator('.map-hover').evaluate(e=>e.firstChild.textContent.trim());if(inspected!=='Newark Airport') {await page.mouse.click(box.x+box.width*x,box.y+box.height*y);break;}}
    }
    assert(inspected&&inspected!=='Newark Airport');
    await page.getByRole('heading',{name:inspected,exact:true}).waitFor();report.observations.mapHoverAndClick=inspected;
    await page.getByRole('group',{name:'Select a mapped zone'}).getByRole('button',{name:/Newark Airport/}).click();
  }
  actionStart=performance.now();await page.getByLabel('Observation hour · UTC').fill('2025-11-02T05:00');
  await page.getByRole('button', { name: 'Explore hour', exact: true }).click();
  await page.getByText('Unavailable · Repeated New York hour; observation unavailable', { exact: true }).waitFor({ timeout: 30000 });
  report.interactions.hourQueryToAvailabilityMs=performance.now()-actionStart;
  assert(await mapElement.evaluate(e=>e.isConnected));assert(await chartElement.evaluate(e=>e.isConnected));report.observations.persistentMapAndChart=true;
  await screenshot('missing-dst');await refinementViews('missing-dst');
  report.observations.missing = await page.locator('.availability').textContent();
  await page.setViewportSize({ width: 390, height: 844 }); await pause(400); report.viewports.push({ width: 390, height: 844 });
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); await screenshot('explore-narrow');
  if (process.env.FLOWCAST_NARROW_FORECAST === '1') {
    await page.getByRole('button',{name:'Forecast and Replay',exact:false}).click();
    await page.getByLabel('Origin hour · UTC').fill('2026-01-02T03:00');
    await page.getByLabel('Independent U01 h1 interval').check();
    await page.getByRole('button',{name:'Load retained replay',exact:true}).click();
    await page.locator('.forecast-grid .map-frame[data-render-state="ready"]').waitFor();
    await page.locator('.series-panel .time-chart canvas').waitFor();
    await page.locator('.series-panel .loading').waitFor({state:'hidden'});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await pause(500);await screenshot('forecast-narrow');
    await page.setViewportSize({width:1440,height:1000});await pause(300);await screenshot('forecast-layout-desktop');
  }
  if (process.env.FLOWCAST_FULL_VIEWS === '1') {
    await page.setViewportSize({width:1440,height:1000});
    await page.getByRole('button',{name:'Forecast and Replay',exact:false}).click();
    await page.getByLabel('Origin hour · UTC').fill('2026-01-02T03:00');
    await page.getByRole('button',{name:'Load retained replay',exact:true}).click();
    await page.locator('.forecast-grid .map-frame[data-render-state="ready"]').waitFor();
    await page.locator('.series-panel .time-chart canvas').waitFor();
    await page.getByRole('combobox',{name:'Inspect zone',exact:true}).selectOption('161');
    await page.locator('.series-panel .loading').waitFor({state:'hidden'});
    await page.getByRole('button',{name:'Load actual comparison'}).click();
    await page.getByText('Actuals: queried separately.',{exact:false}).waitFor();
    await pause(500); await screenshot('retained-replay');await refinementViews('replay');
    await page.getByRole('button',{name:'Computed inference',exact:true}).click();
    await page.getByLabel('Request all four direct horizons').check();
    await page.getByLabel('Independent U01 h1 interval').check();
    let computations=0;
    page.on('request',r=>{if(r.url().endsWith('/api/v1/forecasts')) {computations++;report.observations.computedRequest=r.postDataJSON();}});
    assert.equal(computations,0);
    actionStart=performance.now();await page.getByRole('button',{name:'Compute forecast',exact:true}).click();
    await page.getByRole('heading',{name:'One origin · direct-horizon points'}).waitFor({timeout:60000});
    report.interactions.coldMultiHorizonSubmitToResultMs=performance.now()-actionStart;
    await page.locator('.series-panel .loading').waitFor({state:'hidden'});
    assert.equal(computations,1);
    await page.getByRole('button',{name:'Load actual comparison'}).click();
    await page.getByText('Actuals: queried separately.',{exact:false}).waitFor();
    await pause(600);await screenshot('forecast-desktop');await refinementViews('forecast');
    await page.getByText('Prediction diagnostics, target availability and provenance',{exact:true}).click();
    await page.getByRole('heading',{name:'U01 · independent h1 quantiles'}).waitFor();
    await screenshot('forecast-diagnostics');
    await page.getByRole('combobox',{name:'Displayed horizon',exact:true}).selectOption('3');
    await page.getByLabel('Request all four direct horizons').uncheck();
    assert(await page.getByLabel('Independent U01 h1 interval').isDisabled());assert.equal(computations,1);
    await page.getByRole('button',{name:'Evidence and Provenance',exact:false}).click();
    await page.getByRole('combobox',{name:'Evidence horizon',exact:true}).selectOption('1');
    await page.locator('.evidence-chart .time-chart canvas').waitFor();
    await page.locator('.evidence-panel .loading').waitFor({state:'hidden'});
    await pause(500);await screenshot('evidence-desktop');await refinementViews('evidence');
    await page.getByRole('combobox',{name:'Evidence experiment',exact:true}).selectOption('validation-2025');
    await page.getByRole('combobox',{name:'Uncertainty aggregation',exact:true}).selectOption('macro');
    await page.getByText('Six validation macro-pinball fields',{exact:false}).waitFor();
    assert.equal(await page.getByRole('button',{name:'Validation supplement ↗'}).count(),6);
    await page.getByRole('button',{name:'Validation supplement ↗'}).first().click();
    await page.getByRole('dialog').waitFor();await page.getByRole('dialog').getByText('validation-supplement',{exact:true}).first().waitFor();await screenshot('provenance');
    await page.keyboard.press('Escape');await screenshot('validation-supplement');
    await page.setViewportSize({width:390,height:844});await pause(400);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await screenshot('evidence-narrow');
    report.observations.computations=computations;
  }
  report.observations.runtimeResources = await page.evaluate(() => performance.getEntriesByType('resource').map(e => ({ name: e.name, duration: e.duration, transferSize: e.transferSize, encodedBodySize: e.encodedBodySize })));
  report.observations.browserMemoryQualification = 'CDP main-renderer JS heap snapshots only; not full browser RSS or a true peak, excludes worker/native/WebGL allocations.';
  if (integrated) {
    for (const path of ['/explore','/forecast','/evidence']) {const r=await page.request.get(baseURL+path);assert.equal(r.status(),200);}
    for (const path of ['/api/v1/not-found','/assets/not-found.js','/data/raw/taxi_zone_lookup.csv','/arbitrary']) {const r=await page.request.get(baseURL+path);assert.equal(r.status(),404);assert((await r.json()).error);}
    await page.goto(baseURL+'/evidence');await page.getByRole('heading',{level:1,name:'Evidence and Provenance'}).waitFor();
    await page.goBack();
  }
  assert.deepEqual(report.externalRequests, []); assert.deepEqual(report.webSockets,[]); assert.deepEqual(report.pageErrors, []); assert.deepEqual(report.consoleErrors, []);
  report.status = 'passed';
} catch (error) { report.status = 'failed'; report.failure = error.stack; throw error; }
finally {
  if (browser) await browser.close();
  await writeFile(resources.replace('.json', '.stop'), 'stop');
  await Promise.race([new Promise(done => backend.once('exit', done)), pause(30000, undefined, { ref: false })]);
  if (backend.exitCode === null) backend.kill();
  frontend?.kill(); log.end();
  await writeFile(resolve(evidence, `${prefix}-browser.json`), JSON.stringify(report, null, 2));
}
console.log(`Actual browser verification: ${report.status}; screenshots ${report.screenshots.length}`);
