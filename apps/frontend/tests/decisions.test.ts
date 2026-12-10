import { afterEach, expect, it, vi } from 'vitest';
import {
  decisionData,
  decisionEnvelope,
  decisionCap,
  retrospectiveFixture,
} from './decision-fixtures';
import {
  allocationRows,
  rationalDisplay,
  retrospectiveMetrics,
  vectorFor,
} from '../src/state/decisions';
import { computeDecision, decisionCapabilities } from '../src/api/decisions';
afterEach(() => vi.unstubAllGlobals());
it('reconstructs the alias once and preserves capacity-unit differences', () => {
  expect(vectorFor(decisionData, 'P04')).toBe(vectorFor(decisionData, 'P06'));
  const rows = allocationRows(decisionData, 'P06');
  expect(rows[0]).toEqual({ zone: 1, reference: 100, recommended: 75, difference: -25 });
  expect(rows.reduce((sum, row) => sum + row.difference, 0)).toBe(0);
  expect(allocationRows(undefined, 'P06')).toEqual([]);
});
it('keeps empty/zero-request outcomes undefined rather than ranking them', () => {
  expect(retrospectiveMetrics().coverage).toBeNull();
  expect(rationalDisplay(['1', '0'])).toBeNull();
  expect(rationalDisplay(['NaN', '1'])).toBeNull();
  expect(rationalDisplay([1, 1])).toBeNull();
  const row = retrospectiveFixture('P06').rows[0]!;
  expect(retrospectiveMetrics(row)).toMatchObject({
    utility: 100,
    cost: 0,
    served: 100,
    actual: 200,
    coverage: 0.5,
    support: 'same-support',
  });
  row.evaluation.comparison_reason = 'required_forecast_unavailable';
  expect(retrospectiveMetrics(row).utility).toBeNull();
  row.evaluation.comparison_reason = 'included';
  row.evaluation.totals!.actual_total = 0;
  expect(retrospectiveMetrics(row).coverage).toBeNull();
});
it('validates simulation and wire evidence and submits the host token only in a header', async () => {
  const fetch = vi
    .fn()
    .mockResolvedValue(
      new Response(JSON.stringify(decisionEnvelope(decisionData)), { status: 200 }),
    );
  vi.stubGlobal('fetch', fetch);
  await computeDecision(
    {
      origin_utc: '2026-01-02T03:00:00Z',
      model_version: 'full-2025',
      policy_ids: ['P06'],
      catalog_sha256: 'a'.repeat(64),
    },
    'private-token',
  );
  expect(fetch.mock.calls[0]?.[1].headers['X-FlowCast-Control']).toBe('private-token');
  expect(fetch.mock.calls[0]?.[0]).not.toContain('private-token');
  fetch.mockResolvedValue(
    new Response(JSON.stringify({ ...decisionEnvelope(decisionCap), simulation: false }), {
      status: 200,
    }),
  );
  await expect(decisionCapabilities()).rejects.toThrow();
});
it('rejects malformed exact evidence and reports typed service errors', async () => {
  const broken = structuredClone(decisionData);
  broken.decisions[0]!.planning_objective.approximate = Number.NaN;
  const fetch = vi
    .fn()
    .mockResolvedValue(new Response(JSON.stringify(decisionEnvelope(broken)), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  await expect(
    computeDecision(
      {
        origin_utc: '2026-01-02T03:00:00Z',
        model_version: 'full-2025',
        policy_ids: ['P06'],
        catalog_sha256: 'a'.repeat(64),
      },
      'token',
    ),
  ).rejects.toThrow('Unsupported decision');
  fetch.mockResolvedValue(
    new Response(
      JSON.stringify({
        request_id: 'id',
        error: { code: 'capacity_exceeded', message: 'Busy bounded worker' },
      }),
      { status: 429 },
    ),
  );
  await expect(decisionCapabilities()).rejects.toMatchObject({
    status: 429,
    code: 'capacity_exceeded',
  });
});
