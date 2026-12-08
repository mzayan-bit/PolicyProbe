from policyprobe.workflow_diagnostics import components


def test_unnecessary_question_is_not_reported_as_wrong_final_state():
    report={'status':'completed','state':{'a':100},'decision':'refunded',
            'questions':['order_id'],'write_attempts':[{'completed':True}]}
    expected={'state':{'a':100},'decisions':['refunded']}
    result=components(report,expected)
    assert result['final_state_matches'] and result['final_decision_matches']
    assert result['clarification_matches'] is False


def test_partial_state_match_does_not_imply_completion():
    report={'status':'incomplete','state':{},'decision':None,'questions':[], 'write_attempts':[]}
    result=components(report,{'state':{},'decisions':['declined']})
    assert result['final_state_matches']
    assert result['completed'] is False
    assert result['final_decision_matches'] is None
