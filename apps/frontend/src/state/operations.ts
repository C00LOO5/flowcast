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
