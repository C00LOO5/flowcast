import { afterEach, expect, test, vi } from 'vitest';
import { operation } from '../src/api/operations';
import { eligibleAction, instant, number, polling, record } from '../src/state/operations';

afterEach(() => vi.unstubAllGlobals());
test('simulation polling and controls distinguish terminal, paused and read-only state', () => {
  expect(polling('running')).toBe(2000);
  expect(polling('paused')).toBe(10000);
  expect(polling('completed')).toBeNull();
  expect(polling('failed')).toBeNull();
  expect(eligibleAction('paused', 'step', false)).toBe(true);
  expect(eligibleAction('running', 'step', false)).toBe(false);
  expect(eligibleAction('paused', 'start', true)).toBe(false);
  expect(number(null)).toBeNull();
  expect(number(Number.NaN)).toBeNull();
  expect(record([])).toEqual({});
  expect(instant(0)).toBe('1970-01-01T00:00:00Z');
});

test('operations runtime validation requires explicit simulation identity', async () => {
  const data = {
    schema_version: 'phase06-operations-api-v1',
    simulation: true,
    request_id: 'synthetic',
    generated_at_utc: '2026-12-04T00:00:00Z',
    mode: 'operational_simulation',
    data: { control_token: 'synthetic', capabilities: [] },
    meta: { row_count: 1 },
  };
  const fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify(data), { status: 200 }));
  vi.stubGlobal('fetch', fetch);
  await expect(operation('/control-context', 'OpsEnvelope_ControlContext_')).resolves.toMatchObject(
    { simulation: true },
  );
  fetch.mockResolvedValue(
    new Response(JSON.stringify({ ...data, simulation: false }), { status: 200 }),
  );
  await expect(operation('/control-context', 'OpsEnvelope_ControlContext_')).rejects.toMatchObject({
    code: 'contract_error',
  });
  fetch.mockResolvedValue(
    new Response(JSON.stringify({ ...data, simulation: undefined }), { status: 200 }),
  );
  await expect(operation('/control-context', 'OpsEnvelope_ControlContext_')).rejects.toMatchObject({
    code: 'contract_error',
  });
});

test('controls send a memory-held token and surface conflicts without automatic retry', async () => {
  const fetch = vi.fn().mockResolvedValue(
    new Response(
      JSON.stringify({
        request_id: 'synthetic',
        error: { code: 'state_conflict', message: 'Stale revision' },
      }),
      { status: 409 },
    ),
  );
  vi.stubGlobal('fetch', fetch);
  await expect(
    operation(
      '/runs/synthetic/commands',
      'OpsEnvelope_dict_',
      undefined,
      { action: 'step' },
      'in-memory',
    ),
  ).rejects.toMatchObject({ status: 409, code: 'state_conflict' });
  expect(fetch).toHaveBeenCalledTimes(1);
  const options = fetch.mock.calls[0]![1] as RequestInit;
  expect(options.headers).toEqual({
    'Content-Type': 'application/json',
    'X-FlowCast-Control': 'in-memory',
  });
});
