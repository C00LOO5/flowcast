import definitions from './schemas.json';
import { ApiError, conforms } from './client';
import type {
  OpsEnvelope_ControlContext_,
  OpsEnvelope_RunDescriptor_,
  OpsEnvelope_list_RunDescriptor__,
  OpsEnvelope_list_LedgerRow__,
  RunCreate,
  RunCommand,
  AlertAction,
} from './contracts';

const root = '/api/v1/operations';
type Envelope<T> = { data: T; meta: { next_cursor?: string | null }; generated_at_utc: string };
export async function operation<T>(
  path: string,
  schema: keyof typeof definitions,
  signal?: AbortSignal,
  body?: unknown,
  token?: string,
): Promise<T> {
  const response = await fetch(root + path, {
    signal: signal
      ? AbortSignal.any([signal, AbortSignal.timeout(60000)])
      : AbortSignal.timeout(60000),
    ...(body === undefined
      ? {}
      : {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-FlowCast-Control': token ?? '' },
          body: JSON.stringify(body),
        }),
  });
  const value: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const error = value as {
      error?: { message?: string; code?: string };
      request_id?: string;
    } | null;
    throw new ApiError(
      error?.error?.message ?? 'Operations request failed.',
      response.status,
      error?.error?.code,
      error?.request_id,
    );
  }
  if (!conforms(value, definitions[schema]))
    throw new ApiError('Unsupported operational response.', 0, 'contract_error');
  const envelope = value as { simulation?: boolean; mode?: string; schema_version?: string };
  if (
    envelope.simulation !== true ||
    envelope.mode !== 'operational_simulation' ||
    envelope.schema_version !== 'phase06-operations-api-v1'
  )
    throw new ApiError('Simulation identity missing.', 0, 'contract_error');
  return value as T;
}
export const context = (signal?: AbortSignal) =>
  operation<OpsEnvelope_ControlContext_>('/control-context', 'OpsEnvelope_ControlContext_', signal);
export const runs = (signal?: AbortSignal) =>
  operation<OpsEnvelope_list_RunDescriptor__>('/runs', 'OpsEnvelope_list_RunDescriptor__', signal);
export const status = (id: string, signal?: AbortSignal) =>
  operation<OpsEnvelope_RunDescriptor_>(
    `/runs/${encodeURIComponent(id)}`,
    'OpsEnvelope_RunDescriptor_',
    signal,
  );
export const create = (body: RunCreate, token: string, signal?: AbortSignal) =>
  operation<OpsEnvelope_RunDescriptor_>('/runs', 'OpsEnvelope_RunDescriptor_', signal, body, token);
export const command = (id: string, body: RunCommand, token: string, signal?: AbortSignal) =>
  operation<Envelope<Record<string, unknown>>>(
    `/runs/${encodeURIComponent(id)}/commands`,
    'OpsEnvelope_dict_',
    signal,
    body,
    token,
  );
export const acknowledge = (
  id: string,
  episode: number,
  body: AlertAction,
  token: string,
  signal?: AbortSignal,
) =>
  operation<Envelope<Record<string, unknown>>>(
    `/runs/${encodeURIComponent(id)}/alerts/${episode}/acknowledgements`,
    'OpsEnvelope_dict_',
    signal,
    body,
    token,
  );
export const ledger = (
  id: string,
  path: string,
  query: Record<string, string>,
  signal?: AbortSignal,
) =>
  operation<OpsEnvelope_list_LedgerRow__>(
    `/runs/${encodeURIComponent(id)}/${path}?${new URLSearchParams(query)}`,
    'OpsEnvelope_list_LedgerRow__',
    signal,
  );
