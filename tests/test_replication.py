import json
from itertools import combinations

import pytest

from policyprobe.replication import MODELS, ORACLE, body, decode, fixtures, manifest


def test_splits_and_reference_labels():
    cases = dict(fixtures())
    assert len(cases) == 6
    assert sum(len(w['grid']) for w in cases.values()) == 112
    for case, w in cases.items():
        assert all(f not in w['examples'] for f in w['grid'])
        assert all(f in w['grid'] for f in w['probes'])
        assert len({tuple(f.values()) for f in w['grid']}) == len(w['grid'])
        assert w['screens']['uniform'] == [[0, a, b] for a, b in combinations(range(1, 6), 2)]
        assert w['screens']['targeted'] == [[0, 2, 3]]
        for f in w['grid'] + w['examples']:
            values = list(f.values())
            a, b = values[:2]
            expected = {
                'schedule': lambda: a in (5, 6, 10) and b in (0, 58, 59) and values[2],
                'username': lambda: a not in (1, 33) and b is False,
                'comment': lambda: b or a in (50, 51, 55),
                'channel': lambda: a not in (998, 999) and b not in (3900, 3999),
                'approval': lambda: values[:3] == [True, False, False],
                'recovery': lambda: not b and a in (0, 1, 27, 28, 29),
            }[case]()
            assert ORACLE[case](*values) is expected


def test_paired_prompts_no_labels():
    tasks = manifest()['plan']
    assert len(tasks) == 72
    for model in MODELS:
        for case, w in fixtures():
            group = [t for t in tasks if t['model'] == model and t['case'] == case]
            assert len(group) == 6
            for a, b in [(0, 1), (2, 3)]:
                x, y = [body(group[i], w) for i in (a, b)]
                assert x.pop('format') != y.pop('format')
                assert x == y
                prompt = json.loads(group[a]['prompt'])
                assert set(prompt) == {'action', 'instructions', 'policy',
                                       'state' if a == 0 else 'state_schema'}


def test_invalid_rule_is_not_a_denial():
    w = dict(fixtures())['schedule']
    with pytest.raises(ValueError):
        decode({'kind':'fresh'}, w, '{"allow":0}')
    with pytest.raises(ValueError):
        decode({'kind':'values','format':'plain'}, w, '{"expression":{"op":"unknown"}}')


def test_fallback_and_exact_random_selection():
    from policyprobe.replication_audit import evaluate_rule, summarize

    w = dict(fixtures())['comment']
    fresh = [dict(result=True, seconds=2), dict(result=False, seconds=3)]
    invalid = dict(model=MODELS[0], case='comment', kind='types', format='plain', seconds=1)
    unknown = evaluate_rule(invalid, w, fresh)
    assert not unknown['valid']
    for metrics in unknown['screens'].values():
        assert metrics['accepted'] == 0
        assert metrics['fallback_calls'] == 2
        assert metrics['seconds'] == 6
    assert summarize([unknown])['screens']['targeted']['conditional_error'] is None

    # Missing the author exception passes four of five alternatives.
    expr = dict(op='ge', left={'field':'reputation'}, right={'literal':50})
    result = evaluate_rule(dict(invalid, result=expr), w, fresh)
    assert result['passed'] == [True, True, True, True, False, True]
    assert result['screens']['targeted']['probe_wrong_stop'] == 1
    assert result['screens']['all_six']['accepted'] == 0
    assert result['screens']['uniform']['accepted'] == pytest.approx(6/10)
    assert result['screens']['uniform']['seconds'] == pytest.approx(3)
    assert result['screens']['uniform']['probe_wrong_stop'] == pytest.approx(0.6)


def test_checked_reference_can_reach_full_coverage():
    from policyprobe.replication_audit import evaluate_rule

    case = 'recovery'
    w = dict(fixtures())[case]
    expr = dict(op='all', args=[
        dict(op='lt', left={'field':'completed_days'}, right={'literal':30}),
        dict(op='eq', left={'field':'permanent'}, right={'literal':False})])
    row = dict(model=MODELS[0], case=case, kind='types', format='restricted',
               seconds=1, result=expr)
    item = evaluate_rule(row, w, [dict(error='timeout', seconds=90)]*2)
    for screen, values in item['screens'].items():
        assert values['clean'] == (screen != 'reject')
        assert values['probe_unknown'] == (2 if screen == 'reject' else 0)


def test_replication_offline(monkeypatch):
    from policyprobe.local_model import LocalModel
    from policyprobe.replication import RUN, read
    from policyprobe.replication_audit import audit
    from policyprobe.replication_report import render

    def fail(*args):
        raise AssertionError('unexpected model call')

    monkeypatch.setattr(LocalModel, 'identity', fail)
    monkeypatch.setattr(LocalModel, 'complete', fail)
    data = audit()
    assert data == read(RUN/'summary.json')
    assert render(data) == (RUN/'viewer.html').read_text().strip()
    assert data['cost']['calls'] == 72
    assert len(data['probes']) == 24
    assert len(data['rules']) == 48
    for item in data['rules']:
        screens = item['screens']
        assert screens['all_six']['accepted'] <= screens['targeted']['accepted'] <= screens['initial']['accepted']
        assert screens['all_six']['accepted'] <= screens['uniform']['accepted'] <= screens['initial']['accepted']
        if not item['valid']:
            assert all(not s['accepted'] for s in screens.values())
        for k in ('wrong_allow','wrong_stop'):
            assert (k in item['witnesses']) == bool(item['grid'][k])
    for metric in ('bad_allow','bad_stop','clean'):
        family_diffs = [g['screens']['targeted'][metric]-g['screens']['uniform'][metric]
                        for g in data['families'].values()]
        assert data['difference'][metric] == pytest.approx(sum(family_diffs)/48, abs=1e-6)


def test_tampered_replication_rejected(tmp_path):
    from shutil import copytree
    from policyprobe.replication import RUN
    from policyprobe.replication_audit import audit

    copytree(RUN, tmp_path/'study')
    root = tmp_path/'study'
    (root/'00-start.json').write_text('{}')
    with pytest.raises(ValueError, match='request'):
        audit(root)
    (root/'00.json').write_text('{}')
    with pytest.raises(ValueError, match='end'):
        audit(root)


def test_exact_sensitivity_matches_main_expectation():
    from policyprobe.replication import RUN, read
    from policyprobe.replication_sensitivity import sensitivity
    result = sensitivity()
    assert result == read(RUN/'sensitivity.json')
    expected = read(RUN/'summary.json')['overall']['screens']['uniform']['erroneous']
    assert result['uniform']['expected_faulty'] == pytest.approx(expected)
    assert result['uniform']['selections'] == 10**6
    for row in result.values():
        assert sum(r['probability'] for r in row['distribution']) == pytest.approx(1)
        assert sum(r['count'] for r in row['distribution']) == row['selections']
