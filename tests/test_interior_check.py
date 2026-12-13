from shutil import copytree

import pytest

from policyprobe.interior_check import CHECKPOINTS, OUTPUT, audit, setup
from policyprobe.masking import read, spec


def test_prompts_reused_on_distinct_checkpoints():
    old = [t for t in spec()['plan'] if t['kind'] != 'fresh']
    new = setup()['plan']
    assert len(new) == 24
    for a, b in zip(old, new, strict=True):
        assert b['model'] in CHECKPOINTS
        assert a['model'] != b['model']
        assert dict(a, model=b['model']) == b


def test_interior_replay(tmp_path, monkeypatch):
    from policyprobe.local_model import LocalModel
    def fail(*args):
        raise AssertionError('network')
    monkeypatch.setattr(LocalModel,'identity',fail)
    monkeypatch.setattr(LocalModel,'complete',fail)
    report = audit()
    assert report == read(OUTPUT/'summary.json')
    assert report['overall']['attempts'] == report['cost']['calls'] == 24
    for method in ('near','interior','random'):
        for metric in ('clean','faulty'):
            for group in ('models','cases'):
                assert sum(g[method][metric] for g in report[group].values()) == pytest.approx(
                    report['overall'][method][metric])
    copytree(OUTPUT,tmp_path/'run')
    (tmp_path/'run/00-start.json').write_text('{}')
    with pytest.raises(ValueError, match='request'):
        audit(tmp_path/'run')
