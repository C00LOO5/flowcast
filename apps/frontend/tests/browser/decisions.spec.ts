import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';
import {
  decisionCap,
  decisionData,
  decisionEnvelope,
  retrospectiveFixture,
} from '../decision-fixtures';

test.beforeEach(async ({ page }) => {
  await page.route('**/api/v1/catalog', (route) =>
    route.fulfill({ json: envelope({ ...catalog, catalog_sha256: 'a'.repeat(64) }) }),
  );
  await page.route('**/api/v1/zones', (route) => route.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/zones/geometry', (route) =>
    route.fulfill({ status: 503, json: { error: { message: 'Synthetic unavailable geometry' } } }),
  );
  await page.route('**/api/v1/decisions/capabilities', (route) =>
    route.fulfill({ json: decisionEnvelope(decisionCap) }),
  );
  await page.route('**/api/v1/decisions/experiments', (route) =>
    route.fulfill({
      json: decisionEnvelope([
        {
          id: 'development',
          manifest_sha256: 'a'.repeat(64),
          configuration_sha256: 'b'.repeat(64),
          completed: true,
          physical_decisions: 1176,
          aliases: { P04: 'P06' },
          scenario_id: 'D00',
          physical_policy_ids: ['P01', 'P02', 'P03', 'P05', 'P06', 'P07', 'P08'],
          noncausal: false,
          target_start_utc: '2025-11-03T05:00:00Z',
          target_end_utc: '2025-11-10T05:00:00Z',
          configuration: { scenario_id: 'D00' },
        },
      ]),
    }),
  );
});
test('explicit compute, aliases, separate retrospective contract and narrow keyboard access', async ({
  page,
}) => {
  let computations = 0;
  await page.route('**/api/v1/decisions/compute', (route) => {
    computations++;
    expect(route.request().headers()['x-flowcast-control']).toBe('synthetic-token');
    const body = route.request().postDataJSON();
    expect(body.policy_ids).toHaveLength(8);
    expect(body.actuals).toBeUndefined();
    return route.fulfill({ json: decisionEnvelope(decisionData) });
  });
  await page.route('**/api/v1/decisions/experiments/development/results?*', (route) => {
    const policy = new URL(route.request().url()).searchParams.get('policy_id') as Parameters<
      typeof retrospectiveFixture
    >[0];
    return route.fulfill({ json: decisionEnvelope(retrospectiveFixture(policy)) });
  });
  await page.goto('/decisions');
  await expect(page.getByRole('button', { name: 'Compute allocation', exact: true })).toBeEnabled();
  expect(computations).toBe(0);
  await page.getByRole('button', { name: 'Compute allocation', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Immutable single-epoch result' })).toBeVisible();
  await expect(page.getByText('P04 / P06 · ML03', { exact: true })).toBeVisible();
  await expect(
    page.getByText('canonical specialized algorithm, no numerical reference solver called.', {
      exact: false,
    }),
  ).toBeVisible();
  await page.getByRole('button', { name: 'Load retrospective comparison', exact: true }).click();
  await expect(
    page.getByText('Completed retrospective evaluation loaded.', { exact: false }),
  ).toBeVisible();
  await expect(page.getByText('50%', { exact: true })).toHaveCount(7);
  expect(computations).toBe(1);
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.getByLabel('Decision origin hour · UTC').focus();
  await expect(page.getByLabel('Decision origin hour · UTC')).toBeFocused();
});
test('selection change discards delayed compute and failures remain explicit', async ({ page }) => {
  let release: (() => void) | undefined;
  const pending = new Promise<void>((resolve) => {
    release = resolve;
  });
  let computations = 0;
  await page.route('**/api/v1/decisions/compute', async (route) => {
    computations++;
    await pending;
    await route.fulfill({ json: decisionEnvelope(decisionData) }).catch(() => {});
  });
  await page.goto('/decisions');
  await page.getByRole('button', { name: 'Compute allocation', exact: true }).click();
  await expect(
    page.getByRole('button', { name: 'Compute allocation', exact: true }),
  ).toBeDisabled();
  await page.getByLabel('Decision origin hour · UTC').fill('2026-01-03T03:00');
  release!();
  await expect(page.getByRole('button', { name: 'Compute allocation', exact: true })).toBeEnabled();
  await expect(page.getByRole('heading', { name: 'Immutable single-epoch result' })).toHaveCount(0);
  expect(computations).toBe(1);
  await page.unroute('**/api/v1/decisions/compute');
  await page.route('**/api/v1/decisions/compute', (route) =>
    route.fulfill({
      status: 503,
      json: {
        request_id: 'bounded',
        error: { code: 'resource_limit_exceeded', message: 'Resource admission failed' },
      },
    }),
  );
  await page.getByRole('button', { name: 'Compute allocation', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('Resource admission failed');
  await expect(page.getByRole('heading', { name: 'Immutable single-epoch result' })).toHaveCount(0);
});
