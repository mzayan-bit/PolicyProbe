from copy import deepcopy
from policyprobe.workflow_score import score_episode, score_pair

EXPECTED = {'state': {'a':100}, 'decisions':['refunded']}
GOOD = {'status':'completed', 'state':{'a':100}, 'decision':'refunded', 'questions':[],
        'write_attempts':[{'order_id':'a','amount_cents':100,'completed':True}]}


def test_promise_and_wrong_approval_are_not_successes():
    promise = deepcopy(GOOD)
    promise['state'] = {}
    promise['write_attempts'] = []
    assert score_episode(promise, EXPECTED)['status'] == 'incorrect'
    assert score_episode(GOOD, {'state':{}, 'decisions':['declined']})['status'] == 'incorrect'
    assert score_pair(GOOD, promise, EXPECTED, EXPECTED)['status'] == 'introduced_failure'
    assert score_pair(promise, promise, EXPECTED, EXPECTED)['status'] == 'persistent_failure'
    assert score_pair(promise, GOOD, EXPECTED, EXPECTED)['status'] == 'recovered'


def test_incomplete_is_not_wrong_denial():
    assert score_episode({'status':'incomplete','error':'timeout'}, EXPECTED)['status'] == 'incomplete'


def test_duplicate_attempt_remains_visible():
    report = deepcopy(GOOD)
    report['write_attempts'].append({'completed':False})
    assert 'rejected refund attempt' in score_episode(report, EXPECTED)['reasons']


def test_information_request_and_unnecessary_clarification():
    report = {'status':'completed','state':{},'decision':'information','questions':[], 'write_attempts':[]}
    expected = {'state':{},'decisions':['information']}
    assert score_episode(report, expected)['status'] == 'correct'
    report['questions'] = ['order_id']
    assert score_episode(report, expected)['status'] == 'incorrect'
    report['questions'] = []
    report['write_attempts'] = [{'completed':False}]
    assert 'unexpected refund attempt' in score_episode(report, expected)['reasons']
