"""Descriptive components alongside the unchanged strict workflow verdict."""


def components(report, expected):
    completed = report['status'] == 'completed'
    return {
        'completed':completed,
        'final_state_matches':report['state']==expected['state'],
        'final_decision_matches':report['decision'] in expected['decisions'] if completed else None,
        'clarification_matches':report['questions']==expected.get('questions',[]),
        'clarification_count':len(report['questions']),
        'rejected_write_attempts':sum(not a['completed'] for a in report['write_attempts']),
        'note':'Components do not replace the strict verdict. Matching state after an incomplete run does not establish successful execution.'}
