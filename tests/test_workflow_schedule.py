from collections import Counter
import pytest
from policyprobe.workflow_schedule import make_schedule


def test_schedule_balances_snapshots_and_counts_every_control():
    cases = [f'case-{i}' for i in range(12)]
    schedule = make_schedule(cases)
    assert schedule == make_schedule(cases)
    assert schedule['blocks'] != make_schedule(cases, seed=24)['blocks']
    assert schedule['episodes'] == 192
    assert schedule['max_calls'] == 1536
    assert len({e for b in schedule['blocks'] for e in b['episode_ids']}) == 192
    for case in cases:
        for context in ('full','retrieval'):
            blocks = [b for b in schedule['blocks'] if b['case_id']==case and b['context']==context]
            assert Counter(tuple(b['snapshots']) for b in blocks) == {
                ('before','after'):1, ('after','before'):1, ('before','before'):1, ('after','after'):1}


@pytest.mark.parametrize('cases', [[], ['a','a'], ['']])
def test_invalid_case_pool(cases):
    with pytest.raises(ValueError):
        make_schedule(cases)
