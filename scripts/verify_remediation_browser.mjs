/** Targeted M1/L4 real-artifact rendering, no inference or audit rerun. */
import {chromium} from '../apps/frontend/node_modules/playwright-core/index.mjs';
import {spawn} from 'node:child_process';
import {mkdir,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {setTimeout as pause} from 'node:timers/promises';
import assert from 'node:assert/strict';
const out=resolve('data/processed/phase05-targeted-remediation-v1');await mkdir(out,{recursive:true});
const resources=resolve(out,'browser-server-resources.json');await writeFile(resources.replace('.json','.stop'),'run');
const server=spawn(resolve('apps/backend/.venv/Scripts/python.exe'),['-B','scripts/run_application_server.py','--port','8000','--report',resources],{cwd:process.cwd(),windowsHide:true,stdio:'ignore'});
const report={captured_utc:new Date().toISOString(),revision:'b011d9f plus targeted remediation working tree',external:[],errors:[],screenshots:[],computedRequests:0};let browser;
try {
 for(let i=0;i<120;i++){try{if((await fetch('http://127.0.0.1:8000/health/ready')).ok)break;}catch{}await pause(500);}
 browser=await chromium.launch({headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});report.browser=browser.version();
 const context=await browser.newContext({viewport:{width:1440,height:900},serviceWorkers:'block'});
 await context.route('**/*',r=>{if(/^https?:/.test(r.request().url())&&!r.request().url().startsWith('http://127.0.0.1:8000/')){report.external.push(r.request().url());return r.abort();}return r.continue();});
 const page=await context.newPage();page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});page.on('request',r=>{if(r.url().endsWith('/api/v1/forecasts'))report.computedRequests++;});
 const capture=async(name,region)=>{for(const [width,height] of [[1440,900],[390,844]]){await page.setViewportSize({width,height});await pause(250);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));for(const fullPage of [false,true]){await page.evaluate(()=>scrollTo(0,0));const path=resolve(out,`${name}-${width}-${fullPage?'full':'viewport'}.png`);await page.screenshot({path,fullPage});report.screenshots.push({path,viewport:{width,height},zoom:100,time:new Date().toISOString()});}if(region){const path=resolve(out,`${name}-${width}-detail.png`);await region.screenshot({path});report.screenshots.push({path,viewport:{width,height},zoom:100});}}await page.setViewportSize({width:1440,height:900});};
 await page.goto('http://127.0.0.1:8000/evidence');
 await page.getByRole('combobox',{name:'Evidence experiment',exact:true}).selectOption('A-2025');
 const crossing=page.getByRole('region',{name:'Raw crossing population comparison'});
 await crossing.getByText('11,678 / 385,295',{exact:true}).waitFor();await crossing.getByText('11,593 / 384,769',{exact:true}).waitFor();
 await capture('evidence-crossings-A',crossing);
 await page.getByRole('button',{name:'Forecast and Replay',exact:false}).click();
 await page.getByLabel('Retained evidence').selectOption('B-2026');
 await page.getByLabel('Origin hour · UTC').fill('2026-03-31T12:00');
 await page.getByLabel('Request all four direct horizons').check();
 await page.getByRole('button',{name:'Load retained replay',exact:true}).click();
 await page.getByText('Some retained horizons are unavailable',{exact:true}).waitFor();
 await page.locator('.forecast-grid .map-frame[data-render-state="ready"]').waitFor();
 await page.locator('.series-panel .time-chart canvas').waitFor();
 await capture('replay-mixed-boundary',page.locator('.notice').filter({hasText:'Some retained horizons are unavailable'}));
 assert.equal(report.computedRequests,0);assert.deepEqual(report.external,[]);assert.deepEqual(report.errors,[]);report.status='passed';
} catch(e){report.status='failed';report.failure=e.stack;throw e;}
finally{await browser?.close();await writeFile(resources.replace('.json','.stop'),'stop');await Promise.race([new Promise(r=>server.once('exit',r)),pause(15000)]);if(server.exitCode===null)server.kill();await writeFile(resolve(out,'browser.json'),JSON.stringify(report,null,2));}
console.log(`Targeted real browser: ${report.status}; ${report.screenshots.length} captures; no computed inference`);
