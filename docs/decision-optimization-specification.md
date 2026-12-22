# FlowCast decision optimization specification

Version `phase07-decision-v1`, 2026-12-06.

This document specifies the exact hourly capacity allocator and the numerical reference checks behind it. The [December 7 verification record](research/040-phase07-checkpoint-b-completion-review.md) documents 96 historical LP calls against a budget of 72 (including 24 one-time recovery repeats), with the objective, minimum-adjustment rule, and tolerances unchanged. The prospective 620/620 MILP budget took effect under the amendment below, and the [final verification record](research/052-phase07-formal-acceptance.md) covers the completed run and app integration.

## 1. Scope and information boundaries

Each hour allocates integer service capacity independently across all 263 mapped zones (including Newark Airport; excluding `264` and `265`). Recorded unreconciled pickups act as historical service-request proxies — not latent or unmet demand. One unit serves at most one proxy request in its hour; it is not a taxi, driver, or vehicle-hour, so no fleet savings, wait-time gains, revenue, or causal transport benefits follow from it.

Capacity renews exogenously every hour from a fixed model-version-specific reference `b`, with no vehicle movement, travel time, service duration, or carryover across hours. Adjustments measure abstract departures from `b`, not physical trips.

For target interval `[t, t + 1h)`, origin is `o = t - 1h` and logical issuance is `I = t`. Arithmetic uses elapsed UTC; displays add `America/New_York` offsets. Policies see only valid `h1` forecasts, reference statistics, and deterministic metadata — never future outcomes or availability flags.

## 2. Scenario and exact arithmetic rules

Let `Z = {1, ..., 263}`. Saved `B01` zone means `mu_z` must exist, be finite and nonnegative, and match the model version's training scope and reference digest (reject missing, duplicate, negative, `NaN`/`Inf`, or Boolean values without refitting). Each Parquet `binary64` float represents its exact binary rational (`float.as_integer_ratio`), summed exactly into `M`. Scenario decimals are exact rationals (primary: `rho = "0.75"`, `beta = "0.25"`, `lambda = "0.10"`).

Derived scenario parameters:

- Total capacity `C = floor(rho * M + 1/2)` (exact half-up rounding, never banker's rounding or float rounding).
- If `M > 0`, `w_z = C * mu_z / M`. Set `b_z = floor(w_z)`, then give the remaining `C - sum(b_z)` units to the largest exact fractional remainders (ties broken by ascending zone ID).
- Transfer budget `R = floor(beta * C)`. Penalty `lambda` is in proxy-service units per adjusted unit.
- If `M = 0` or `C = 0`, then `b = 0` and `R = 0`. No arbitrary external positive `C` is supported in v1.

Supported v1 scenarios are the primary tuple `(0.75, 0.25, 0.10)`, the seven one-factor variations in the [protocol](research/038-phase07-prospective-decision-protocol.md), and derived zero-volume/zero-capacity cases. Physical counts and IDs must be non-Boolean signed `int64` values (`0 <= value <= 2^63 - 1`, `>= 1` for zone IDs); arrays keep all 263 zones, and exact arithmetic must avoid fixed-width overflow. Oversized derived capacity is rejected explicitly rather than clipping `C` or dropping zones. Forecasts `d_z` are exact binary rationals of valid nonnegative `h1` predictions or rearranged `U01` quantiles. Missing inputs reject the policy epoch with a reason; all-zero forecasts keep `b`.

## 3. Mathematical problem

For each hour, choose integer `x_z >= 0` and continuous `s_z >= 0`, `a_z >= 0` to maximize:

```text
sum_z s_z - (lambda / 2) * sum_z a_z
```

subject to:

```text
sum_z x_z = C
s_z <= d_z,  s_z <= x_z
a_z >= x_z - b_z,  a_z >= b_z - x_z
sum_z a_z <= 2R
```

With `s <= d` expressed as variable bounds, the sparse model has `3n` variables (`n` integer) and `3n + 2` matrix rows (for `n = 263`: 789 variables, 791 matrix rows, 1,054 logical constraints including `s <= d`). Define actual adjustment `A(x) = sum_z |x_z - b_z| / 2`, always recomputed directly from `x` rather than slack variables. Eliminating `s` and `a` gives `F(x) = sum_z min(x_z, d_z) - lambda * A(x)`. Since `b` is always feasible, unexpected infeasibility signals a bug or bad input.

Once actual pickups `y` arrive, evaluate separately: `served = min(x, y)`, `unserved = max(y - x, 0)`, `unused = max(x - y, 0)`, and realized utility `J = sum_z min(x_z, y_z) - lambda * A(x)`.

## 4. Exact marginal algorithm

For integer `k >= 0`, define `f_z(k) = min(k, d_z)` and `g_z(k) = f_z(k + 1) - f_z(k)`. The increments `g_z(k)` are non-increasing and lie in `[0, 1]`, including fractional `d_z`.

Relative to `b`, define two lazy, independent streams per zone:

- Recipient gain: `r_z(j) = g_z(b_z + j - 1)` for `j = 1, ..., C - b_z` (non-increasing).
- Donor loss: `l_z(j) = g_z(b_z - j)` for `j = 1, ..., b_z` (non-decreasing).

Merge recipient streams by descending gain (ties: ascending zone ID, then ascending `j`) and donor streams by ascending loss (same tie order) to form `r_1, r_2, ...` and `l_1, l_2, ...`. For `k <= R` while both streams remain nonempty, accept the next transfer strictly when:

```text
Delta_k = r_k - l_k - lambda > 0
```

Stop at the first nonpositive `Delta_k`, budget `R`, or exhausted stream. Increment the recipient and decrement the donor for each accepted pair starting from `b`. No epsilon alters the strict inequality.

## 5. Proof of global optimality and minimum adjustment

- **Upper bound:** Any feasible `x` makes `m = A(x) <= R` net additions and `m` net removals, forming prefixes of each zone's `r` and `l` streams. Therefore `F(x) - F(b) <= U(m) = sum_{k=1..m} r_k - sum_{k=1..m} l_k - lambda * m`, even if a zone were allowed on both sides.
- **Optimal prefix:** Because `r` decreases and `l` increases, `Delta_k` is non-increasing. Let `m*` be the count of strictly positive `Delta_k` before hitting `R` or running out of stream. Then `m*` maximizes `U(m)` and is the *smallest* maximizer (zero `Delta` keeps `U` equal while increasing `A`; negative `Delta` lowers `U`). This holds for `m* = 0`, `lambda = 0`, binding budgets, and exhausted streams.
- **Feasibility:** When `m* > 0`, every chosen recipient gain is `>= r_{m*}` and every chosen donor loss is `<= l_{m*}`. Strict acceptance gives `r_{m*} > l_{m*} + lambda >= l_{m*}`. Within any single zone, every recipient index (`>= b_z`) has marginal `<=` every donor index (`< b_z`), so no zone can be both donor and recipient. Hence the prefix yields a valid nonnegative integer vector conserving `C` with `A(x) = m*` and attains `U(m*)`.
- **Complexity:** Initializing two heaps takes `O(n)` and accepting at most `R` transfers takes `O(n + R log n)` comparisons and `O(n)` live memory (excluding output), plus exact-rational bit complexity.

The proof does not extend to spatial routing costs, zone-specific penalties, graph constraints, inter-hour state, or nonconcave service curves.

## 6. Hand-checked analytical controls

- For `b = (2, 0)`, `d = (0.25, 1.5)`, `C = 2`, and `lambda = 0.10`: `F(b) = 0.25`. First transfer has donor loss `0` and recipient gain `1` (`Delta = 0.90`), giving `x = (1, 1)` and `F = 1.15` at `R = 1`. Second transfer has donor loss `0.25` and recipient gain `0.5` (`Delta = 0.15`), giving `x = (0, 2)` and `F = 1.30` at `R = 2`.
- For `b = (1, 0)`, `d = (1, 1)`, `lambda = 0`: gain and loss both equal `1`, so `Delta = 0` keeps `b`.
- All-zero `d` keeps `b`. Whenever `lambda >= 1`, no positive `Delta` exists.

## 7. Alternative optima and numerical reference contract

Tie hierarchy: (1) maximize exact `F`, (2) minimize exact `A`, (3) follow the deterministic ordered-stream convention above (realized outcomes never break ties). Canonical arithmetic uses zero tolerance for primary equality, integrality, conservation, and deviation.

The `float64` HiGHS reference uses independent tolerances: `|x - round(x)| <= 1e-7` (then checked for exact conservation, nonnegativity, and `A <= R`), row/bound residuals `<= 1e-7`, and objective agreement `|F_ref - F_can| <= 1e-6 + 1e-9 * |F_can|`.

### Historical reference protocol vs. TD25 correction

In the **historical protocol** used before TD25, `reference()` ran a primary MILP (`presolve = True`, `time_limit = 2.0 s`, `mip_rel_gap = 0.0`) followed by a secondary MILP minimizing `sum(a) / 2` with an equality constraint locking the submitted cost to raw `primary.fun` (initially `2.0 s`, raised to `5.0 s` after two Checkpoint B timeouts, then `15.0 s` in the 2026-12-08 continuation). That equality row lay below an exact integer-feasible lower bound of the submitted `binary64` model on 85 of 160 retained boundaries (`443 / 2^52` below the floor in the inspected `P08` case).

The **final implemented TD25 correction** in `src/flowcast/decision/verification.py` and `scripts/overnight_decision_research.py` keeps the mathematical objective, tolerances, and canonical optimizer unchanged while replacing that equality lock:

- **Final time limits:** `2.0 s` primary, `15.0 s` secondary (`presolve = True`, `mip_rel_gap = 0.0`).
- **Canonical cost bound:** `_submitted_terms` maps the submitted `binary64` demand bounds (`float(min(v, capacity))`) and deviation price (`float(penalty) / 2`) to their exact rational images via `Fraction.from_float`, separate from the canonical scientific objective. `submitted_cost` evaluates the canonical allocation's exact cost in that submitted model, and `_ceil_binary64` rounds it up to the smallest `binary64` float not below it (`lock_bound`).
- **One-sided primary-preservation constraint:** The secondary MILP replaces the equality lock with `LinearConstraint(c.reshape(1, -1), -np.inf, lock_bound)` alongside `LinearConstraint(costs.reshape(1, -1), -np.inf, upper_adjustment)` (where `upper_adjustment` is the verified primary incumbent's actual adjustment). Because the canonical allocation attains `submitted_cost` exactly, the row is always satisfiable and still contains the primary-optimal face, so optimality over the relaxed superset soundly rules out strictly smaller adjustment.
- **Supporting-price certificate (`certify_floor`):** A solver-free check on the submitted `binary64` model. Each zone's `u_i(k) = min(k, d_i) - q * |k - b_i|` is discretely concave; when `capacity == 0`, no feasible recipient move exists, or `max(gains) <= min(losses)`, any price between them supports the allocation and records `certificate = "certified"` (confirming `submitted_cost` is the exact integer cost floor over all same-capacity allocations). Otherwise it records `"inconclusive"`, which does not imply suboptimality (for example, when the adjustment budget blocks the unconstrained optimum).
- **Numerical verification classifications:** `validate_result` assigns per-stage classifications: `verified`, `numerical_agreement_only` (primary only), `adjustment_mismatch` (secondary), `numerical_artifact` (secondary with exact `objective < canonical.objective`), `counterexample` (feasible exact `objective > canonical.objective`, or secondary matching `objective` with strictly smaller exact `adjustment`), and `unresolved`. The runner assigns combined case dispositions: `verified`, `verified_secondary_primary_qualified`, `numerical_artifact_inconclusive`, `adjustment_mismatch_inconclusive`, `native_timeout_unresolved` (`status == 1`), `native_infeasibility_numerical_failure` (`status == 2`, with a witness note confirming the canonical allocation satisfies the submitted one-sided row), and `native_failure_unresolved`. Inherited pre-TD25 partitions remain labeled `historical_qualified` during consolidation.

Exact `F` and `A` are always recomputed from integer `x`; a secondary candidate with worse exact `F` never certifies minimum adjustment even when its float value looks close. Near-boundary float results stay explicitly classified rather than relaxed with epsilons, and canonical allocations always come from the exact algorithm.

## 8. Policy registry

| ID | Policy | Forecast source and algorithm |
|---|---|---|
| `P01` | Static reference | `B01` reference `b` |
| `P02` | Constrained proportional | `B05` `h1` |
| `P03` | Constrained proportional | `ML03` `h1` |
| `P04` | Marginal-gain exchange | `ML03`; exact ordered-stream algorithm (aliases `P06`) |
| `P05` | Mathematical optimization | `B05`; exact canonical algorithm |
| `P06` | Mathematical optimization | `ML03`; exact canonical algorithm |
| `P07` | Median quantile planning | `U01` rearranged `q50`; exact canonical algorithm |
| `P08` | Upper quantile planning | `U01` rearranged `q90`; exact canonical algorithm |
| `S01` | Lower quantile sensitivity | `U01` rearranged `q10`; exact canonical algorithm |
| `H01` | Hindsight benchmark | Realized `y`; separate noncausal path |

`P04` and `P06` are logical aliases sharing one stored physical allocation and counted once in evaluation totals. The proportional heuristic computes Hamilton target `q` from `C * d / sum(d)` using exact remainders and ascending zone ID ties (keeping `b` if `sum(d) = 0`). Starting at `b`, it computes `surplus_i = x_i - q_i` and transfers one unit per step from the zone with the largest surplus (ties broken by ascending zone ID) to the zone with the largest deficit (smallest `surplus_i`, ties broken by ascending zone ID), stopping when the largest surplus is `<= 0` or after `R` transfers.

## 9. Reference solver and package structure

Numerical reference checks call `scipy.optimize.milp` (bundled HiGHS in transitively pinned `scipy==1.18.1` via `scikit-learn==1.9.1`). Canonical allocation uses standard-library exact arithmetic only. Verification combines exhaustive small-instance enumeration, exact objective/constraint reconstruction, and LP bounds; solver success alone never certifies optimality or regret.

`src/flowcast/decision/` separates `contracts`, `settings`, `policies`, `optimization`, `simulation`, `evaluation`, and `artifacts`, with no file I/O or outcome access inside policy functions. `flowcast_app` wraps them without modifying Phase 06 databases or runners. See the [evaluation specification](decision-evaluation-specification.md), [Phase 07 plan](plans/phase-07.md), and ADRs [032](architecture-decisions.md#adr-032)–[034](architecture-decisions.md#adr-034).

## Historical budget amendments and P08 finding

- **Reference budget amendment (2026-12-07):** Added up to 620 new primary and 620 new secondary MILP calls (0 new LP), carrying forward 178 primary, 178 secondary, and 96 historical LP calls (72 budgeted + 24 recovery repeats), setting cumulative caps at 798 primary, 798 secondary, and 1,596 total MILP calls (2 s primary, 5 s secondary). Execution stopped after 37 new calls when `P06` `D00` at `2026-01-10T05Z` timed out in the secondary at 5 s (`5.1079283 s` wrapper time; see [report 043](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/043-phase07-checkpoint-c-results.md)).
- **Targeted continuation (2026-12-08):** Raised only the secondary limit to 15 s and added one secondary slot (caps: 798 / 799 / 1,597) to retry `P06`. That retry passed using the cached primary, then `P08` `D00` at `2026-02-08T05Z` returned secondary status `2` (infeasible), halting the run with 460 untouched cases remaining ([report 044](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/044-phase07-checkpoint-c-continuation.md)).
- **P08 pre-retry finding (2026-12-08):** Before spending a conditional presolve-off retry (caps 798 / 800 / 1,598), inspection found that `verification.py`'s equality lock to raw `primary.fun` sat `443 / 2^52` below an exact integer-feasible lower bound of the submitted `binary64` model (85 of 160 retained boundaries showed this certified below-floor defect, with 11 inconclusive). The retry was withheld until the TD25 primary-preservation rule above was implemented ([report 045](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/045-phase07-p08-objective-lock-inspection.md)).
- **Completed TD25 verification census (2026-12-10):** Across the 620-case census (cumulative `812` primary, `819` secondary, `1,631` total MILPs, and `96` historical LPs), `451` cases were `verified`, `156` `historical_qualified`, `12` `numerical_artifact_inconclusive`, `1` `native_infeasibility_numerical_failure` (`D00 P08 2026-03-15T04:00:00Z`), `0` genuine counterexamples, and `0` native timeouts ([Checkpoint C completion report](research/050-phase07-checkpoint-c-completion.md)).
