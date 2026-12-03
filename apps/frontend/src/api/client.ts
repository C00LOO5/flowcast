import definitions from './schemas.json';
import type { FeatureCollection, Polygon, MultiPolygon } from 'geojson';
import type {
  ForecastRequest,
  ForecastData,
  PointRow,
  ObservationRow,
  AggregateRow,
  ZoneRow,
  MetricRow,
} from './contracts';

export type {
  ForecastRequest,
  ForecastData,
  PointRow,
  ObservationRow,
  AggregateRow,
  ZoneRow,
  MetricRow,
};
export type Version = ForecastRequest['model_version'];
export type Evidence = 'validation-2025' | 'A-2025' | 'B-2026';
export type Capability = {
  id: string;
  status: string;
  reason: string | null;
  required_for_default: boolean;
};
export type Catalog = {
  catalog_sha256: string;
  capabilities: Capability[];
  model_versions: { id: Version; earliest_origin_utc: string; models: Record<string, number[]> }[];
  evidence: Record<
    Evidence,
    {
      model_version: Version;
      diagnostic: boolean;
      origin_ranges: Record<string, { start_utc: string; end_utc: string }>;
    }
  >;
  defaults: { model: string; comparator: string; model_version: Version };
  observation_bounds: { start_utc: string; end_utc: string };
  limits: { hourly_hours: number; rows: number };
  provenance_ids: string[];
};
export type Meta = {
  row_count: number;
  provenance_ids: string[];
  warnings: { code?: string; message?: string }[];
  [k: string]: unknown;
};
export type Envelope<T> = {
  schema_version?: string;
  request_id: string;
  generated_at_utc: string;
  mode: string;
  data: T;
  meta: Meta;
};

type Schema = {
  title?: string;
  $ref?: string;
  anyOf?: Schema[];
  const?: unknown;
  enum?: unknown[];
  type?: string;
  items?: Schema;
  properties?: Record<string, Schema>;
  required?: string[];
  additionalProperties?: boolean | Schema;
};
const schemas: Record<string, Schema> = definitions;
export function conforms(value: unknown, schema: Schema): boolean {
  if (schema.$ref)
    return conforms(value, schemas[schema.$ref.split('/').at(-1) ?? ''] ?? { type: 'never' });
  if (schema.anyOf) return schema.anyOf.some((s) => conforms(value, s));
  if ('const' in schema && value !== schema.const) return false;
  if (schema.enum && !schema.enum.includes(value)) return false;
  switch (schema.type) {
    case 'null':
      return value === null;
    case 'string':
      return typeof value === 'string';
    case 'boolean':
      return typeof value === 'boolean';
    case 'integer':
      return typeof value === 'number' && Number.isSafeInteger(value);
    case 'number':
      return typeof value === 'number' && Number.isFinite(value);
    case 'array':
      return Array.isArray(value) && value.every((v) => conforms(v, schema.items ?? {}));
    case 'object': {
      if (!value || typeof value !== 'object' || Array.isArray(value)) return false;
      const object = value as Record<string, unknown>;
      return (
        (schema.required ?? []).every((k) => k in object) &&
        Object.entries(object).every(([k, v]) => {
          const property = schema.properties?.[k];
          return property ? conforms(v, property) : schema.additionalProperties !== false;
        })
      );
    }
    case 'never':
      return false;
    default:
      return true;
  }
}
export class ApiError extends Error {
  constructor(
    message: string,
    public status = 0,
    public code = 'connection_error',
    public requestId = '',
  ) {
    super(message);
  }
}
async function readEnvelope<T>(
  path: string,
  schemaName: string,
  signal?: AbortSignal,
  body?: unknown,
): Promise<Envelope<T>> {
  const response = await fetch(path, {
    ...(signal
      ? { signal: AbortSignal.any([signal, AbortSignal.timeout(60000)]) }
      : { signal: AbortSignal.timeout(60000) }),
    ...(body === undefined
      ? {}
      : {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body),
        }),
  });
  const value: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const error = value as {
      request_id?: string;
      error?: { code?: string; message?: string };
    } | null;
    throw new ApiError(
      response.status === 429
        ? 'The local service is busy. Wait for the active operation to finish, then submit again.'
        : (error?.error?.message ?? 'The local API is unavailable.'),
      response.status,
      error?.error?.code ?? 'http_error',
      error?.request_id ?? '',
    );
  }
  if (!conforms(value, schemas[schemaName] ?? { type: 'never' }))
    throw new ApiError(
      'The API response does not match the supported contract.',
      0,
      'contract_error',
    );
  return value as Envelope<T>;
}
let previousRequest = Promise.resolve();
let pendingRequests = 0;
/** Small client-side admission; cancelled queued work never reaches the backend. */
async function serial<T>(operation: () => Promise<T>, signal?: AbortSignal): Promise<T> {
  if (pendingRequests >= 8)
    throw new ApiError(
      'Too many pending selections. Wait and submit again.',
      429,
      'client_capacity_exceeded',
    );
  const previous = previousRequest;
  let release = () => {};
  previousRequest = new Promise<void>((resolve) => {
    release = resolve;
  });
  pendingRequests++;
  try {
    await previous;
    signal?.throwIfAborted();
    return await operation();
  } finally {
    pendingRequests--;
    release();
  }
}
export const request = <T>(
  path: string,
  schemaName: string,
  signal?: AbortSignal,
  body?: unknown,
) => serial(() => readEnvelope<T>(path, schemaName, signal, body), signal);
export const query = (path: string, params: Record<string, string | number | boolean>) =>
  path + '?' + new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)]));
export async function catalog(signal?: AbortSignal): Promise<Catalog> {
  const result = await request<Record<string, unknown>>(
    '/api/v1/catalog',
    'Envelope_dict_',
    signal,
  );
  const v = result.data;
  const string: Schema = { type: 'string' };
  const number: Schema = { type: 'integer' };
  const object = (properties: Record<string, Schema>): Schema => ({
    type: 'object',
    properties,
    required: Object.keys(properties),
  });
  const array = (items: Schema): Schema => ({ type: 'array', items });
  const bounds = object({ start_utc: string, end_utc: string });
  const shape = object({
    catalog_sha256: string,
    capabilities: array(
      object({
        id: string,
        status: string,
        reason: { anyOf: [string, { type: 'null' }] },
        required_for_default: { type: 'boolean' },
      }),
    ),
    model_versions: array(
      object({
        id: { enum: ['original-2025-jan-aug', 'full-2025'], type: 'string' },
        earliest_origin_utc: string,
        models: { type: 'object' },
      }),
    ),
    evidence: object(
      Object.fromEntries(
        ['A-2025', 'B-2026', 'validation-2025'].map((k) => [
          k,
          object({
            model_version: string,
            diagnostic: { type: 'boolean' },
            origin_ranges: { type: 'object' },
          }),
        ]),
      ),
    ),
    observation_bounds: bounds,
    defaults: object({ model: string, comparator: string, model_version: string }),
    limits: object({ hourly_hours: number, rows: number }),
    provenance_ids: array(string),
  });
  if (!conforms(v, shape))
    throw new ApiError('Catalog metadata is incomplete.', 0, 'contract_error');
  return v as Catalog;
}
export const zones = (signal?: AbortSignal) =>
  request<ZoneRow[]>('/api/v1/zones', 'Envelope_list_ZoneRow__', signal);
export const observations = (
  params: Record<string, string | number | boolean>,
  signal?: AbortSignal,
) =>
  request<(ObservationRow | AggregateRow)[]>(
    query('/api/v1/observations', params),
    'Envelope_list_Union_ObservationRow__AggregateRow___',
    signal,
  );
export const replay = (params: Record<string, string | number | boolean>, signal?: AbortSignal) =>
  request<ForecastData>(query('/api/v1/replay', params), 'Envelope_ForecastData_', signal);
export const forecast = (body: ForecastRequest, signal?: AbortSignal) =>
  request<ForecastData>('/api/v1/forecasts', 'Envelope_ForecastData_', signal, body);
export const evaluations = (
  params: Record<string, string | number | boolean>,
  signal?: AbortSignal,
) =>
  request<MetricRow[]>(query('/api/v1/evaluations', params), 'Envelope_list_MetricRow__', signal);
export const provenance = (id: string, signal?: AbortSignal) =>
  request<Record<string, unknown>>(
    '/api/v1/provenance/' + encodeURIComponent(id),
    'Envelope_dict_',
    signal,
  );
export const ready = (c: Catalog, id: string) =>
  c.capabilities.some((x) => x.id === id && x.status === 'ready');

export type Geometry = FeatureCollection<
  Polygon | MultiPolygon,
  { zone_id: number; zone_name: string; borough: string }
> & {
  attribution: string;
  geometry_version: string;
  derived_sha256: string;
  provenance_id: string;
};
let geometryCache: Promise<Geometry> | undefined;
export function geometry(): Promise<Geometry> {
  geometryCache ??= serial(() =>
    fetch('/api/v1/zones/geometry', { signal: AbortSignal.timeout(60000) }).then(
      async (response) => {
        if (!response.ok)
          throw new ApiError('Verified taxi-zone boundaries are unavailable.', response.status);
        const data = (await response.json()) as Geometry;
        if (
          data.type !== 'FeatureCollection' ||
          !Array.isArray(data.features) ||
          data.features.length !== 263 ||
          new Set(data.features.map((f) => f.id)).size !== 263 ||
          data.features.some(
            (f) =>
              !Number.isInteger(f.id) ||
              Number(f.id) < 1 ||
              Number(f.id) > 263 ||
              !['Polygon', 'MultiPolygon'].includes(f.geometry.type),
          )
        )
          throw new ApiError('Geometry does not match the 263-zone contract.', 0, 'contract_error');
        return data;
      },
    ),
  ).catch((error) => {
    geometryCache = undefined;
    throw error;
  });
  return geometryCache;
}
