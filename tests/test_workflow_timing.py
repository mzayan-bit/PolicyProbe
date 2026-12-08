import json
from pathlib import Path
import pytest
from policyprobe.workflow_timing import run

DATASET=Path(__file__).resolve().parents[1]/'examples'/'workflow-validity'


class Client:
    def __init__(self):
        self.calls=0
        self.usage=[]
        self.identity_calls=0

    def identity(self):
        self.identity_calls+=1
        return {'digest':str(self.identity_calls)}

    def configuration(self):
        return {'test_double':True}

    def complete(self,prompt):
        self.calls+=1
        self.usage.append({'prompt_eval_count':10,'eval_count':5})
        return {'tool':'finish','decision':'declined'}


def test_probe_order_cost_and_changed_identity_are_preserved(tmp_path):
    output=tmp_path/'probe'
    result=run(Client(),output,DATASET)
    assert result['calls']==4
    assert result['identity_stable'] is False
    assert len(result['usage'])==4
    episodes=[json.loads((output/f'episode-{i}.json').read_text()) for i in range(4)]
    assert [(e['context'],e['snapshot']) for e in episodes]==[
        ('full','before'),('full','after'),('retrieval','before'),('retrieval','after')]
    assert result['projected_study_seconds']==pytest.approx(result['seconds']*48)
    assert len(list(output.glob('*-event-*.json')))==8
    with pytest.raises(FileExistsError):
        run(Client(),output,DATASET)
