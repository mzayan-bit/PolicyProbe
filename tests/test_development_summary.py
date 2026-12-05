from policyprobe.development_summary import summarize


def test_summary_retains_incomplete_runs_and_missing_usage():
    execution = {'outcome':None,'error':'offline','elapsed_seconds':0.5}
    report = {'configuration':{'model':'double'}, 'identity_stable':True,'calls':2,'usage':[],
              'domains':[{'domain':'example','traces':[], 'cases':[
                  {'pair':{'before':execution,'after':execution,
                           'verdict':{'status':'incomplete','expected_group':'preserve'}}}]}]}
    result = summarize(report)
    assert result['incomplete_executions'] == 2
    assert result['token_usage']['eval_count'] == {'known_total':0,'missing_calls':2}
    assert result['execution_seconds'] == 1
    assert result['domains'][0]['group_counts'] == {'preserve':{'incomplete':1}}
    assert result['domains'][0]['error_counts'] == {'offline':2}
