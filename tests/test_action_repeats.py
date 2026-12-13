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


def test_disagreement_directions_and_unknowns():
    from policyprobe.repeat_audit import compare

    rows = [dict(block=b, first=first, effect=dict(direct=first == 'cancel'))
            for b in range(4) for first in ('cancel', 'stop')]
    result = compare(rows)
    assert result['interpretation'] == 'stable opposite choices'
    assert result['cancel_only_when_cancel_first'] == 4
    assert result['cancel_only_when_stop_first'] == 0
    assert result['within']['stop']['pairs'] == 6
    rows[0].pop('effect')
    result = compare(rows)
    assert result['missing_pairs'] == 1
    assert result['within']['cancel']['pairs'] == 3
    assert result['interpretation'] == 'incomplete'
    rows[1]['effect']['direct'] = True
    result = compare(rows)
    assert result['within']['stop']['disagreements'] == 3
    assert result['interpretation'] == 'identical prompt varied'


def test_repeat_audit_checks_failures_and_preserves_partial_runs(tmp_path, monkeypatch):
    import pytest
    from policyprobe.action_repeats import collect, models
    from policyprobe.repeat_audit import audit

    model = models()[True]
    identity = manifest()['identity']
    monkeypatch.setattr(model, 'identity', lambda: identity)

    def timeout(prompt):
        raise TimeoutError('timeout')

    monkeypatch.setattr(model, 'complete', timeout)
    root = tmp_path/'failed'
    collect(root, model)
    report = audit(root)
    assert report['totals']['unknown'] == report['totals']['eval_count_missing'] == 16
    assert report['cases']['D']['missing_pairs'] == 4
    with pytest.raises(FileExistsError):
        collect(root, model)
    (root/'00.json').write_text('{}')
    with pytest.raises(ValueError, match='end'):
        audit(root)
    identities = iter((identity, {}))
    monkeypatch.setattr(model, 'identity', lambda: next(identities))
    partial = tmp_path/'partial'
    with pytest.raises(ValueError, match='model changed'):
        collect(partial, model)
    assert (partial/'00.json').exists() and not (partial/'end.json').exists()
    with pytest.raises(ValueError, match='incomplete'):
        audit(partial)


def test_direction_is_independent_of_call_sequence():
    from policyprobe.repeat_audit import compare

    rows = [dict(block=t['block'], first=t['first'], effect=dict(direct=t['first'] == 'stop'))
            for t in manifest()['plan'] if t['case'] == 'D']
    result = compare(rows)
    assert result == compare(list(reversed(rows)))
    assert result['cancel_only_when_stop_first'] == 4
    assert result['cancel_only_when_cancel_first'] == 0
    assert result['within']['cancel']['disagreements'] == 0
    for row in rows:
        row['effect']['direct'] = False
    assert compare(rows)['interpretation'] == 'same choice across orders'


def test_all_december_13_reports_replay_without_inference(monkeypatch):
    from policyprobe.local_model import LocalModel
    from policyprobe.research_replay import verify

    def offline(*args):
        raise AssertionError('replay attempted inference or model discovery')

    monkeypatch.setattr(LocalModel, 'identity', offline)
    monkeypatch.setattr(LocalModel, 'complete', offline)
    verify()
