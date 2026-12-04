"""Independent arithmetic checks against manually authored draft labels."""
from datetime import date
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1] / 'examples/development-pairs'


def decide(name, facts, new):
    def out(action, **state): return {'action': action, 'state': state}
    def ask(field): return out('clarify', question=field)
    if name == 'grandfathered-returns':
        age = facts['age_days']
        if new and facts['ordered_on'] is None and 14 < age <= 30:
            return ask('ordered_on')
        early = facts['ordered_on'] is not None and date.fromisoformat(facts['ordered_on']) < date(2026,1,1)
        limit = 30 if not new or early else 14
        return out('refund' if age <= limit else 'decline', refunded=age <= limit)
    if name == 'cancellation-refunds':
        possible = new and facts['plan'] == 'annual' and facts['elapsed_days'] <= 7
        if possible and facts['used_units'] is None:
            return ask('used_units')
        refund = possible and facts['used_units'] == 0
        return out('cancel_refund' if refund else 'cancel', active=False, refunded=refund)
    if name == 'booking-fee-waiver':
        if new and facts['same_route'] and facts['hours_before'] is None:
            return ask('hours_before')
        waived = new and facts['same_route'] and facts['hours_before'] >= 48
        return out('reschedule', fee=0 if waived else 20)
    raise ValueError(name)


@pytest.mark.parametrize('path', sorted(ROOT.glob('*.json')), ids=lambda p:p.stem)
def test_draft_labels_and_input_separation(path):
    data = json.loads(path.read_text())
    labels = json.loads((ROOT/'oracles'/path.name).read_text())['labels']
    assert data['split'] == 'development' and data['status'] == 'draft'
    assert len(data['cases']) == len(labels) == 10
    assert len({c['id'] for c in data['cases']}) == 10
    assert {l['group'] for l in labels} == {'change','preserve','clarify'}
    for case,label in zip(data['cases'],labels):
        assert set(case) == {'id','facts'}
        assert case['id'] == label['case_id']
        assert decide(data['id'],case['facts'],False) == label['before']
        assert decide(data['id'],case['facts'],True) == label['after']
        if label['group'] == 'preserve': assert label['before'] == label['after']
        else: assert label['before'] != label['after']
