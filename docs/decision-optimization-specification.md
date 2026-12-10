# FlowCast decision optimization specification

**2026-12-07 completion supplement:** the owner accepts the historical LP exception once
(72 authorized/96 actual/24 recovery repeats), with no new LP authority. Exact objectives,
minimum adjustment, numerical tolerances and primary2s/secondary5s limits are unchanged.
[Report040](research/040-phase07-checkpoint-b-completion-review.md) records targeted
recovery verification and inactive prospective620/620 reference-call budgets; those require
separate owner approval. Original completion evidence and historical budget remain intact.

**Version:** phase07-decision-v1. **Date:** 2026-12-06.
**Status:** Owner-approved abstraction and constraints; M07.1 mathematical specification.
M07.1 is owner-accepted. Checkpoint B authorizes M07.2-M07.6 core implementation and
bounded verification; the standalone engine is implemented. API/dashboard/final Q1 runs
remain unauthorized. P04/P06 aliasing and the reduced matrix are approved in principle;
the final execution freeze still requires owner approval. Report039 records measured gates
and scope exceptions; mathematical proof remains separate from implementation evidence.

## 1. Scientific scope and information

Allocate independent hourly integer service capacity across all 263 accepted mapped zones,
including Newark Airport; exclude pickup IDs 264/265. Recorded unreconciled pickups are
fixed historical service-request proxies. They do not measure latent or actual unmet
demand. A capacity unit serves at most one proxy request in its assigned hour; it is not
a taxi, driver, vehicle-hour or measured fleet unit. No additional trips, fleet savings,
waiting-time, revenue or causal transportation benefit can be inferred.

Each epoch renews capacity exogenously and begins at a fixed model-version-specific
training-derived reference allocation. There is no vehicle movement, travel delay,
service-duration state, passenger carryover or inter-hour allocation state. Adjustment
means an abstract departure from that reference, not a geographical journey.

For target interval [t,t+1h), origin o=t-1h and logical issuance I=o+1h=t. All time arithmetic
uses elapsed UTC; display New York labels with offsets. Policies receive only immutable
valid h1 forecasts, scenario/reference statistics and logically available identities and
deterministic metadata. They receive neither future outcomes nor future availability flags.
Outcome evaluation is a separate interface after decisions are fixed and targets complete.
Accepted timely-history assumptions do not establish hourly TLC operational availability.

## 2. Scenario and exact input semantics

Let Z={1,...,263}. Saved B01 means mu_z must exist for every zone, be finite and nonnegative,
with the correct model-version training scope/reference digest. Reject missing/duplicate
zones, missing means, NaN, infinity, negative values, wrong provenance and coerced Booleans.
Do not refit statistics. Each consumed Parquet binary64 value denotes its exact binary
rational value (the value returned by float.as_integer_ratio), not a rounded decimal proxy.
Sum these values exactly for M. Scenario decimals are canonical decimal strings interpreted
as exact rationals; the primary rho="0.75", beta="0.25", lambda="0.10".

Derived scenario:

- C=floor(rho*M+1/2), nonnegative integer; this is half-up for nonnegative quantities,
  never Python's ties-to-even round and never floating-point intermediate rounding.
- If M>0, w_z=C*mu_z/M. Set b_z=floor(w_z), then award the remaining
  C-sum(b_z) units by descending exact fractional remainder, ties ascending zone ID.
- R=floor(beta*C), lambda is the penalty in service-proxy units per adjusted capacity unit.
- If M=0, C=0 and b=0. If C=0, b=0 and R=0, including when M>0.
- No externally specified positive C is supported in v1. A positive external budget with
  M=0 has no reference contract and is rejected; no implicit uniform distribution.

Supported v1 scenarios are the primary tuple (rho,beta,lambda)=(0.75,0.25,0.10), the seven
one-factor variations in the [protocol](research/038-phase07-prospective-decision-protocol.md),
and the derived zero-volume/zero-capacity cases. General mathematical domain is finite
rho>=0, 0<=beta<=1, lambda>=0; the API does not expose arbitrary values within that domain.
Physical counts/IDs must fit signed int64, arrays retain all zones, and exact arithmetic
must not overflow through fixed-width accumulation. Oversized derived capacity is a resource
admission question, not permission to clip C or drop zones. Later pilots establish the
admissible measured envelope; an unadmitted scenario is rejected explicitly.

Forecast d_z is the accepted finite nonnegative final h1 prediction or rearranged U01
quantile, interpreted as its exact binary rational. No forecast rounding or imputation.
Missing inputs reject that policy epoch with a reason. An all-zero forecast keeps b under
the optimization hierarchy; proportional policies also keep b. Observed zero is valid.

## 3. Mathematical problem

At each epoch, choose integer x_z>=0, continuous s_z>=0 and a_z>=0 to maximize

    sum_z s_z - (lambda/2)*sum_z a_z

subject to

    sum_z x_z = C;
    s_z <= d_z; s_z <= x_z;
    a_z >= x_z-b_z; a_z >= b_z-x_z;
    sum_z a_z <= 2R.

Redundant bounds x_z<=C are permitted. With s<=d as bounds, the sparse formulation has
3n variables (n integer) and 3n+2 matrix rows: n served constraints, 2n deviation
constraints, conservation and adjustment budget. For n=263: 789 variables, 791 matrix
rows, or 1,054 logical constraints counting s<=d. Bounds are counted separately.

Define actual A(x)=sum_z abs(x_z-b_z)/2. Conservation makes A a nonnegative integer.
Always recompute A from x, never from slack auxiliaries, particularly at lambda=0.
Eliminating s and a yields F(x)=sum_z min(x_z,d_z)-lambda*A(x) on the same feasible x.
The reference b is feasible for every valid scenario, so unexpected infeasibility is
a configuration/implementation failure, not a normal research outcome.

After outcomes y are available, independently compute served=min(x,y),
unserved=max(y-x,0), unused=max(x-y,0), and J=sum_z min(x_z,y_z)-lambda*A(x).
Planning F and realized J are different quantities. Realized service/counts are integral;
fractional forecast-based service is a planning proxy, not a fractional actual request.

## 4. Exact marginal algorithm: definitions

For an integer k>=0 define f_z(k)=min(k,d_z) and g_z(k)=f_z(k+1)-f_z(k).
The sequence g_z(k) is non-increasing and belongs to [0,1], including fractional d.

Relative to b, define two independent, finite streams per zone:

- Recipient gain r_z(j)=g_z(b_z+j-1), j=1,...,C-b_z; non-increasing.
- Donor loss l_z(j)=g_z(b_z-j), j=1,...,b_z; non-decreasing.

Merge recipient streams by descending gain, then ascending zone ID, then ascending j.
Merge donor streams by ascending loss, then ascending zone ID, then ascending j.
These tie orders preserve each stream's prefix. Call the resulting sequences r_1,r_2,...
and l_1,l_2,... . Streams are lazy; do not materialize O(nC) marginal entries.

For k<=R while both streams exist, accept the next recipient and donor exactly when

    Delta_k = r_k-l_k-lambda > 0.

Stop at the first nonpositive Delta, stream exhaustion or R. Increment the recipient
allocation and decrement the donor allocation for each accepted pair, starting at b.
No numerical epsilon changes this strict comparison. The following proof establishes
that accepted donors and recipients cannot coincide, either within or across transfers.

## 5. Proof of global optimality and minimum adjustment

**Upper bound for every allocation.** Any feasible x has m=A(x)<=R net added units and m
net removed units. A zone is a net recipient, a net donor, or unchanged; any physical path
or intermediate transfer decomposition is irrelevant. Its additions/removals form prefixes
of its r/l streams. Therefore

    F(x)-F(b) <= U(m) = sum_(k=1..m) r_k - sum_(k=1..m) l_k - lambda*m.

This bound temporarily permits a zone to appear in both independent selections, so it
cannot underestimate the best feasible improvement.

**Best upper-bound prefix.** Delta_k is non-increasing because r decreases and l increases.
Let m* be the number of strictly positive Delta values before the budget/stream bound.
Then U(m*) maximizes U(m) over all allowed m. It is the smallest maximizing m: any
subsequent zero Delta preserves U but increases adjustment; a negative Delta reduces U.
This includes m*=0, lambda=0, binding budgets and exhausted streams.

**The positive prefix is feasible.** For m*>0, every selected recipient gain is at least
r_(m*) and every selected donor loss is at most l_(m*). Strict acceptance gives

    r_(m*) > l_(m*) + lambda >= l_(m*).

For the same zone, however, every recipient marginal is <= every donor marginal: recipient
indices are k>=b_z and donor indices k<b_z in the non-increasing sequence g_z(k).
Thus a selected zone cannot be both donor and recipient. Each selection is a stream
prefix; together they produce a nonnegative integer allocation conserving C, with exactly
m* adjustments and with improvement U(m*). The upper bound is attained.

**Conclusion.** The algorithm globally maximizes the approved objective and, among its
maximizers, minimizes actual adjustment. Any allocation with fewer than m* adjustments
has strictly smaller U and cannot be primary-optimal. Zero-gain exchanges are excluded
by the secondary preference. The ordered-stream convention selects one deterministic
allocation among remaining ties, without using outcomes or perturbing primary utility.

**Monotonicity and reversals.** All accepted transfers are monotone departures from b;
no accepted recipient is ever a donor. Reversals/cycles in another construction cancel
in its net allocation; they do not increase f(x) and do not change the net A(x) definition.
The proof uses net prefixes, so such paths cannot defeat its bound. This is not a proof
that an arbitrary greedy exchange algorithm with different costs/restrictions is exact.
The proof fails to cover spatial costs, unequal zone penalties, graph restrictions,
inter-hour dynamics, additional coupled constraints or nonconcave service functions.

**Complexity.** Two heaps initialized in O(n), at most R accepted pairs, O(n+R log n)
comparisons and O(n) live memory, excluding output. Exact rational arithmetic adds operand
bit complexity; it is not constant-time arithmetic. Binary64 inputs have bounded exact
representations; implementation must measure rational-comparison cost before scaling.

## 6. Analytical controls, not executed experiments

For b=(2,0), d=(0.25,1.5), C=2 and lambda=0.10: first donor loss=0 and recipient gain=1,
so improvement=0.90 and x=(1,1). With R=1, F=1.15. With R=2, the next donor loss=0.25,
recipient gain=0.5 and improvement=0.15; x=(0,2), F=1.30. F(b)=0.25.
These values follow directly from the equations; no solver was run.

For b=(1,0), d=(1,1), lambda=0: the first gain and loss both equal 1. The hierarchy
keeps b because a zero-improvement move would increase A. All-zero d also keeps b.
For lambda>=1 no strictly positive Delta is possible. Tests must include tiny positive
binary-rational differences, ties and fractional values on both sides of integer bounds.

## 7. Alternative optima and numerical contract

Preference hierarchy: (1) maximize exact F; (2) minimize exact A; (3) use the ordered
recipient/donor stream convention above. This is a fixed zone-ID convention, not a claim
of lexicographically maximizing the final x vector. Two integer optima may have identical
F/A and different realized J; outcomes never break ties.

Canonical algorithm/enumeration/scenario arithmetic: exact rational comparisons, primary
equality tolerance **0**, integer/conservation/deviation tolerance **0**. Decimal lambda
is retained as a rational and binary64 forecasts are retained exactly. This does not
alter accepted forecast files or claim that forecast values are exact physical quantities.

Reference MILP operates in float64. Independent acceptance tolerances are:

- abs(x-round(x))<=1e-7 per allocation; round only for validation, then require exact
  integer conservation, nonnegativity and A<=R on the resulting vector.
- Continuous bound/row residual <=1e-7 in original unscaled units.
- Objective comparison abs(F_reference-F_canonical)<=1e-6+1e-9*abs(F_canonical).
  This is numerical agreement, not permission to merge distinct exact objectives.

Reference strategy: solve primary MILP, then (at most one additional solve) minimize
sum(a)/2 on its numerically represented primary face. Reference options are presolve=true,
primary time_limit=2 seconds, secondary time_limit=5 seconds and mip_rel_gap=0; record resolved native defaults/versions and actual
termination/gap. A zero requested MIP gap does not imply exact rational arithmetic.
Do not pass undocumented thread settings as if they were supported public SciPy options.
The owner explicitly amended the secondary-only limit from2 to5 seconds during Checkpoint B
after two real secondary timeouts. All other resource limits remain unchanged. Each affected
case received one revised-limit retry; both passed. The original failures are retained.
The verified primary incumbent's actual adjustment also supplies a valid total upper bound
for the secondary problem; no minimum-adjustment optimum can be worse than that feasible
incumbent. No per-zone restriction, objective perturbation or tolerance change is introduced.
Independently recompute exact F/A from integer x. A secondary candidate with worse exact
F is **not** an equally optimal
allocation; reject that hierarchy claim even if its float objective is within tolerance.
Near-boundary MILP results may be numerically equivalent while exact primary/secondary
optimality remains unverified. Report those statuses explicitly; no epsilon perturbation
or tolerance-defined tie can replace the mathematical hierarchy. The exact canonical
algorithm supplies production allocation identity; the MILP supplies independent numerical
reference evidence, not canonical vector selection. No n-step lexicographic MILP sequence.

Cross-platform canonical identity is required for identical consumed binary64 inputs,
scenario rationals and zone ordering. Reference solvers may return different equally
optimal x. Report objective equivalence, exact equality, A agreement, allocation equality
and any corresponding realized-outcome difference separately. Do not silently substitute
a reference alternative into canonical research results.

## 8. Stable policy registry

| ID | Policy | Source and algorithm |
|---|---|---|
| P01 | Static historical | B01 reference b |
| P02 | Constrained proportional | B05 h1 |
| P03 | Constrained proportional | ML03 h1 |
| P04 | Marginal-gain exchange | ML03; exact ordered-stream algorithm |
| P05 | Mathematical optimization | B05; exact canonical algorithm |
| P06 | Mathematical optimization | ML03; exact canonical algorithm |
| P07 | Median quantile planning | U01 rearranged q50; exact canonical algorithm |
| P08 | Upper quantile planning | U01 rearranged q90; exact canonical algorithm |
| S01 | Lower quantile sensitivity | U01 rearranged q10; exact canonical algorithm |
| H01 | Hindsight benchmark | Realized y; separate noncausal evaluation path |

P04 and P06 are logical aliases for this problem class. Execute/store one physical result
and reference it from both labels. Their equality is a mathematical consequence, not
empirical evidence that optimization improves a greedy heuristic. Do not inflate execution
or evidence counts. The revised physical matrix requires owner approval before final runs.

Proportional: form a Hamilton target q from C*d/sum(d), exact remainders/ascending zone
ties; if sum(d)=0 use b. Starting at b, choose greatest remaining target surplus as donor
and greatest remaining target deficit as recipient, each tied by ascending zone ID, then
transfer one unit. Stop at q or R. All policies conserve C, obey R and pay lambda*A.
This rule is independent of realized outcomes; it does not add an outcome-tuned optimizer
to the proportional baseline. P01 is also the no-adjustment policy; do not duplicate it.

## 9. Solver dependency and independent verification

SciPy1.18.1 optimize.milp with bundled HiGHS is the general reference. Record the native
HiGHS version during later verification rather than assuming it equals the SciPy version.
SciPy is already present in the
root/backend locks; scikit-learn==1.9.1 declares SciPy transitively. Supported execution
is the existing exact locked root or backend environment, not an arbitrary standalone
wheel environment. Document and preflight SciPy==1.18.1 only when reference verification
is requested; a missing/wrong dependency is an explicit capability error. Keep its import
inside the planned reference adapter; canonical allocation needs only standard-library
exact arithmetic. This makes the dependency contract explicit without altering protected
pyproject/lock bytes. Declaring a new direct dependency or supporting an independently
distributed package requires owner-approved packaging/lock maintenance, not a silent edit.

Later verification must enumerate small feasible allocations independently, compare exact
primary F/minimum A and canonical tie conventions, recompute MILP constraints/objectives,
and check LP relaxation upper bounds. Never trust solver success alone. Time-limited
incumbents are feasible-only when verified; they do not establish optimality or hindsight
regret. A false-success, nonfinite output or unexpectedly better exact MILP objective
blocks acceptance. No implementation or solver experiment occurred during M07.1.

## 10. Architecture and exclusions

Planned src/flowcast/decision modules: contracts, settings, policies, optimization,
simulation, evaluation and artifacts. Keep file/CLI orchestration outside pure policy
functions, and future outcomes outside policy inputs. Application adapters remain in
flowcast_app. Reuse Registry, accepted retained-artifact readers and ml_inference;
never duplicate scientific features or retrain. Exact contract fields and publication
rules are in the [evaluation specification](decision-evaluation-specification.md).

Reuse accepted geometry for display only. No adjacency, centroids, routing, road travel,
Newark connectivity or physical conservation dynamics are inferred. No mutable decision
database, accepted operational database changes or Phase06 runner integration. See the
[plan](plans/phase-07.md), [ADR032](decisions/032-decision-semantics-and-scope.md),
[ADR033](decisions/033-decision-methodology-and-evaluation.md) and
[ADR034](decisions/034-decision-execution-and-application-integration.md).


## Checkpoint C owner-approved reference budget amendment — 2026-12-07

The owner accepts B and authorizes at most620 new primary and620 new secondary MILP
invocations, zero new LP. Historical actual178/178/96 is retained, including two
original2s secondary timeouts and their two single authorized5s retries. The historical
LP budget72 and accepted one-time24-call recovery exception remain explicit; original
versus repeated detailed bound equality remains unprovable. New cumulative ceilings
are798 primary,798 secondary,1596 total MILP. This expressly adds18 primary/36 total
above the original prospective ceilings. Primary remains2s; secondary alone remains5s.
Every actual invocation consumes its slot before execution; no automatic retry authority.
Another5s secondary timeout blocks completion. Numerical agreement, exact equality,
allocation identity, minimum adjustment and feasibility are distinct unchanged checks.
Normal application computation uses canonical specialized allocation and no MILP/LP.


Checkpoint C measured outcome: fixed P06 D00 target2026-01-10T05Z primary passed;
secondary timed out at5s without incumbent (wrapper5.1079283s). Execution stopped with
37/37 new MILP calls consumed, no retries/LP/cap change. C remains incomplete; the limit
amendment does not guarantee verification. Exact/numerical/allocation classifications
and the remaining mandatory blocker are recorded in [report043](research/043-phase07-checkpoint-c-results.md).

## Targeted continuation amendment — 2026-12-08

Owner accepts application M07.7/M07.8 and authorizes prospective secondary-only15s,
primary2s unchanged, plus one15s retry of failed fixed P06 D00 target2026-01-10T05Z.
Reconcile583 untouched cases+one retry against583 remaining secondary slots: shortfall1.
Owner explicitly approves exactly+1 secondary/+1 total: cumulative ceilings798 primary,
799 secondary,1597 total; no new LP. Historical215/215/430 and96 LP remain consumed.
Reuse the valid bit-exact cached primary result; no primary rerun or mathematical change.
Original5s attempt remains failed. Another failed retry or mandatory15s timeout stops
execution with no further retry/timeout increase. Supplemental amendment is committed
before retry; original freeze/seal remain immutable. See [report044](research/044-phase07-checkpoint-c-continuation.md).


Observed targeted continuation outcome: P06 retry passed, with unchanged cached primary.
A different fixed P08 D00 target2026-02-08T05Z secondary reported infeasible (status2),
not timeout; primary passed exact F/A/numerical checks. Execution stopped without another
retry. Canonical feasible witness meets existing numerical residual thresholds, but does
not certify secondary optimality. Floating objective-lock sensitivity is an unverified
hypothesis. No presolve/formulation/tolerance/equality change was executed. Further recovery
needs owner disposition;460 untouched secondary cases plus one recovery exceed460 remaining
slots by1. A conditional smallest extra allowance is+1 secondary/+1 total (798/800/1598
cumulative), currently unapproved. See [report044](research/044-phase07-checkpoint-c-continuation.md).


## P08 pre-retry construction finding — 2026-12-08

Owner approves cumulative798 primary/800 secondary/1598 total and one P08 secondary
presolve-disabled15s retry, subject to prior formulation inspection. That inspection proves
`verification.py` primary-preservation equality to raw primary.fun is443/2^52 below an exact
integer-feasible lower bound of the actual submitted binary64 coefficient model. Existing
1e-7 feasibility residuals do not imply exact equality feasibility. An independent supporting-
price certificate and full matrix/bounds check establish a concrete construction defect;
owner Section3 requires retry withheld. No presolve, formulation, lock, input, scenario,
tolerance or acceptance change applied.85 of160 retained boundaries have this certified
below-floor property;11 are inconclusive under this sufficient certificate. Prior numerical
statuses/exact reconstruction statistics remain preserved. TD25 and
[report045](research/045-phase07-p08-objective-lock-inspection.md) require owner-reviewed
primary-preservation/reference-protocol correction before execution; no isolated retry request.
