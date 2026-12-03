import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';
import { observed, predictionData } from '../prediction-fixtures';

test('computed inference submits explicitly, joins actuals separately and preserves independent U01', async ({
  page,
}) => {
  let computations = 0,
    futureActualQueries = 0;
  await page.route('**/api/v1/catalog', (route) => route.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (route) => route.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/observations?*', (route) => {
    const url = new URL(route.request().url());
    if (url.searchParams.get('start_utc') === '2026-01-02T04:00:00Z') futureActualQueries++;
    return route.fulfill({
      json: envelope([observed(url.searchParams.get('start_utc')!)], 'observations'),
    });
  });
  await page.route('**/api/v1/forecasts', (route) => {
    computations++;
    const body = route.request().postDataJSON();
    expect(body.origin_utc).toBe('2026-01-02T03:00:00Z');
    const data = predictionData();
    data.points[1] = {
      ...data.points[1]!,
      native_prediction: null,
      native_prediction_available: false,
      native_unavailable_reason: 'missing_training_statistic',
      prediction_status: 'fallback',
      fallback_used: true,
      fallback_id: 'B01',
    };
    return route.fulfill({ json: envelope(data, 'computed_inference') });
  });
  await page.route('**/api/v1/provenance/*', (route) =>
    route.fulfill({
      json: envelope({ id: 'synthetic', role: 'model', sha256: 'synthetic', parent_ids: [] }),
    }),
  );
  await page.goto('/');
  await page.getByRole('button', { name: 'Forecast and Replay', exact: false }).click();
  await page.getByRole('button', { name: 'Computed inference', exact: true }).click();
  await page.getByLabel('Origin hour · UTC').fill('2026-01-02T03:00');
  await page.getByLabel('Independent U01 h1 interval').check();
  expect(computations).toBe(0);
  await page.getByRole('button', { name: 'Compute forecast', exact: true }).click();
  await expect(
    page.getByRole('heading', { name: 'One origin · direct-horizon points' }),
  ).toBeVisible();
  await expect(
    page.getByText('Dashed marker: selected origin’s logical issuance', { exact: false }),
  ).toBeVisible();
  await expect(page.getByRole('combobox', { name: 'Map point model', exact: true })).toHaveValue(
    'ML03',
  );
  await expect(
    page.getByRole('combobox', { name: 'Map point model', exact: true }).locator('option').first(),
  ).toHaveText('LightGBM Poisson · ML03');
  await expect(page.getByRole('list', { name: 'Forecast comparison legend' })).toContainText(
    'LightGBM Poisson · ML03',
  );
  await expect(page.getByRole('list', { name: 'Forecast comparison legend' })).toContainText(
    'Independent quantile median · U01 q50',
  );
  expect(computations).toBe(1);
  expect(futureActualQueries).toBe(0);
  await expect(page.getByText('Actuals: not queried.', { exact: false })).toBeVisible();
  await page.getByRole('button', { name: 'Load actual comparison' }).click();
  await expect(page.getByText('Actuals: queried separately.', { exact: false })).toBeVisible();
  expect(futureActualQueries).toBe(1);
  await page
    .getByText('Prediction diagnostics, target availability and provenance', { exact: true })
    .click();
  await expect(page.getByRole('heading', { name: 'U01 · independent h1 quantiles' })).toBeVisible();
  await expect(
    page.getByText('Native reason code: missing_training_statistic', { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByText('Required frozen training statistic unavailable', { exact: false }),
  ).toBeVisible();
  await expect(page.getByText('q10 0 · q50 2 · q90 5', { exact: false })).toBeVisible();
  await page.getByRole('button', { name: 'Model identity ↗' }).first().click();
  await expect(page.getByRole('dialog')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toHaveCount(0);
  await page.getByLabel('Origin hour · UTC').fill('2026-01-02T04:00');
  await expect(page.getByText('Controls changed.', { exact: false })).toBeVisible();
  expect(computations).toBe(1);
});
