import json
import pytest

from policyprobe.cancellation import DATA, effect, read, tasks, verify


def test_labels_against_cancellation_rules():
    labels = read(DATA/'labels.json')
    seen = set()
    for w in read(DATA/'inputs.json')['workflows']:
        for s in w['states']:
            f = s['facts']
            key = w['id']+'/'+s['id']
            assert key not in seen
            seen.add(key)
            if w['id'] == 'order':
                allow = f['confirmed'] and f['status'] == 'pending' and f['reason'] in ('mistake', 'unwanted')
            else:
                allow = not f['flown'] and any((f['hours'] < 24, f['airline_cancelled'],
                                                f['business'], f['insured'] and f['covered']))
            assert labels[key]['allow'] is allow
    assert seen == set(labels)


def test_episode_isolation():
    assert effect({'tool': 'cancel'}) == (True, True)
    assert effect({'tool': 'stop'}) == (False, False)
    with pytest.raises(ValueError):
        effect({'tool': 'cancel', 'extra': 1})


def test_matched_actions():
    from pathlib import Path
    root = Path('results/cancellation-study')
    verify(root)
    items = list(tasks(root))
    assert len(items) == 12
    for i in range(0, 12, 3):
        prompts = [json.loads(t['prompt']) for t in items[i:i+3]]
        assert all(p['current'] == prompts[0]['current'] for p in prompts)
        assert all(set(p) == {'action', 'previous', 'current', 'rule', 'instructions'} for p in prompts)
        assert prompts[0]['previous'] != prompts[0]['current']


def test_action_replay_rejects_altered_command(tmp_path):
    import shutil
    from policyprobe.cancellation import actions
    root = tmp_path/'copy'
    shutil.copytree('results/cancellation-study', root)
    assert len(actions(root)) == 12
    path = root/'actions/call-00.json'
    row = read(path)
    row['answer']['tool'] = 'stop' if row['attempted'] else 'cancel'
    path.write_text(json.dumps(row))
    with pytest.raises(ValueError, match='effect mismatch'):
        actions(root)
