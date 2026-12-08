import json
from policyprobe.workflow_audit import audit


def save(root,name,payload):
    (root/name).write_text(json.dumps(payload))


def test_partial_calls_have_unknown_cost_not_zero(tmp_path):
    save(tmp_path,'manifest.json',{'scope':'timing probe excluded from study','order':[['full','before']]})
    save(tmp_path,'episode-0-event-00.json',{'phase':'call_start','trace':{}})
    result=audit(tmp_path)
    assert result['calls_without_usage']==1
    assert result['input_usage_complete'] is False
    assert result['saved_episodes']==0
    assert result['summary_present'] is False
    assert result['identity_verified'] is False


def test_usage_is_not_double_counted_from_episode_reports(tmp_path):
    save(tmp_path,'manifest.json',{'scope':'study','schedule':{'blocks':[{'episode_ids':['episode-000']}]}})
    usage={'prompt_eval_count':10,'eval_count':20}
    save(tmp_path,'episode-000-event-00.json',{'phase':'call_start','trace':{}})
    save(tmp_path,'episode-000-event-01.json',{'phase':'call_exit','trace':{'usage':[usage]}})
    save(tmp_path,'episode-000.json',{'status':'completed','trace':[{'usage':[usage]}]})
    save(tmp_path,'summary.json',{'identity_stable':True,'usage':[usage]})
    result=audit(tmp_path)
    assert result['known_input_tokens']==10
    assert result['known_output_tokens']==20
    assert result['input_usage_complete']
    assert result['missing_episodes']==[]
