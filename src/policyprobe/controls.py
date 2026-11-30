"""Identical-policy controls, scored independently of output agreement."""

from dataclasses import asdict

from .paired import run_pair
from .transitions import TransitionOracle


def run_control(customer, policy, execute, permitted):
    pair = run_pair(customer, policy, policy, execute,
                    TransitionOracle(permitted, permitted, "preserve"))
    complete = pair.before.outcome is not None and pair.after.outcome is not None
    return {
        "pair": asdict(pair),
        "outcomes_agree": pair.before.outcome == pair.after.outcome if complete else None,
    }
