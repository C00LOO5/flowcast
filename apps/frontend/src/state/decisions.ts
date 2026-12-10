import type { DecisionData, DecisionVector, RetrospectiveRow } from '../api/contracts';

export const policyLabels: Record<string, string> = {
  P01: 'Static reference',
  P02: 'B05 proportional',
  P03: 'ML03 proportional',
  P04: 'ML03 exchange · alias of P06',
  P05: 'B05 exact',
  P06: 'ML03 exact',
  P07: 'U01 q50 exact',
  P08: 'U01 q90 exact',
  S01: 'U01 q10 sensitivity',
  H01: 'H01 hindsight · noncausal',
};
export const primaryPolicies = ['P01', 'P02', 'P03', 'P04', 'P05', 'P06', 'P07', 'P08'] as const;
export const physicalPolicies = ['P01', 'P02', 'P03', 'P05', 'P06', 'P07', 'P08'] as const;
export function vectorFor(
  data: DecisionData | undefined,
  logical: string,
): DecisionVector | undefined {
  return data?.decisions.find((row) => row.logical_policy_ids.some((id) => id === logical));
}
export function allocationRows(data: DecisionData | undefined, logical: string) {
  const vector = vectorFor(data, logical);
  if (!data || !vector) return [];
  return data.zone_ids.map((zone, i) => ({
    zone,
    reference: data.reference_allocation[i]!,
    recommended: vector.allocation[i]!,
    difference: vector.allocation[i]! - data.reference_allocation[i]!,
  }));
}
function record(value: unknown): Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : {};
}
export function rationalDisplay(value: unknown): number | null {
  if (!Array.isArray(value)) {
    const quantity = record(value);
    value = [quantity.numerator, quantity.denominator];
  }
  if (!Array.isArray(value) || value.length !== 2 || !value.every((v) => typeof v === 'string'))
    return null;
  const numerator = Number(value[0]),
    denominator = Number(value[1]);
  return Number.isFinite(numerator) && Number.isFinite(denominator) && denominator > 0
    ? numerator / denominator
    : null;
}
export function retrospectiveMetrics(row?: RetrospectiveRow) {
  const evaluation = record(row?.evaluation),
    totals = record(evaluation.totals);
  const reason =
    typeof evaluation.comparison_reason === 'string'
      ? evaluation.comparison_reason
      : typeof evaluation.primary_reason === 'string'
        ? evaluation.primary_reason
        : 'unavailable';
  if (reason !== 'included')
    return {
      reason,
      utility: null,
      cost: null,
      actual: null,
      served: null,
      coverage: null,
      adjustment: null,
      support: null,
      unserved: null,
      unused: null,
      utilization: null,
    };
  const actual = typeof totals.actual_total === 'number' ? totals.actual_total : null;
  const cost = rationalDisplay(totals.cost),
    utility = rationalDisplay(totals.utility);
  const served = utility !== null && cost !== null ? utility + cost : null;
  const capacity = typeof totals.capacity === 'number' ? totals.capacity : null;
  return {
    reason,
    utility,
    cost,
    actual,
    served,
    unserved: typeof totals.unserved_total === 'number' ? totals.unserved_total : null,
    unused: typeof totals.unused_total === 'number' ? totals.unused_total : null,
    utilization: capacity !== null && capacity > 0 && served !== null ? served / capacity : null,
    coverage: actual !== null && actual > 0 && served !== null ? served / actual : null,
    adjustment: typeof totals.adjustment === 'number' ? totals.adjustment : null,
    support:
      typeof evaluation.comparison_support_id === 'string'
        ? evaluation.comparison_support_id
        : typeof evaluation.support_id === 'string'
          ? evaluation.support_id
          : null,
  };
}
