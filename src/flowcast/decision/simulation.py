"""Outcome-only hindsight entry point, separate from causal policy allocation."""

from time import perf_counter

from flowcast.decision.contracts import Decision, identity
from flowcast.decision.optimization import optimize


def hindsight(reference, outcome, cutoff):
    if (
        outcome.epoch.version != reference.version
        or cutoff < outcome.released_at
        or any(v is None for v in outcome.values)
    ):
        raise ValueError("Complete released hindsight outcomes required")
    started = perf_counter()
    solution = optimize(reference.problem, outcome.values)
    return Decision(
        outcome.epoch,
        reference.id,
        identity("noncausal-outcome-v1", [outcome.values, outcome.provenance.sha256]),
        "H01",
        solution,
        perf_counter() - started,
    )
