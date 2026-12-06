import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';
import type { RunDescriptor } from '../../src/api/contracts';

const operational = (data: unknown) => ({
  schema_version: 'phase06-operations-api-v1',
  simulation: true,
  request_id: 'synthetic-ui-fixture',
  generated_at_utc: '2026-12-04T00:00:00Z',
  mode: 'operational_simulation',
  data,
  meta: { row_count: Array.isArray(data) ? data.length : 1 },
});
const descriptor = (id: string): RunDescriptor => ({
  run_id: id,
  state: 'paused',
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
  provenance: { catalog: 'synthetic-fixture' },
  summary: { counts: { expected: 263, accepted: 0, predictions: 526 }, read_only: false },
});

test('simulation controls retain retry identity, show support and acknowledge without resolving', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (r) => r.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (r) => r.fulfill({ json: envelope(zones) }));
  const run = descriptor('synthetic-A');
  const commands: Record<string, unknown>[] = [];
  let acknowledged = false;
  let metricSequence = 0;
  await page.route('**/api/v1/operations/**', async (route) => {
    const url = new URL(route.request().url()),
      path = url.pathname;
    if (path.endsWith('/control-context'))
      return route.fulfill({
        json: operational({
          control_token: 'synthetic-token',
          capabilities: ['step', 'acknowledge'],
        }),
      });
    if (path.endsWith('/commands')) {
      expect(route.request().headers()['x-flowcast-control']).toBe('synthetic-token');
      commands.push(route.request().postDataJSON() as Record<string, unknown>);
      if (commands.length === 1) {
        run.state_revision = 3;
        return route.fulfill({
          status: 503,
          json: { error: { code: 'fixture_lost_reply', message: 'Synthetic lost reply' } },
        });
      }
      if (commands.length === 3)
        return route.fulfill({
          status: 409,
          json: { error: { code: 'state_conflict', message: 'Synthetic stale revision' } },
        });
      return route.fulfill({ json: operational({ state: 'paused' }) });
    }
    if (path.endsWith('/acknowledgements')) {
      acknowledged = true;
      return route.fulfill({
        json: operational({
          id: 1,
          state: 'open',
          revision: 1,
          acknowledgement: 'Reviewed',
          family: 'delivery',
          severity: 2,
          last: 1770613200000000,
        }),
      });
    }
    if (path.endsWith('/metrics')) {
      const family = url.searchParams.get('family');
      metricSequence++;
      return route.fulfill({
        json: operational([
          {
            sequence: metricSequence,
            identity: 'synthetic-metric-' + metricSequence,
            payload: {
              reason: 'insufficient_support',
              level: null,
              current: null,
              distance: null,
              final: false,
              support: { rows: 2, hours: 1 },
              query: { family, model: url.searchParams.get('model'), end: 1770613200000000 },
            },
          },
        ]),
      });
    }
    if (path.endsWith('/alerts'))
      return route.fulfill({
        json: operational([
          {
            sequence: 1,
            identity: '1',
            payload: {
              episode: {
                id: 1,
                state: 'open',
                revision: acknowledged ? 1 : 0,
                acknowledgement: acknowledged ? 'Reviewed' : null,
                family: 'delivery',
                severity: 2,
                last: 1770613200000000,
              },
            },
          },
        ]),
      });
    if (path.endsWith('/runs')) return route.fulfill({ json: operational([run]) });
    return route.fulfill({ json: operational(run) });
  });
  const external: string[] = [];
  page.on('request', (r) => {
    if (!new URL(r.url()).hostname.match(/^(127\.0\.0\.1|localhost)$/)) external.push(r.url());
  });
  await page.goto('/operations');
  await expect(page.getByText('SIMULATED HISTORICAL OPERATION', { exact: true })).toBeVisible();
  await expect(page.locator('footer')).toContainText('simulated arrival times');
  await expect(page.locator('footer')).not.toContainText('timely completed-hour');
  await expect(
    page.getByText('No simulation starts when this view loads.', { exact: false }),
  ).toBeVisible();
  expect(commands).toHaveLength(0);
  await page.getByLabel('Operational run').selectOption(run.run_id);
  await expect(page.getByRole('button', { name: 'Step', exact: true })).toBeEnabled();
  await page.getByRole('button', { name: 'Step', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('Synthetic lost reply');
  expect(commands).toHaveLength(1);
  await page.getByRole('button', { name: 'Refresh status', exact: true }).click();
  await page.getByRole('button', { name: 'Step', exact: true }).click();
  await expect.poll(() => commands.length).toBe(2);
  expect(commands[0]!.command_id).toBe(commands[1]!.command_id);
  expect(commands[1]!.expected_state_revision).toBe(2);
  await expect(page.getByRole('button', { name: 'Step', exact: true })).toBeEnabled();
  await page.getByRole('button', { name: 'Step', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('Synthetic stale revision');
  expect(commands).toHaveLength(3);
  await page.getByRole('button', { name: 'Load monitoring and alerts' }).click();
  await expect(page.getByText('insufficient support', { exact: false }).first()).toBeVisible();
  await expect(page.getByText('No finite adjusted MAE', { exact: false })).toBeVisible();
  await page.getByRole('button', { name: 'Acknowledge', exact: true }).click();
  await expect(page.getByRole('cell', { name: 'Acknowledged', exact: true })).toBeVisible();
  await expect(page.getByRole('cell', { name: 'open', exact: true })).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  expect(external).toEqual([]);
});

test('obsolete status cannot replace a newly selected run and banner survives missing catalog', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (r) => r.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (r) => r.fulfill({ json: envelope(zones) }));
  const a = descriptor('synthetic-A'),
    b = descriptor('synthetic-B');
  b.simulated_now_utc = '2026-02-12T00:00:00Z';
  await page.route('**/api/v1/operations/**', async (route) => {
    const path = new URL(route.request().url()).pathname;
    if (path.endsWith('/control-context'))
      return route.fulfill({ json: operational({ control_token: 'synthetic', capabilities: [] }) });
    if (path.endsWith('/runs')) return route.fulfill({ json: operational([a, b]) });
    if (path.endsWith('/synthetic-A')) {
      await new Promise((resolve) => setTimeout(resolve, 300));
      return route.fulfill({ json: operational(a) }).catch(() => {});
    }
    return route.fulfill({ json: operational(b) });
  });
  await page.goto('/operations');
  await page.getByLabel('Operational run').selectOption(a.run_id);
  await page.getByLabel('Operational run').selectOption(b.run_id);
  await expect(page.getByText(b.simulated_now_utc, { exact: true })).toBeVisible();
  await page.waitForTimeout(400);
  await expect(page.getByText(a.simulated_now_utc, { exact: true })).toHaveCount(0);
  await page.route('**/api/v1/catalog', (r) =>
    r.fulfill({ status: 503, json: { error: { message: 'Synthetic unavailable catalog' } } }),
  );
  await page.reload();
  await expect(page.getByText('SIMULATED HISTORICAL OPERATION', { exact: true })).toBeVisible();
  await expect(page.getByRole('alert')).toContainText('Synthetic unavailable catalog');
});
