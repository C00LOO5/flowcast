import definitions from './schemas.json';
import { ApiError, conforms } from './client';
import type {
  DecisionRequest,
  DecisionEnvelope_DecisionCapabilities_,
  DecisionEnvelope_DecisionData_,
  DecisionEnvelope_DecisionResults_,
  DecisionEnvelope_list_ExperimentDescriptor__,
} from './contracts';

const root = '/api/v1/decisions';
export async function decisionRequest<T>(
  path: string,
  schema: keyof typeof definitions,
  signal?: AbortSignal,
  body?: DecisionRequest,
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
          headers: {
            'Content-Type': 'application/json',
            'X-FlowCast-Control': token ?? '',
          },
          body: JSON.stringify(body),
        }),
  });
  const value: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const error = value as {
      error?: { code?: string; message?: string };
      request_id?: string;
    } | null;
    throw new ApiError(
      error?.error?.message ?? 'Decision request failed.',
      response.status,
      error?.error?.code,
      error?.request_id,
    );
  }
  if (!conforms(value, definitions[schema]))
    throw new ApiError('Unsupported decision response.', 0, 'contract_error');
  const envelope = value as { simulation?: boolean; mode?: string; schema_version?: string };
  if (
    envelope.simulation !== true ||
    envelope.mode !== 'synthetic_capacity_allocation' ||
    envelope.schema_version !== 'phase07-decision-api-v1'
  )
    throw new ApiError('Synthetic decision identity missing.', 0, 'contract_error');
  return value as T;
}
export const decisionCapabilities = (signal?: AbortSignal) =>
  decisionRequest<DecisionEnvelope_DecisionCapabilities_>(
    '/capabilities',
    'DecisionEnvelope_DecisionCapabilities_',
    signal,
  );
export const computeDecision = (body: DecisionRequest, token: string, signal?: AbortSignal) =>
  decisionRequest<DecisionEnvelope_DecisionData_>(
    '/compute',
    'DecisionEnvelope_DecisionData_',
    signal,
    body,
    token,
  );
export const decisionExperiments = (signal?: AbortSignal) =>
  decisionRequest<DecisionEnvelope_list_ExperimentDescriptor__>(
    '/experiments',
    'DecisionEnvelope_list_ExperimentDescriptor__',
    signal,
  );
export const decisionResults = (
  experiment: string,
  query: Record<string, string>,
  signal?: AbortSignal,
) =>
  decisionRequest<DecisionEnvelope_DecisionResults_>(
    `/experiments/${encodeURIComponent(experiment)}/results?${new URLSearchParams(query)}`,
    'DecisionEnvelope_DecisionResults_',
    signal,
  );
