import json
from pathlib import Path
import shutil

import pytest
from policyprobe.development_pilot import run

ROOT = Path(__file__).parents[1]/'examples/development-pairs'


class Client:
    def __init__(self):
        self.calls, self.usage, self.prompts = 0, [], []
    def identity(self): return {'digest':'double'}
    def configuration(self): return {'model':'double'}
    def complete(self, prompt):
        self.calls += 1
        self.prompts.append(prompt)
        if '"action":"cancel"' in prompt: return {'action':'cancel'}
        if '"action":"reschedule"' in prompt: return {'action':'reschedule','fee':20}
        return {'action':'refund'}


def test_runner_executes_all_cases_and_keeps_labels_out_of_prompts():
    client = Client()
    result = run(client, ROOT)
    assert result['calls'] == 60
    assert len(result['domains']) == 3
    assert result['identity_stable']
    assert all('expected' not in p and '"group"' not in p and 'case_id' not in p for p in client.prompts)
    for domain in result['domains']:
        assert len(domain['traces']) == 20
        assert any(row['pair']['verdict']['status'] != 'correct_transition' for row in domain['cases'])
        for trace in domain['traces']:
            assert trace['ledger']['before'] == [1,0,0,0]


def test_rejects_answer_fields_in_public_cases_before_inference(tmp_path):
    shutil.copytree(ROOT, tmp_path/'data')
    path = tmp_path/'data/grandfathered-returns.json'
    data = json.loads(path.read_text()); data['cases'][0]['expected'] = 'refund'
    path.write_text(json.dumps(data))
    client = Client()
    with pytest.raises(ValueError, match='candidate fields'):
        run(client, tmp_path/'data')
    assert client.calls == 0
