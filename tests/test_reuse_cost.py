from pathlib import Path

from policyprobe.cancellation import read
from policyprobe.reuse_cost import audit, replay


def test_costs_match_archived_calls():
    results = audit()
    assert results == read(Path('results/reuse-cost-2026-12-13.json'))
    for batch in results.values():
        for arms in batch['workflows'].values():
            assert arms['changed'] == arms['fresh']
            assert arms['continue']['combined']['calls'] == 0
            for arm in ('values', 'types'):
                item = arms[arm]
                assert item['combined']['calls'] == item['fresh_calls'] + 1
                if item['initial_prediction'] is not True:
                    assert item['fresh_calls'] == 5
                    assert item['decisions'] == arms['fresh']['decisions']


def test_unusable_rule_and_failed_fallback_charge_both():
    w = dict(id='x', initial={'ok': True}, states=[
        dict(id='start', facts={'ok': True}), dict(id='a', facts={'ok': False}),
        dict(id='b', facts={'ok': True})])
    labels = {'x/a': {'allow': False}, 'x/b': {'allow': True}}
    bad = dict(seconds=3, usage=[], error='timeout')
    good = dict(seconds=1, usage=[dict(prompt_eval_count=5, eval_count=2)], answer={'allow': True})
    result = replay(w, 'values', bad, {'a': bad, 'b': good}, labels)
    assert result['combined']['seconds'] == 7
    assert result['mean_single_seconds'] == 5
    assert result['combined']['eval_count_missing'] == 2
    assert result['unknown'] == 1
    assert result['wrong_allow'] == result['wrong_stop'] == 0
    changed = replay(w, 'changed', None, {'a': bad}, labels)
    assert changed['fresh_calls'] == 1
    assert changed['decisions'] == {'a': None, 'b': True}
