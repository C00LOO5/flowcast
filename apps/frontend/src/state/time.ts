export const HOUR = 3600000;
export function utcHour(input: string): string {
  const value = input.endsWith('Z') ? input : input + ':00Z';
  const timestamp = Date.parse(value);
  if (!Number.isFinite(timestamp) || timestamp % HOUR !== 0)
    throw new Error('Choose an exact UTC hour.');
  return new Date(timestamp).toISOString().replace('.000Z', 'Z');
}
export const shift = (value: string, hours: number) =>
  new Date(Date.parse(value) + hours * HOUR).toISOString().replace('.000Z', 'Z');
export const localLabel = (value: string) =>
  new Intl.DateTimeFormat('en-US', {
    timeZone: 'America/New_York',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
    timeZoneName: 'longOffset',
  }).format(new Date(value));
export const inputHour = (value: string) => value.slice(0, 16);
export const format = (value: number | null | undefined, digits = 1) =>
  value == null ? 'Unavailable' : value.toLocaleString('en-US', { maximumFractionDigits: digits });

/** Display only; keys and elapsed-hour arithmetic continue to use exact UTC timestamps. */
export const utcLabel = (value: string) =>
  new Intl.DateTimeFormat('en-GB', {
    timeZone: 'UTC',
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).format(new Date(value)) + ' UTC';
