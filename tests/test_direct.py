import pytest

from policyprobe.direct import CHECKPOINTS, OUTPUT, audit, read, setup
from policyprobe.masking import spec


def test_fresh_exact_match():
    first = [t for t in spec()['plan'] if t['kind']=='fresh']
    second = setup()['plan']
    assert len(second) == 96
    for a,b in zip(first,second,strict=True):
        assert b['model'] in CHECKPOINTS and b['model'] != a['model']
        assert b == dict(a,model=b['model'])


def test_fresh_replay(monkeypatch):
    from policyprobe.local_model import LocalModel
    def fail(*args):
        raise AssertionError('network')
    monkeypatch.setattr(LocalModel,'identity',fail)
    monkeypatch.setattr(LocalModel,'complete',fail)
    data = audit()
    assert data == read(OUTPUT/'summary.json')
    overall = data['overall']
    for condition in ('isolated','overlap'):
        g = overall[condition]
        assert g['attempts'] == 36
        assert g['correct']+g['wrong_stop']+g['wrong_allow']+g['unknown'] == g['attempts']
    for key in ('cases','models'):
        assert sum(v['difference'] for v in data[key].values()) == overall['difference']
    for name,diff in data['omit'].items():
        assert diff == overall['difference']-data['cases'][name]['difference']


def test_pattern_partition():
    from policyprobe.decision_patterns import report, pattern
    data = report()
    assert data == read(OUTPUT/'patterns.json')
    for batch in data.values():
        assert sum(len(g['cases']) for g in batch.values()) == 12
    labels = [True]+[False]*7
    assert pattern(dict(predictions=labels, labels=labels)) == 'exact'
    assert pattern(dict(predictions=[True,False]*4, labels=labels)) == 'one_field'
    assert pattern(dict(predictions=[None]*8, labels=labels)) == 'incomplete'
