import json
from pathlib import Path

import pytest

from policyprobe.structured import ROOT, check, manifest, read
from policyprobe.structured_audit import audit
from policyprobe.transfer_grid import STRUCTURED, grid, report


def test_schema_contains_no_solution_literals():
    for task in manifest()['plan']:
        schema = task['schema']
        assert 'initial' not in json.dumps(schema)
        terms = schema['properties']['expression']['properties']['args']['items']
        assert set(terms['properties']['left']['properties']['field']['enum']) == set(
            read(ROOT/'inputs.json')[task['case']]['initial'])
        assert 'enum' not in terms['properties']['right']['properties']['literal']


def test_check_rejects_unknown_fields_and_wrong_types():
    task = manifest()['plan'][0]
    for field, literal in [('unknown', 0), ('hold', 0), ('count', True)]:
        term = dict(op='eq', left=dict(field=field), right=dict(literal=literal))
        with pytest.raises(ValueError):
            check(task, dict(expression=dict(op='all', args=[term])))


def test_truth_table_exclusions():
    for name, w in read(ROOT/'inputs.json').items():
        states = list(grid(name))
        assert len({tuple(sorted(s.items())) for s, _ in states}) == len(states)
        assert sum(y for _, y in states) == {'museum': 228, 'library': 20}[name]
        for u, (label, _) in zip(w['updates'], read(ROOT/'labels.json')[name], strict=True):
            assert [y for s, y in states if s == w['initial'] | u] == [label]


def test_offline_reproduction(monkeypatch):
    from policyprobe.local_model import LocalModel
    def offline(*args):
        raise AssertionError('model access')
    monkeypatch.setattr(LocalModel, 'identity', offline)
    monkeypatch.setattr(LocalModel, 'complete', offline)
    assert audit(STRUCTURED) == read(STRUCTURED/'summary.json')
    assert report() == read(STRUCTURED/'grid.json')


def test_screens_with_extra_labels_cannot_add_rules():
    from policyprobe.rule_screen import screens
    results = screens()
    assert results == read(STRUCTURED/'screen.json')
    for mode in results.values():
        assert len([x for x in mode if x.startswith('pair')]) == 10
        assert mode['plus_preserving'] == mode['pair_2_3']
        for r in mode.values():
            assert all(k in mode['initial']['accepted_ids'] for k in r['accepted_ids'])
            assert all(k in r['accepted_ids'] for k in mode['all_six']['accepted_ids'])
