import { afterEach, describe, expect, it, vi } from 'vitest';
import { ApiError, conforms, request } from '../src/api/client';
import { LatestRequest } from '../src/state/load';
import { localLabel, shift, utcHour } from '../src/state/time';

afterEach(() => vi.unstubAllGlobals());
const observation = {
  zone_id: 1,
  interval_start_utc: '2025-11-02T05:00:00Z',
  interval_end_utc: '2025-11-02T06:00:00Z',
  timestamp_local: '2025-11-02T01:00:00-04:00',
  timezone: 'America/New_York',
  pickup_count: null,
  target_available: false,
  source_coverage_available: true,
  dst_ambiguous: true,
  availability_reason: 'dst_ambiguous',
  policy: 'baseline',
  provenance_id: 'test',
};
const envelope = (data: unknown) => ({
  schema_version: 'phase05-api-v1',
  request_id: 'fixture',
  generated_at_utc: '2026-12-03T00:00:00Z',
  mode: 'observations',
  data,
  meta: { row_count: 1, provenance_ids: ['test'], warnings: [] },
});
describe('actual OpenAPI response boundary', () => {
  it('preserves ordinary missing observations and genuine zeros', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify(
            envelope([
              observation,
              {
                ...observation,
                pickup_count: 0,
                target_available: true,
                dst_ambiguous: false,
                availability_reason: null,
              },
            ]),
          ),
        ),
      ),
    );
    const result = await request<unknown[]>(
      '/api/v1/observations',
      'Envelope_list_Union_ObservationRow__AggregateRow___',
    );
    expect(result.data).toHaveLength(2);
    expect(result.data[0]).toMatchObject({ pickup_count: null });
    expect(result.data[1]).toMatchObject({ pickup_count: 0 });
  });
  it('rejects malformed or nonfinite data rather than casting it', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(
          new Response(JSON.stringify(envelope([{ ...observation, target_available: 'yes' }]))),
        ),
    );
    await expect(
      request('/api/v1/observations', 'Envelope_list_Union_ObservationRow__AggregateRow___'),
    ).rejects.toMatchObject({ code: 'contract_error' });
    expect(conforms(Infinity, { type: 'number' })).toBe(false);
    expect(conforms(NaN, { type: 'number' })).toBe(false);
  });
  it('maps backpressure without a retry loop and retains the request identity', async () => {
    const fetch = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          request_id: 'busy-1',
          error: { code: 'capacity_exceeded', message: 'busy' },
        }),
        { status: 429 },
      ),
    );
    vi.stubGlobal('fetch', fetch);
    const error = await request('/api/v1/replay', 'Envelope_ForecastData_').catch(
      (e) => e as ApiError,
    );
    expect(error).toMatchObject({ status: 429, requestId: 'busy-1' });
    expect(fetch).toHaveBeenCalledTimes(1);
  });
  it('reports an invalid proxy/non-JSON failure safely', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('bad gateway', { status: 503 })));
    await expect(request('/api/v1/catalog', 'Envelope_dict_')).rejects.toMatchObject({
      status: 503,
      message: 'The local API is unavailable.',
    });
  });
});
it('rejects stale completion even if a transport ignores cancellation', () => {
  const gate = new LatestRequest();
  const first = gate.start();
  const second = gate.start();
  expect(first.signal.aborted).toBe(true);
  expect(first.current()).toBe(false);
  expect(second.current()).toBe(true);
  gate.cancel();
  expect(second.current()).toBe(false);
});
it('does not send cancelled queued selections to the API', async () => {
  let release: (response: Response) => void = () => {};
  const firstResponse = new Promise<Response>((resolve) => {
    release = resolve;
  });
  const fetch = vi.fn().mockReturnValueOnce(firstResponse);
  vi.stubGlobal('fetch', fetch);
  const first = request('/api/v1/zones', 'Envelope_list_ZoneRow__');
  const controller = new AbortController();
  const second = request('/api/v1/zones', 'Envelope_list_ZoneRow__', controller.signal).catch(
    (error) => error,
  );
  controller.abort();
  release(new Response(JSON.stringify(envelope([]))));
  await first;
  expect((await second).name).toBe('AbortError');
  expect(fetch).toHaveBeenCalledTimes(1);
});
it('UTC arithmetic distinguishes repeated autumn hours and skips nonexistent local spring hours', () => {
  expect(localLabel('2025-11-02T05:00:00Z')).toContain('GMT-04:00');
  expect(localLabel('2025-11-02T06:00:00Z')).toContain('GMT-05:00');
  expect(localLabel(shift('2026-03-08T06:00:00Z', 1))).toContain('03:00');
  expect(utcHour('2026-01-02T03:00')).toBe('2026-01-02T03:00:00Z');
  expect(() => utcHour('2026-01-02T03:20')).toThrow();
});
