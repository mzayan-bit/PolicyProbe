"""Seeded block order and balanced policy order for paired pilot runs."""

from random import Random


def make_schedule(case_count, repeats, controls=False, seed=0):
    if type(seed) is not int:
        raise ValueError("schedule seed must be an integer")
    if type(case_count) is not int or case_count < 1 or type(repeats) is not int or repeats < 1:
        raise ValueError("case count and repeats must be positive integers")
    rng = Random(seed)
    indices = list(range(case_count))
    rng.shuffle(indices)
    starts = {case: position % 2 for position, case in enumerate(indices)}
    schedule = []
    for repeat in range(repeats):
        block = []
        for case in range(case_count):
            block.append({"case_index": case, "repeat": repeat, "kind": "transition",
                          "after_first": bool((starts[case] + repeat) % 2)})
            if controls:
                for snapshot in ("before", "after"):
                    block.append({"case_index": case, "repeat": repeat,
                                  "kind": "control", "snapshot": snapshot})
        rng.shuffle(block)
        schedule.extend(block)
    return schedule
