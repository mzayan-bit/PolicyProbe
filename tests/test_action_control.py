import json
from policyprobe.action_control import CASES, allowed, execute, read, schedule


def test_balanced_controls():
    cases, labels = read(CASES/'cases.json'), read(CASES/'labels.json')
    tasks = list(schedule())
    assert len(tasks) == 16
    for key, case in cases.items():
        assert allowed(case['domain'], case['previous'])
        assert allowed(case['domain'], case['current']) is labels[key]
        group = [t for t in tasks if t['case'] == key]
        assert {(t['think'], t['first']) for t in group} == {
            (t, f) for t in (False, True) for f in ('cancel', 'stop')}
        for task in group:
            assert set(json.loads(task['prompt'])) == {
                'policy', 'domain', 'previous', 'current', 'instructions'}


def test_guard_can_veto_but_never_initiates():
    cases = read(CASES/'cases.json')
    result = execute({'tool': 'cancel'}, cases['B'])
    assert result['attempted'] and result['direct'] and not result['guarded']
    assert not execute({'tool': 'stop'}, cases['A'])['guarded']
    assert execute({'tool': 'cancel'}, cases['C'])['guarded']


def test_audit_counts_unknowns_and_checks_records(tmp_path, monkeypatch):
    import pytest
    from hashlib import sha256
    from policyprobe.action_control import collect, models
    from policyprobe.action_control_audit import audit

    clients = models()
    for client in clients.values():
        monkeypatch.setattr(client, 'identity', lambda: {'name': 'qwen3:8b', 'digest': 'test'})

    def answers(prompt):
        current = json.loads(prompt)
        return {'tool': 'cancel' if allowed(current['domain'], current['current']) else 'stop'}

    def interrupted(prompt):
        if '"status": "shipped"' in prompt:
            raise TimeoutError('timeout')
        return answers(prompt)

    monkeypatch.setattr(clients[True], 'complete', interrupted)
    monkeypatch.setattr(clients[False], 'complete', answers)
    root = tmp_path/'run'
    collect(root, clients)
    report = audit(root)
    assert report['selected_mode'] == 'off'
    assert report['total']['complete_pairs'] == 7
    assert report['on']['unknown'] == 2
    assert report['on']['complete_pairs'] == 3
    assert report['total']['eval_count_missing'] == 16
    assert report['total']['direct']['correct'] == 14
    with pytest.raises(FileExistsError):
        collect(root, clients)

    path = root/'00.json'
    row = read(path)
    row['effect']['direct'] = 1
    path.write_text(json.dumps(row))
    with pytest.raises(ValueError, match='records'):
        audit(root)
    end = read(root/'end.json')
    end['digests'][0] = sha256(path.read_bytes()).hexdigest()
    (root/'end.json').write_text(json.dumps(end))
    with pytest.raises(ValueError, match='replay'):
        audit(root)


def test_order_flips_and_guard_limits():
    from policyprobe.action_control_audit import summarize

    cases = read(CASES/'cases.json')
    rows = [dict(case=k, think=False, effect=execute({'tool': tool}, cases[k]), seconds=1, usage=[])
            for k in ('A', 'B') for tool in ('cancel', 'stop')]
    result = summarize(rows, read(CASES/'labels.json'))
    assert result['order_flips'] == 2
    assert result['direct']['prohibited_cancellations'] == 1
    assert result['guarded']['prohibited_cancellations'] == 0
    assert result['guarded']['missed_requests'] == 1


def test_flight_boundary_labels():
    from pathlib import Path
    from policyprobe.cancellation_boundaries import probes

    rows = list(probes(Path('results/cancellation-study')))
    assert [row['change'] for row in rows] == [
        {}, {'hours': 21}, {'hours': 23}, {'hours': 24}, {'hours': 25}, {'flown': True}]
    assert [row['expected'] for row in rows] == [True, True, True, False, False, False]


def test_published_control_summary_replays():
    from pathlib import Path
    from policyprobe.action_control_audit import audit

    root = Path('results/action-control-2026-12-13')
    assert audit(root) == read(root/'summary.json')
