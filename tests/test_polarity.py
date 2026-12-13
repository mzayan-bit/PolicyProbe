import json
import pytest

from policyprobe.polarity import decision, OUT, read, tasks
from policyprobe.polarity_audit import audit


def test_true_deny_means_not_allowed():
    for value in [True, False]:
        for question in ('allow','deny'):
            row = dict(done=True, reason='stop',content=json.dumps({question:value}))
            assert decision(row,question) is (value if question=='allow' else not value)
            with pytest.raises(ValueError):
                decision(row,'deny' if question=='allow' else 'allow')
    with pytest.raises(ValueError):
        decision(dict(done=True,content='{"deny":0}'),'deny')


def test_matched_prompts_and_order():
    pairs = {}
    for t in tasks():
        group = pairs.setdefault((t['model'],t['case'],t['state']),{})
        group[t['question']] = t
    assert len(pairs)==192
    for group in pairs.values():
        a,b = group['allow'], group['deny']
        assert a['cycle'] != b['cycle']
        pa,pb = json.loads(a['prompt']),json.loads(b['prompt'])
        assert pb['instructions'].count('"deny"')==2
        pb['instructions'] = pb['instructions'].replace('is denied','is allowed').replace('"deny"','"allow"')
        assert json.dumps(pa) == json.dumps(pb)


def test_independent_counts_and_replay():
    d = audit()
    assert d == read(OUT/'summary.json')
    pairs = {}
    for i, t in enumerate(tasks()):
        raw = read(OUT/f'{i:03}.json')
        answer = json.loads(raw['content'])[t['question']]
        pairs.setdefault((t['model'],t['case'],t['state']),[]).append(answer)
    # Opposite question meanings imply opposite raw booleans for consistent decisions.
    assert d['flips'] == sum(a==b for a,b in pairs.values())
    assert sum(g['to_approval']+g['to_denial'] for g in d['switches'].values())==d['flips']
