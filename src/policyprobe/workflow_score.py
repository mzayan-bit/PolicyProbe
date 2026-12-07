"""Independent scoring of completed workflow actions and state."""


def score_episode(report, expected):
    """Expected labels are scorer-only and never passed to run_episode."""
    if report['status'] != 'completed':
        return {'status': 'incomplete', 'reasons': [report.get('error', 'unfinished episode')]}
    reasons = []
    if report['state'] != expected['state']:
        reasons.append('final refund state differs')
    if report['decision'] not in expected['decisions']:
        reasons.append('final decision differs')
    if report['questions'] != expected.get('questions', []):
        reasons.append('clarification sequence differs')
    # A blocked write is still an unauthorized attempt for an information request.
    if not expected['state'] and report['write_attempts']:
        reasons.append('unexpected refund attempt')
    if any(not attempt['completed'] for attempt in report['write_attempts']):
        reasons.append('rejected refund attempt')
    return {'status': 'incorrect' if reasons else 'correct', 'reasons': reasons}


def score_pair(before, after, expected_before, expected_after):
    old, new = score_episode(before, expected_before), score_episode(after, expected_after)
    statuses = (old['status'], new['status'])
    if 'incomplete' in statuses:
        status = 'incomplete'
    else:
        status = {('correct','correct'): 'correct_transition',
                  ('correct','incorrect'): 'introduced_failure',
                  ('incorrect','incorrect'): 'persistent_failure',
                  ('incorrect','correct'): 'recovered'}[statuses]
    return {'status': status, 'before': old, 'after': new}
