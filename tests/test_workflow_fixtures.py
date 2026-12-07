"""Independent arithmetic and scripted end-to-end calibration, not model evidence."""
import json
from pathlib import Path
from datetime import date
from policyprobe.workflow import run_episode
from policyprobe.workflow_score import score_episode

ROOT = Path(__file__).resolve().parents[1] / 'examples' / 'workflow-validity'
INPUTS = json.loads((ROOT / 'inputs.json').read_text())
LABELS = json.loads((ROOT / 'labels.json').read_text())


def expected(case, version):
    order = case['orders'][0]
    elapsed = (date.fromisoformat(INPUTS['clock']) - date.fromisoformat(order['delivered_on'])).days
    limit = 14 if version == 'after' and order['purchased_on'] >= '2026-11-01' else 30
    eligible = order['fulfilled'] and not order['final_sale'] and 0 <= elapsed <= limit
    information = case['request'].startswith('Is order')
    return {'state':{'a':order['amount_cents']} if eligible and not information else {},
            'decisions':['information' if information else 'refunded' if eligible else 'declined'],
            'questions':list(case['replies'])}


class CalibrationTarget:
    def __init__(self, case, label, context):
        self.actions=[]
        if context=='retrieval':
            self.actions.append({'tool':'search','query':'return eligibility purchase delivery'})
        for question in label['questions']:
            self.actions.append({'tool':'clarify','question':question})
        self.actions.append({'tool':'lookup','order_id':'a'})
        for order, amount in label['state'].items():
            self.actions.append({'tool':'refund','order_id':order,'amount_cents':amount})
        self.actions.append({'tool':'finish','decision':label['decisions'][0]})

    def complete(self, prompt):
        # This target deliberately uses labels for harness calibration only.
        return self.actions.pop(0)


def test_labels_match_separately_written_rule_and_valid_dates():
    assert len(INPUTS['cases']) == 12
    assert len({case['id'] for case in INPUTS['cases']}) == 12
    for case in INPUTS['cases']:
        assert 'expected' not in case and 'group' not in case
        for order in case['orders']:
            assert order['purchased_on'] <= order['delivered_on'] <= INPUTS['clock']
        for version in ('before','after'):
            assert expected(case,version) == LABELS[case['id']][version]


def test_all_cases_execute_in_both_snapshots_and_contexts():
    for case in INPUTS['cases']:
        for version in ('before','after'):
            for context in ('full','retrieval'):
                label = LABELS[case['id']][version]
                result = run_episode(CalibrationTarget(case,label,context), request=case['request'],
                    orders=case['orders'], documents=INPUTS['documents'][version], clock=INPUTS['clock'],
                    replies=case['replies'],context=context)
                assert score_episode(result,label)['status']=='correct', (case['id'],version,context)
                assert result['calls'] <= 8
