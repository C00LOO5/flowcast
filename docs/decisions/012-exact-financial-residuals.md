# ADR 012 — Exact financial residual comparison

**Status** Implemented under the owner-authorized audit remediation.

## Context

The independent audit demonstrated binary floating cancellation accepting an exact one-cent residual for 10.01 and -10.00. ADR 005 requires strict decimal residuals below USD 0.01.

## Decision

Interpret stored finite floating monetary values through DuckDB's shortest round-trip VARCHAR representation. Determine the required decimal scale from those representations and sum exact DECIMAL values at that scale. Compare with exact decimal 0.01 using a strict inequality. Preserve null and nonfinite rejection. Reject unsupported precision requiring more than 37 total integer and fractional digits, reserving room for summing a pair within DECIMAL(38, scale). Keep raw values unchanged.

## Evidence and rationale

A distinct-value scan across all twelve local 2025 inputs took 0.791 seconds. All ten monetary fields had maximum finite decimal scale two and no distinct subcent values. Maximum integer digits were six. This supports interpreting this snapshot as decimal currency, while dynamic scale preserves subcent values such as 0.009 in supported inputs.

## Alternatives considered

Binary residual sums, an arbitrary epsilon, and rounding every amount to cents. Binary sums fail the demonstrated boundary. Cent rounding would discard supported subcent precision.

## Consequences

Every component has tests at residuals 0.009, 0.01 and 0.011 using cancellation around ten dollars. Source-dependent scales require a distinct-value prepass. Record source versions and code revision with results.

## Limitations

Shortest decimal text is an explicit interpretation of stored floats, rather than recovery of unavailable original source text. Unsupported monetary range requires a new validated contract. R3 remains retrospective and experimental.

## Final remediation implementation clarification

The supported precision domain is unchanged. Materialize identity-group sizes before financial work and calculate component residuals only for exactly two-row groups. Larger repeated groups remain audited and rejected, with financial-match flags false.

At scale zero or one, the smallest nonzero representable residual is at least USD 0.1, so strict residual below USD 0.01 is equivalent to exact zero. At scale two or greater compare against exact 0.01 at the residual's own scale. This prevents comparison coercion from overflowing a supported large residual. Two inputs within the existing 37-digit combined precision bound sum within 38 digits.
