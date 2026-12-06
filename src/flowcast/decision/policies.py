"""Fair baseline constraints, quantile planning and explicit logical alias accounting."""

from time import perf_counter

from flowcast.decision.contracts import Decision, identity
from flowcast.decision.optimization import assess, optimize
from flowcast.decision.settings import hamilton

SOURCES = {
    "P02": "B05",
    "P03": "ML03",
    "P05": "B05",
    "P06": "ML03",
    "P07": "U01-q50",
    "P08": "U01-q90",
    "S01": "U01-q10",
}
ALIASES = {"P04": "P06"}
PRIMARY = tuple(f"P{i:02}" for i in range(1, 9))


def proportional(problem, values):
    if not sum(values):
        return assess(problem, values, problem.reference, status="baseline")
    target = hamilton(values, problem.capacity)
    result = list(problem.reference)
    for _ in range(problem.budget):
        surplus = [result[i] - target[i] for i in range(len(result))]
        donor = min(range(len(result)), key=lambda i: (-surplus[i], problem.zones[i]))
        recipient = min(range(len(result)), key=lambda i: (surplus[i], problem.zones[i]))
        if surplus[donor] <= 0:
            break
        result[donor] -= 1
        result[recipient] += 1
    return assess(problem, values, tuple(result), status="baseline")


def allocate(reference, epoch, forecasts, policies=PRIMARY, *, cache=None, optimizer=None):
    if epoch.version != reference.version or len(set(policies)) != len(policies):
        raise ValueError("Version mismatch or duplicate policies")
    if any(p not in PRIMARY + ("S01",) for p in policies):
        raise ValueError("Unknown causal policy")
    physical = tuple(dict.fromkeys(ALIASES.get(p, p) for p in policies))
    decisions, failures = {}, {}
    for policy in physical:
        started = perf_counter()
        try:
            if policy == "P01":
                source_id = identity("static-input-v1", reference.id)
                solution = assess(
                    reference.problem, (0,) * 263, reference.problem.reference, status="baseline"
                )
            else:
                source = forecasts[SOURCES[policy]]
                if source.epoch != epoch or source.source != SOURCES[policy]:
                    raise ValueError("Forecast epoch/source mismatch")
                values, source_id = source.complete(), source.id
                if cache and policy in cache:
                    stored = cache[policy]
                    if (
                        stored.epoch != epoch
                        or stored.reference_id != reference.id
                        or stored.input_id != source_id
                        or stored.policy != policy
                    ):
                        raise ValueError("Cached decision identity mismatch")
                    decisions[policy] = stored
                    continue
                solution = (proportional if policy in ("P02", "P03") else optimizer or optimize)(
                    reference.problem, values
                )
            decisions[policy] = Decision(
                epoch, reference.id, source_id, policy, solution, perf_counter() - started
            )
        except (ValueError, KeyError) as exc:
            failures[policy] = str(exc)
    return decisions, failures
