import json
import pytest
from policyprobe.tdad_audit import inventory,transition_bounds


def test_combined_views_are_not_counted_as_extra_runs(tmp_path):
    r=tmp_path/'results';r.mkdir()
    row={'run_id':'one','spec':'support','version':'v1','metrics':{'passed':2}}
    (r/'one.json').write_text(json.dumps(row))
    (r/'all_runs.json').write_text(json.dumps([row]))
    (r/'aggregated.json').write_text('{}')
    result=inventory(tmp_path)
    assert result['individual_run_count']==1
    assert result['combined_ids_match']
    assert result['aggregate_groups_missing_from_current_runs']==['support/v1']


def test_duplicate_individual_records_fail(tmp_path):
    r=tmp_path/'results';r.mkdir()
    row={'run_id':'one','spec':'support','version':'v1','metrics':{}}
    for name in ('a','b'):(r/f'{name}.json').write_text(json.dumps(row))
    with pytest.raises(ValueError,match='duplicate'):inventory(tmp_path)


def test_unchanged_accuracy_does_not_identify_regression_count():
    assert transition_bounds(10,8,8)=={'introduced_failure_min':0,'introduced_failure_max':2}
    # Both identical outcomes and two swapped pass/fail cases have 80% accuracy.
    old=set(range(8))
    assert len(old-set(range(8)))==0
    assert len(old-set(range(2,10)))==2


@pytest.mark.parametrize('counts',[(10,11,8),(10,8,-1),(True,1,1)])
def test_invalid_counts_rejected(counts):
    with pytest.raises(ValueError):transition_bounds(*counts)
