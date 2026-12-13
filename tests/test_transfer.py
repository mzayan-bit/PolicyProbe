import json
from pathlib import Path
from shutil import copytree

import pytest

from policyprobe.transfer import ROOT, interpret, read, schedule, setup
from policyprobe.transfer_audit import audit, score

RUN = Path('results/transfer-2026-12-13')


def test_schedule_has_no_label_or_future_state_leakage():
    tasks = setup()['plan']
    assert len(tasks) == 32
    for case in 'EFGH':
        assert {(t['kind'], t['positive_first']) for t in tasks if t['case'] == case} == {
            (k, first) for k in ('tool', 'boolean') for first in (False, True)}
    for task in tasks:
        prompt = json.loads(task['prompt'])
        assert not {'labels', 'updates', 'expected'} & prompt.keys()
        if task['kind'] == 'types':
            assert 'state' not in prompt and 'state_schema' in prompt
        if task['kind'] == 'values':
            assert prompt['state'] == read(ROOT/'inputs.json')[task['case']]['initial']


def test_commands_and_unknowns():
    task = next(t for t in schedule() if t['kind'] == 'boolean' and t['case'] == 'H')
    for bad in ({'allow': 1}, {'allow': 'true'}, {'allow': False, 'extra': True}):
        with pytest.raises(ValueError):
            interpret(task, bad)
    assert interpret(task, {'allow': True}) == dict(attempted=True, direct=True,
                                                    permit=False, guarded=False)
    assert score([None, True, False], [False, False, True]) == dict(
        correct=0, wrong_allow=1, wrong_stop=1, unknown=1)


def test_audit_detects_missing_and_modified_records(tmp_path):
    root = tmp_path/'copy'
    copytree(RUN, root)
    (root/'0-00.json').write_text('{}')
    with pytest.raises(ValueError, match='end'):
        audit(root)
    (root/'0-00.json').unlink()
    with pytest.raises(ValueError, match='incomplete'):
        audit(root)


def test_reproduces_transfer():
    assert audit(RUN) == read(RUN/'summary.json')
