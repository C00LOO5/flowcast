import { afterEach, expect, test, vi } from 'vitest';
import type { LedgerRow } from '../src/api/contracts';
import { chronologicalMae, StatusPoller } from '../src/state/operations';

afterEach(() => vi.useRealTimers());
const status = (state: string) => ({ data: { state } });

test('manual refresh during a transient503 restores exactly one paused timer', async () => {
  vi.useFakeTimers();
  const read = vi
    .fn()
    .mockRejectedValueOnce(new Error('503 transient'))
    .mockResolvedValue(status('paused'));
  const loop = new StatusPoller(
    read,
    () => true,
    () => {},
    () => true,
  );
  await loop.refresh();
  expect(vi.getTimerCount()).toBe(1);
  await loop.refresh();
  expect(vi.getTimerCount()).toBe(1);
  await vi.advanceTimersByTimeAsync(10000);
  expect(read).toHaveBeenCalledTimes(3);
  loop.dispose();
});

test('one transient503 retains error visibility then recovers on the running cadence', async () => {
  vi.useFakeTimers();
  const read = vi
    .fn()
    .mockResolvedValueOnce(status('running'))
    .mockRejectedValueOnce(new Error('503 transient'))
    .mockResolvedValue(status('running'));
  let visibleError = '';
  const loop = new StatusPoller(
    read,
    () => {
      visibleError = '';
      return true;
    },
    (e) => {
      visibleError = (e as Error).message;
    },
    () => true,
  );
  await loop.refresh();
  await vi.advanceTimersByTimeAsync(2000);
  expect(visibleError).toBe('503 transient');
  expect(read).toHaveBeenCalledTimes(2);
  await vi.advanceTimersByTimeAsync(1999);
  expect(visibleError).not.toBe('');
  await vi.advanceTimersByTimeAsync(1);
  expect(read).toHaveBeenCalledTimes(3);
  expect(visibleError).toBe('');
  expect(vi.getTimerCount()).toBe(1);
  loop.dispose();
  expect(vi.getTimerCount()).toBe(0);
});

test('manual recovery restarts paused polling and coalesces repeated in-flight refresh', async () => {
  vi.useFakeTimers();
  let release: ((value: ReturnType<typeof status>) => void) | undefined;
  const read = vi
    .fn()
    .mockRejectedValueOnce(Object.assign(new Error('Backpressure'), { status: 429 }))
    .mockImplementationOnce(
      () =>
        new Promise<ReturnType<typeof status>>((resolve) => {
          release = resolve;
        }),
    )
    .mockResolvedValue(status('paused'));
  const loop = new StatusPoller(
    read,
    () => true,
    () => {},
    () => true,
  );
  await loop.refresh();
  await vi.advanceTimersByTimeAsync(30000);
  expect(read).toHaveBeenCalledTimes(1); // No automatic429 retry.
  const first = loop.refresh();
  expect(loop.refresh()).toBe(first);
  expect(loop.refresh()).toBe(first);
  await Promise.resolve();
  release!(status('paused'));
  await first;
  expect(vi.getTimerCount()).toBe(1);
  await vi.advanceTimersByTimeAsync(9999);
  expect(read).toHaveBeenCalledTimes(2);
  await vi.advanceTimersByTimeAsync(1);
  expect(read).toHaveBeenCalledTimes(3);
  loop.dispose();
});

test('hidden and disposed loops invalidate late responses without overlapping reads', async () => {
  vi.useFakeTimers();
  let visible = true;
  let release: ((value: ReturnType<typeof status>) => void) | undefined;
  const accept = vi.fn(() => true),
    failed = vi.fn();
  const read = vi
    .fn()
    .mockImplementationOnce(
      () =>
        new Promise<ReturnType<typeof status>>((resolve) => {
          release = resolve;
        }),
    )
    .mockResolvedValue(status('running'));
  const loop = new StatusPoller(read, accept, failed, () => visible);
  const first = loop.refresh();
  await Promise.resolve();
  visible = false;
  loop.visibilityChanged();
  await vi.advanceTimersByTimeAsync(20000);
  visible = true;
  loop.visibilityChanged();
  expect(read).toHaveBeenCalledTimes(1);
  release!(status('paused')); // A transport that completed despite abort.
  await first;
  await vi.advanceTimersByTimeAsync(0);
  expect(read).toHaveBeenCalledTimes(2);
  expect(accept).toHaveBeenCalledTimes(1);
  expect(failed).not.toHaveBeenCalled();
  loop.dispose();
  await vi.advanceTimersByTimeAsync(30000);
  expect(read).toHaveBeenCalledTimes(2);
});

test('terminal status stops polling; explicit manual refresh can restore the loop', async () => {
  vi.useFakeTimers();
  const read = vi
    .fn()
    .mockResolvedValueOnce(status('completed'))
    .mockResolvedValue(status('paused'));
  const loop = new StatusPoller(
    read,
    () => true,
    () => {},
    () => true,
  );
  await loop.refresh();
  loop.visibilityChanged();
  await vi.advanceTimersByTimeAsync(30000);
  expect(read).toHaveBeenCalledTimes(1);
  await loop.refresh();
  await vi.advanceTimersByTimeAsync(10000);
  expect(read).toHaveBeenCalledTimes(3);
  loop.dispose();
});

test('chart uses latest publication per window then chronology, preserving missing and support', () => {
  const row = (
    model: string,
    end: number,
    sequence: number,
    current: number | null,
    final = false,
  ): LedgerRow => ({
    identity: `${model}-${end}`,
    sequence,
    payload: { query: { family: 'error', model, end }, current, final, support: { rows: 263 } },
  });
  const rows = [
    row('ML03', 30, 2, 4),
    row('B05', 30, 3, 5),
    row('ML03', 10, 4, 3),
    row('ML03', 20, 1, 8),
    row('ML03', 10, 7, 2, true),
    row('ML03', 20, 8, null, true),
  ];
  const before = JSON.stringify(rows),
    ordered = chronologicalMae(rows, 'ML03');
  expect(ordered.map((r) => r.payload.query)).toEqual(
    [10, 20, 30].map((end) => ({ family: 'error', model: 'ML03', end })),
  );
  expect(ordered.map((r) => r.payload.current)).toEqual([2, null, 4]);
  expect(ordered[0]!.payload.final).toBe(true);
  expect(ordered[0]!.payload.support).toEqual({ rows: 263 });
  expect(chronologicalMae(rows, 'B05').map((r) => r.payload.current)).toEqual([5]);
  expect(JSON.stringify(rows)).toBe(before); // Never reorder the API/cursor input.
});
