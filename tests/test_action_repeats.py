from itertools import pairwise, permutations

from policyprobe.action_repeats import BLOCKS, manifest


def test_counterbalanced_repeats():
    assert sorted(pair for block in BLOCKS for pair in pairwise(block)) == list(permutations(range(4), 2))
    assert all(sorted(column) == list(range(4)) for column in zip(*BLOCKS))
    tasks = manifest()['plan']
    assert len(tasks) == 16
    assert len({task['prompt'] for task in tasks}) == 4
    for i in range(4):
        assert {(t['case'], t['first']) for t in tasks if t['block'] == i} == {
            (case, first) for case in 'CD' for first in ('cancel', 'stop')}
