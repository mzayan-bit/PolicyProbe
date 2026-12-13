from pathlib import Path

from policyprobe.action_control import allowed
from policyprobe.cancellation import DATA, read
from policyprobe.dependencies import evaluate
from policyprobe.rule_grid import audit, states


def test_grid_against_decision_table():
    for workflow in read(DATA/'inputs.json')['workflows']:
        domain = workflow['id']
        rows = list(states(domain, workflow['initial']))
        assert len(rows) == len({tuple(sorted(r.items())) for r in rows})
        assert len(rows) == {'order': 18, 'reservation': 144}[domain]
        assert rows.count(workflow['initial']) == 1
        for facts in rows:
            if domain == 'order':
                expected = (facts['status'], facts['confirmed'], facts['reason']) in {
                    ('pending', True, 'mistake'), ('pending', True, 'unwanted')}
            else:
                assert not facts['covered'] or facts['insured']
                if facts['flown']:
                    expected = False
                elif facts['hours'] in (20, 21, 23):
                    expected = True
                else:
                    expected = any(facts[k] for k in ('airline_cancelled', 'business', 'covered'))
            assert allowed(domain, facts) is expected


def test_grid_witnesses_reproduce_and_pair_counts_balance():
    root = Path('results/cancellation-study')
    results = audit(root)
    assert results == read(Path('results/rule-grid-2026-12-13.json'))
    for i, workflow in enumerate(read(DATA/'inputs.json')['workflows']):
        domain = workflow['id']
        initial = workflow['initial']
        for arm, summary in results[domain].items():
            rule = read(root/arm/f'call-{i:02}.json')['answer']['expression']
            for key, prediction in [('wrong_stop', False), ('wrong_allow', True)]:
                record = summary[key]
                assert (record['witness'] is None) == (record['count'] == 0)
                if record['count']:
                    facts = initial | record['witness']
                    assert evaluate(rule, facts) is prediction
                    assert allowed(domain, facts) is not prediction
            assert summary['initial_correct'] == (evaluate(rule, initial) == allowed(domain, initial))
            for item in summary['fields'].values():
                assert item['missed'] + item['reversed'] <= item['pairs']
