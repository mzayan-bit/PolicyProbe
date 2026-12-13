from collections import Counter
from itertools import product
import json
from shutil import copytree

import pytest

from policyprobe.masking import DOUBLE, SINGLE, RUN, SUITES, fixtures, read, spec
from policyprobe.masking_audit import audit, mutants, screen


def test_design_and_no_label_leakage():
    cases = dict(fixtures())
    plan = spec()['plan']
    assert len(plan) == 120
    assert len(cases) == 6
    assert sum(sum(w['labels']) for w in cases.values()) == 24
    for name, w in cases.items():
        assert len({tuple(s.values()) for s in w['near']+w['far']}) == 16
        for field in w['initial']:
            assert {s[field] for s in w['near']}.isdisjoint({s[field] for s in w['far']})
        for masks in [SINGLE, DOUBLE]:
            assert all(w['labels'][i] != w['labels'][0] for i in masks)
        for m in {t['model'] for t in plan}:
            group = [t for t in plan if t['model']==m and t['case']==name]
            assert Counter(t['kind'] for t in group) == {'types':1, 'values':1, 'fresh':8}
            assert sorted(t['mask'] for t in group[2:]) == list(range(8))
            for t in group:
                p = json.loads(t['prompt'])
                assert set(p) == {'policy','action','instructions',
                                  'state_schema' if t['kind']=='types' else 'state'}
                if t['kind']=='values':
                    assert p['state']==w['initial']
                if t['kind']=='fresh':
                    assert p['state']==w['near'][t['mask']]


def test_uniform_expectation_exhaustive():
    labels = [True]+[False]*7
    for bits in product((True,False), repeat=8):
        s = screen(bits, bits, labels)
        good = sum(x == y for x,y in zip(bits[1:], labels[1:]))
        expected = int(bits[0])*good*(good-1)*(good-2)/(7*6*5)
        assert s['accepted']['random'] == pytest.approx(expected)
        assert s['accepted']['full'] <= s['accepted']['isolated'] <= s['accepted']['anchor']
        assert s['accepted']['full'] <= s['accepted']['overlap'] <= s['accepted']['anchor']
    unknown = screen([None]*8,[None]*8,labels)
    assert unknown['errors']['unknown']==8
    assert not any(unknown['accepted'].values())
    assert len(SUITES['random']) == 35


def test_positive_controls_are_separate():
    m = mutants()
    assert m['attempts']==m['hidden_repeated']==18
    assert m['screens']['isolated']['faulty']==0
    assert m['screens']['overlap']['faulty']==18
    assert m['screens']['random']['faulty']==pytest.approx(18*4/7)
    # Passing isolation alone is possible for an unrelated error on a double.
    labels = [True]+[False]*7
    bad = labels.copy()
    bad[3] = True
    s = screen(bad,bad,labels)
    assert s['accepted']['isolated'] and not s['accepted']['overlap']


def test_complete_offline_audit(monkeypatch):
    from policyprobe.local_model import LocalModel
    def offline(*args):
        raise AssertionError('local replay attempted model access')
    monkeypatch.setattr(LocalModel,'identity',offline)
    monkeypatch.setattr(LocalModel,'complete',offline)
    d = audit()
    expected = read(RUN/'summary.json')
    # Python 3.12 changed float summation. Keep every other field exact.
    for name in ('accepted', 'faulty', 'wrong_allow', 'wrong_stop'):
        counts = expected['mutants']['screens']['random']
        counts[name] = pytest.approx(counts[name], rel=0, abs=1e-12)
    assert d == expected
    assert d['cost']['calls'] == 120
    assert len(d['rules']) == 24 and len(d['fresh']) == 12
    for k in ['isolated','overlap']:
        assert d['fresh_summary'][k]['attempts']==36
    for method, stats in d['overall']['screens'].items():
        assert stats['faulty']+stats['clean']==pytest.approx(stats['accepted'])
        for metric in ['clean','faulty','accepted']:
            assert sum(d['groups'][k]['screens'][method][metric] for k in ('all','any')) == pytest.approx(stats[metric])


def test_refuse_incomplete_or_changed_evidence(tmp_path):
    root = tmp_path/'run'
    copytree(RUN,root)
    (root/'000.json').write_text('{}')
    with pytest.raises(ValueError,match='end'):
        audit(root)
    (root/'000.json').unlink()
    with pytest.raises(ValueError,match='missing'):
        audit(root)


def test_viewer():
    from policyprobe.masking_report import render
    html = render(audit())
    assert html == (RUN/'viewer.html').read_text().strip()
    assert html.count('<details>') == 30
    assert html.count('<table class="truth">') == 6


def test_interior_suites_and_random_expectation():
    from math import comb
    from policyprobe.interior import design, analyze
    from policyprobe.masking import CHECKS
    result = analyze()
    assert result == read(RUN/'interior.json')
    for name, w in fixtures():
        pool, held = design(name)
        assert pool[:8] == w['near']
        assert len(held) == 53 and len(pool) == 11
        assert len({tuple(s.items()) for s in pool+held}) == 64
        assert all(CHECKS[name](*s.values()) for s in pool[8:])
        assert all(sum(a!=b for a,b in zip(s.values(),w['initial'].values())) == 1 for s in pool[8:])
    for row in result['rules']:
        if row['acceptance']['near']:
            available = 7 + sum(row['extra_passed'])
            assert row['acceptance']['random'] == pytest.approx(comb(available,7)/120)
