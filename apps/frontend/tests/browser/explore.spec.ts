import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';

test('Explore exposes real missing states, zero counts, zone filters and explicit UTC submission', async ({
  page,
}) => {
  const queried: string[] = [];
  await page.route('**/api/v1/catalog', (route) => route.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (route) => route.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/observations?*', (route) => {
    const url = new URL(route.request().url());
    queried.push(url.search);
    const start = url.searchParams.get('start_utc')!;
    const rows = (
      url.searchParams.get('all_zones')
        ? zones
        : zones.filter((z) => z.zone_id === Number(url.searchParams.get('zone_id')))
    ).map((z) => ({
      zone_id: z.zone_id,
      interval_start_utc: start,
      interval_end_utc: new Date(Date.parse(start) + 3600000).toISOString(),
      timestamp_local: '2026-03-31T00:00:00-04:00',
      timezone: 'America/New_York',
      pickup_count: z.zone_id === 1 ? 0 : null,
      target_available: z.zone_id === 1,
      source_coverage_available: true,
      dst_ambiguous: false,
      availability_reason: z.zone_id === 1 ? null : 'source_coverage_unavailable',
      policy: 'baseline',
      provenance_id: 'synthetic',
    }));
    return route.fulfill({ json: envelope(rows, 'observations') });
  });
  await page.goto('/');
  await expect(
    page.getByText('Verified boundary geometry is unavailable.', { exact: false }),
  ).toBeVisible();
  await page
    .getByRole('group', { name: 'Select a mapped zone' })
    .getByRole('button', { name: /Newark Airport/ })
    .click();
  await expect(page.locator('.selected-value')).toContainText('0');
  await page.getByLabel('Search zones').fill('absent');
  await expect(page.getByText('No zones match these filters.')).toBeVisible();
  await page.getByLabel('Search zones').fill('');
  await page.getByRole('combobox', { name: 'Borough', exact: true }).selectOption('Manhattan');
  await expect(
    page.getByRole('group', { name: 'Select a mapped zone' }).getByRole('button'),
  ).toHaveCount(1);
  const count = queried.length;
  await page.getByLabel('Observation hour · UTC').fill('2025-11-02T05:00');
  expect(queried.length).toBe(count);
  await page.getByRole('button', { name: 'Explore hour', exact: true }).click();
  await expect(page.locator('.map-panel .tag')).toContainText('2025-11-02T05:00:00Z');
  await expect(page.locator('.map-panel .local-time')).toContainText('GMT-04:00');
});
