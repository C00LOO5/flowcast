import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';
import type { RunDescriptor } from '../../src/api/contracts';

const operational = (data: unknown) => ({
  schema_version: 'phase06-operations-api-v1',
  simulation: true,
  request_id: 'remediation-fixture',
  generated_at_utc: '2026-12-06T00:00:00Z',
  mode: 'operational_simulation',
  data,
  meta: { row_count: Array.isArray(data) ? data.length : 1 },
});
const run: RunDescriptor = {
  run_id: 'isolated-polling',
  state: 'running',
  reason: null,
  state_revision: 2,
  phase: 7,
  simulated_now_utc: '2026-02-10T00:00:00Z',
  configuration: {
    start: 1770613200000000,
    end: 1771218000000000,
    model_version: 'full-2025',
    scenario: 'none',
    seed: 6004,
  },
  provenance: { catalog: 'isolated-browser-fixture' },
  summary: { counts: {}, read_only: false },
};

test('transient503 and manual recovery keep one polling loop; visibility and unmount cancel it', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (r) => r.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (r) => r.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/observations?*', (r) =>
    r.fulfill({ json: envelope([], 'observations') }),
  );
  let polls = 0,
    active = 0,
    maximumActive = 0;
  await page.route('**/api/v1/operations/**', async (route) => {
    const path = new URL(route.request().url()).pathname;
    if (path.endsWith('/control-context'))
      return route.fulfill({ json: operational({ control_token: 'fixture', capabilities: [] }) });
    if (path.endsWith('/runs')) return route.fulfill({ json: operational([run]) });
    polls++;
    active++;
    maximumActive = Math.max(maximumActive, active);
    try {
      await new Promise((resolve) => setTimeout(resolve, 50));
      if (polls === 2)
        return await route.fulfill({
          status: 503,
          json: { error: { message: 'Controlled transient503' } },
        });
      return await route.fulfill({ json: operational(run) });
    } finally {
      active--;
    }
  });
  await page.goto('/operations');
  await page.getByLabel('Operational run').selectOption(run.run_id);
  await expect(page.getByRole('alert')).toContainText('Controlled transient503', { timeout: 5000 });
  await expect.poll(() => polls, { timeout: 5000 }).toBe(3);
  await expect(page.getByRole('alert')).toHaveCount(0);
  await page.getByRole('button', { name: 'Refresh status', exact: true }).click();
  await page.getByRole('button', { name: 'Refresh status', exact: true }).click();
  await expect.poll(() => active).toBe(0);
  const manual = polls;
  await expect.poll(() => polls, { timeout: 4000 }).toBe(manual + 1);
  expect(maximumActive).toBe(1);
  await page.evaluate(() => {
    Object.defineProperty(document, 'hidden', { value: true, configurable: true });
    document.dispatchEvent(new Event('visibilitychange'));
  });
  await expect.poll(() => active).toBe(0);
  const hidden = polls;
  await page.waitForTimeout(2200);
  expect(polls).toBe(hidden);
  await page.evaluate(() => {
    Object.defineProperty(document, 'hidden', { value: false, configurable: true });
    document.dispatchEvent(new Event('visibilitychange'));
  });
  await expect.poll(() => polls).toBe(hidden + 1);
  await page.getByRole('button', { name: '01Explore', exact: true }).click();
  const unmounted = polls;
  await page.waitForTimeout(2200);
  expect(polls).toBe(unmounted);
});

test('out-of-order window publications produce chronological latest-revision chart data', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (r) => r.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (r) => r.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/operations/**', async (route) => {
    const url = new URL(route.request().url()),
      path = url.pathname;
    if (path.endsWith('/control-context'))
      return route.fulfill({ json: operational({ control_token: 'fixture', capabilities: [] }) });
    if (path.endsWith('/runs'))
      return route.fulfill({ json: operational([{ ...run, state: 'paused' }]) });
    if (path.endsWith('/alerts')) return route.fulfill({ json: operational([]) });
    if (path.endsWith('/metrics')) {
      const family = url.searchParams.get('family'),
        model = url.searchParams.get('model');
      const row = (end: number, sequence: number, current: number | null, final: boolean) => ({
        identity: `${model}-${end}`,
        sequence,
        payload: {
          query: { family, model, end },
          current,
          final,
          reason: current === null ? 'insufficient_support' : null,
          support: { rows: 263, hours: 168 },
        },
      });
      return route.fulfill({
        json: operational(
          family === 'error'
            ? [
                row(1770768000000000, 10, 4, false),
                row(1770595200000000, 30, 2, true),
                row(1770681600000000, 20, null, true),
                row(1770595200000000, 5, 9, false),
              ]
            : [],
        ),
      });
    }
    return route.fulfill({ json: operational({ ...run, state: 'paused' }) });
  });
  await page.goto('/operations');
  await page.getByLabel('Operational run').selectOption(run.run_id);
  await page.getByRole('button', { name: 'Load monitoring and alerts' }).click();
  const chart = page.locator('.operations-view .time-chart');
  await expect(chart).toBeVisible();
  // Inspect the actual React option passed to the existing chart, without a product debug API.
  const series = await chart.evaluate((element) => {
    type Fiber = {
      memoizedProps?: {
        option?: { series: { name: string; connectNulls: boolean; data: (number | null)[][] }[] };
      };
      return?: Fiber;
    };
    const key = Object.keys(element).find((key) => key.startsWith('__reactFiber$'))!;
    let node = (element as unknown as Record<string, Fiber>)[key];
    while (node && !node.memoizedProps?.option) node = node.return;
    return node?.memoizedProps?.option?.series;
  });
  expect(series).toHaveLength(2);
  for (const model of series!) {
    expect(model.connectNulls).toBe(false);
    expect(model.data).toEqual([
      [1770595200000, 2],
      [1770681600000, null],
      [1770768000000, 4],
    ]);
  }
  await expect(page.getByText('insufficient support', { exact: false }).first()).toBeVisible();
});
