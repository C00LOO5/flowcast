import type { LedgerRow } from '../api/contracts';
import { LatestRequest } from './load';

export const record = (value: unknown): Record<string, unknown> =>
  value !== null && typeof value === 'object' && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : {};
export const number = (value: unknown): number | null =>
  typeof value === 'number' && Number.isFinite(value) ? value : null;
export const label = (value: unknown) =>
  typeof value === 'string' ? value.replaceAll('_', ' ') : 'Unavailable';
export const polling = (state: string) =>
  state === 'completed' || state === 'failed'
    ? null
    : state === 'running' || state === 'pausing' || state === 'stopping'
      ? 2000
      : 10000;
export const instant = (value: unknown) =>
  typeof value === 'number'
    ? new Date(value / 1000).toISOString().replace('.000Z', 'Z')
    : 'Unavailable';
export function eligibleAction(state: string, action: string, readOnly: boolean) {
  if (readOnly) return false;
  return state === 'paused'
    ? ['start', 'resume', 'step', 'stop'].includes(action)
    : state === 'running'
      ? ['pause', 'stop'].includes(action)
      : false;
}

/** One selected run owns one request/timer, including transient-error recovery. */
export class StatusPoller<T extends { data: { state: string } }> {
  private latest = new LatestRequest();
  private timer: ReturnType<typeof setTimeout> | undefined;
  private request: Promise<void> | undefined;
  private delay: number | null = 10000;
  private disposed = false;
  private freshAfterPending = false;

  constructor(
    private read: (signal: AbortSignal) => Promise<T>,
    private accept: (response: T) => boolean,
    private failed: (error: unknown) => void,
    private visible: () => boolean,
  ) {}

  refresh(): Promise<void> {
    clearTimeout(this.timer);
    this.timer = undefined;
    if (this.disposed || !this.visible()) return Promise.resolve();
    if (this.request) return this.request;
    this.freshAfterPending = false;
    const task = this.latest.start();
    this.request = (async () => {
      try {
        const response = await Promise.resolve().then(() => this.read(task.signal));
        if (task.current() && this.accept(response)) this.delay = polling(response.data.state);
      } catch (error) {
        if (task.current()) {
          this.failed(error);
          // Keep explicit manual recovery for rejection/backpressure; no automatic 429 retry.
          const status = number(record(error).status);
          if (status !== null && status >= 400 && status < 500) this.delay = null;
        }
      } finally {
        this.request = undefined;
        if (!this.disposed && this.visible()) {
          if (this.freshAfterPending) void this.refresh();
          else if (this.delay !== null)
            this.timer = setTimeout(() => void this.refresh(), this.delay);
        }
      }
    })();
    return this.request;
  }

  visibilityChanged() {
    clearTimeout(this.timer);
    this.timer = undefined;
    if (!this.visible()) {
      this.latest.cancel();
      this.freshAfterPending = this.request !== undefined;
    } else if (this.delay !== null) {
      if (this.request) this.freshAfterPending = true;
      else void this.refresh();
    }
  }

  dispose() {
    this.disposed = true;
    clearTimeout(this.timer);
    this.latest.cancel();
  }
}

/** API append/cursor order stays intact; select latest publication per window for plotting. */
export function chronologicalMae(rows: LedgerRow[], model: string): LedgerRow[] {
  const latest = new Map<string, LedgerRow>();
  for (const row of rows) {
    const query = record(row.payload.query);
    if (query.family !== 'error' || query.model !== model || number(query.end) === null) continue;
    const prior = latest.get(row.identity);
    if (!prior || row.sequence > prior.sequence) latest.set(row.identity, row);
  }
  return [...latest.values()].sort(
    (a, b) => number(record(a.payload.query).end)! - number(record(b.payload.query).end)!,
  );
}
