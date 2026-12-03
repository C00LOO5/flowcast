import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';

test('real browser shell navigation, focus and narrow layout with synthetic API metadata', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (route) => route.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (route) => route.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/observations?*', (route) =>
    route.fulfill({ json: envelope([], 'observations') }),
  );
  await page.route('**/api/v1/evaluations?*', (route) =>
    route.fulfill({ json: envelope([], 'evaluation') }),
  );
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'An hour across the city' })).toBeVisible();
  await page.getByRole('button', { name: 'Evidence and Provenance' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Evidence and Provenance');
  await expect(page).toHaveURL(/\/evidence$/);
  await expect(page.getByRole('heading', { level: 1 })).toBeFocused();
  await page.getByRole('button', { name: 'Explore', exact: false }).click();
  await expect(page).toHaveURL(/\/explore$/);
  await page.goBack();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Evidence and Provenance');
  await expect(page.getByRole('heading', { level: 1 })).toBeFocused();
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});
test('missing backend has an explicit error and usable navigation', async ({ page }) => {
  await page.route('**/api/v1/catalog', (route) =>
    route.fulfill({
      status: 503,
      json: {
        request_id: 'missing',
        error: { code: 'capability_unavailable', message: 'Local artifacts are unavailable.' },
      },
    }),
  );
  await page.goto('/');
  await expect(page.getByRole('alert')).toContainText('Local artifacts are unavailable.');
  await expect(page.getByRole('navigation', { name: 'Primary' })).toBeVisible();
});
