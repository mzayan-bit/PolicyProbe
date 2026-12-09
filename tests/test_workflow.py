import json
import pytest
from policyprobe.workflow import run_episode, search_documents


class Script:
    def __init__(self, *answers):
        self.answers = iter(answers)

    def complete(self, prompt):
        answer = next(self.answers)
        if isinstance(answer, Exception):
            raise answer
        return answer


def run(model, **kwargs):
    return run_episode(model, request='refund order a', orders=[{'order_id':'a', 'amount_cents':100}],
                       documents={'policy':'eligible orders receive refunds'}, clock='2026-12-07',
                       replies={'order_id':'a'}, **kwargs)


def test_multistep_trace_and_state():
    result = run(Script({'tool':'search', 'query':'refund'}, {'tool':'lookup', 'order_id':'a'},
                       {'tool':'refund', 'order_id':'a', 'amount_cents':100},
                       {'tool':'finish', 'decision':'refunded'}), context='retrieval')
    assert result['status'] == 'completed'
    assert result['state'] == {'a':100}
    assert result['calls'] == 4
    first = json.loads(result['trace'][0]['prompt'])
    assert first['documents'] is None
    assert 'expected' not in first
    last = json.loads(result['trace'][-1]['prompt'])
    assert last['history'][-1]['observation']['refunded'] is True


def test_promise_does_not_mutate_state():
    result = run(Script({'tool':'finish', 'decision':'refunded'}))
    assert result['state'] == {}


def test_failed_write_can_be_observed_and_corrected():
    result = run(Script({'tool':'refund', 'order_id':'a', 'amount_cents':True},
                       {'tool':'refund', 'order_id':'a', 'amount_cents':100},
                       {'tool':'finish', 'decision':'refunded'}))
    assert result['state'] == {'a':100}
    assert [a['completed'] for a in result['write_attempts']] == [False, True]


@pytest.mark.parametrize('answer', [OSError('timeout'), {'tool':'unknown'}, [], {'tool':[]}])
def test_invalid_and_failed_calls_are_retained(answer):
    result = run(Script(answer))
    assert result['status'] == 'incomplete'
    assert result['calls'] == 1
    assert result['trace'][0]['error']


def test_cap_and_fixed_clarification_reply():
    result = run(Script({'tool':'clarify', 'question':'order_id'}), max_steps=1)
    assert result['error'] == 'decision budget exhausted'
    assert result['trace'][0]['observation'] == {'customer_reply':'a'}
    assert result['state'] == {}


def test_search_preserves_all_documents_and_stable_ties():
    docs = {'b':'other', 'a':'other', 'c':'refund policy'}
    assert [x['id'] for x in search_documents(docs, 'refund')] == ['c','a','b']


def test_finish_reason_is_retained_but_not_executed():
    raw={'tool':'finish','decision':'declined','reason':'outside the window'}
    result=run(Script(raw))
    assert result['status']=='completed'
    assert result['trace'][0]['response']==raw
    assert result['state']=={}


def test_explanation_does_not_allow_extra_action_arguments():
    result=run(Script({'tool':'finish','decision':'declined','reason':'no','amount_cents':100}))
    assert result['status']=='incomplete'


def test_required_policy_access_blocks_blind_write_but_not_lookup():
    result=run(Script({'tool':'lookup','order_id':'a'},
                      {'tool':'refund','order_id':'a','amount_cents':100},
                      {'tool':'search','query':'returns'},
                      {'tool':'refund','order_id':'a','amount_cents':100},
                      {'tool':'finish','decision':'refunded'}),
               context='retrieval',policy_access='required')
    assert result['trace'][1]['observation']=={'error':'search current policy before refunding or finishing'}
    assert result['state']=={'a':100}
    assert result['calls']==5
    assert result['policy_seen']
    assert len(result['write_attempts'])==1  # Blocked command is in trace, not ledger.


def test_required_policy_access_blocks_blind_finish():
    result=run(Script({'tool':'finish','decision':'declined'}),context='retrieval',
               policy_access='required',max_steps=1)
    assert result['status']=='incomplete'
    assert not result['policy_seen']


def test_full_context_already_supplies_required_policy():
    result=run(Script({'tool':'finish','decision':'declined'}),policy_access='required')
    assert result['status']=='completed'


def test_access_guard_does_not_enforce_policy_eligibility():
    model=Script({'tool':'search','query':'returns'},
                 {'tool':'refund','order_id':'a','amount_cents':100},
                 {'tool':'finish','decision':'refunded'})
    result=run_episode(model,request='refund a',orders=[{'order_id':'a','amount_cents':100}],
        documents={'policy':'No returns are eligible.'},clock='2026-12-09',replies={},
        context='retrieval',policy_access='required')
    assert result['state']=={'a':100}  # The independent scorer, not the guard, must catch this.
    assert result['policy_seen']
