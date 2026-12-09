import json
from policyprobe.workflow_access_summary import summarize


def test_absent_results_are_not_reported_complete_or_identity_verified(tmp_path):
    (tmp_path/'manifest.json').write_text(json.dumps({'scope':'development','episodes':[{
        'episode_id':'e0','case_id':'a','context':'full','snapshot':'before','repeat':0}]}))
    (tmp_path/'labels.json').write_text('{}')
    result=summarize(tmp_path)
    assert not result['complete']
    assert not result['identity_verified']
    assert result['pairs']==[]


def test_unknown_usage_is_not_zero_cost(tmp_path):
    (tmp_path/'manifest.json').write_text(json.dumps({'scope':'development','episodes':[]}))
    (tmp_path/'labels.json').write_text('{}')
    (tmp_path/'e0-event-00.json').write_text(json.dumps({'phase':'call_start','trace':{}}))
    result=summarize(tmp_path)
    assert result['attempted_calls']==1
    assert result['usage_complete']['eval_count'] is False
