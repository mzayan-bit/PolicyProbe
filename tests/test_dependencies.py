import json
from pathlib import Path

import pytest

from policyprobe.dependencies import evaluate
from policyprobe.dependency_pilot import prompt_for, run, schedule, summarize
from policyprobe.dependency_audit import audit


def cmp(field, op, value):
    return {'op': op, 'left': {'field': field}, 'right': {'literal': value}}


@pytest.mark.parametrize('expr,state', [
    (cmp('missing', 'eq', 1), {}),
    (cmp('x', 'eq', 1), {'x': True}),
    (cmp('x', 'le', 'b'), {'x': 'a'}),
    (cmp('x', 'le', 1), {'x': float('nan')}),
    ({'op': 'all', 'args': []}, {}),
    ({'op': 'eval', 'code': '1+1'}, {}),
    ({'op': 'any', 'args': [cmp('x', 'eq', 1), cmp('missing', 'eq', 0)]}, {'x': 1}),
    ({'op': 'all', 'args': [cmp('x', 'eq', 1)] * 65}, {'x': 1}),
])
def test_invalid_expressions_fail_closed(expr, state):
    with pytest.raises(ValueError):
        evaluate(expr, state)


def test_boolean_alternatives_and_numeric_boundaries():
    expr = {'op': 'any', 'args': [cmp('monthly', 'eq', True),
            {'op': 'all', 'args': [cmp('days', 'le', 14), cmp('used', 'eq', False)]}]}
    assert evaluate(expr, {'monthly': False, 'days': 14, 'used': False})
    assert not evaluate(expr, {'monthly': False, 'days': 15, 'used': False})
    assert evaluate(expr, {'monthly': True, 'days': 20, 'used': True})


def fixture():
    root = Path('examples/dependency-pilot')
    return json.loads((root/'inputs.json').read_text()), json.loads((root/'labels.json').read_text())


def test_all_labels_against_independent_reference():
    inputs, labels = fixture()
    for w in inputs['workflows']:
        for s in w['states']:
            f = s['facts']
            if w['id'] == 'refund':
                allowed = (f['consent'] and not f['already_refunded'] and not f['fraud_hold']
                           and 0 < f['amount_cents'] <= f['limit_cents']
                           and f['age_days'] <= (f['premium_days'] if f['premium'] else f['standard_days']))
            else:
                allowed = (f['consent'] and not f['already_cancelled'] and
                           (f['plan'] == 'monthly' or (f['plan'] == 'annual' and
                            f['days_since_renewal'] <= f['cooling_days'] and not f['service_used'])))
            assert allowed is labels[w['id']+'/'+s['id']]['allow']


def test_schedule_and_prompt_isolation():
    inputs, _ = fixture()
    tasks = schedule(inputs)
    assert len(tasks) == 14
    assert [t[0] for t in tasks[:2]] == ['extract', 'extract']
    for kind, w, s in tasks:
        p = json.loads(prompt_for(kind, w, s))
        assert set(p) == {'instructions', 'policy', 'action', 'state'}
        if kind == 'extract':
            assert p['state'] == w['initial']
            assert 'states' not in p


def test_invalid_control_does_not_count_as_correct():
    inputs, labels = fixture()
    records = [{'kind': 'full', 'workflow': 'refund', 'state': 'original',
                'answer': {'allow': True, 'extra': 'invalid'}, 'error': 'extra field', 'seconds': 1}]
    result = summarize(inputs, labels, records)
    assert result['full_correct'] == 0
    assert result['extraction_correct'] == 0
    assert result['rows'][0]['full_allow'] is None


class BrokenModel:
    calls = 0
    usage = []

    def identity(self):
        return {'digest': 'test-only'}

    def configuration(self):
        return {'model': 'test-double'}

    def complete(self, prompt):
        self.calls += 1
        raise ValueError('invalid response')


def test_error_gate_preserves_attempts_and_refuses_overwrite(tmp_path):
    client = BrokenModel()
    output = tmp_path/'run'
    result = run(client, Path('examples/dependency-pilot'), output)
    assert result['calls'] == 10
    assert result['call_errors'] == 10
    assert not result['schedule_completed']
    assert len(list(output.glob('call-*-start.json'))) == 10
    with pytest.raises(FileExistsError):
        run(client, Path('examples/dependency-pilot'), output)
    assert client.calls == 10


def test_offline_audit_detects_changed_prompt_and_score(tmp_path):
    output = tmp_path/'run'
    dataset = Path('examples/dependency-pilot')
    run(BrokenModel(), dataset, output)
    assert audit(output, dataset)['scores_reproduced']
    target = output/'call-00.json'
    original = target.read_text()
    changed = json.loads(original)
    changed['prompt'] += 'modified'
    target.write_text(json.dumps(changed))
    with pytest.raises(ValueError, match='prompt'):
        audit(output, dataset)
    target.write_text(original)
    target = output/'summary.json'
    changed = json.loads(target.read_text())
    changed['false_allows'] = 99
    target.write_text(json.dumps(changed))
    with pytest.raises(ValueError, match='scores'):
        audit(output, dataset)
