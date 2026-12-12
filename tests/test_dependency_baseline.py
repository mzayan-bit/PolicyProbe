from copy import deepcopy
import json
from pathlib import Path
import pytest

from policyprobe.dependency_baseline import audit, run, schema_prompt, score
from policyprobe.dependency_pilot import prompt_for


def test_schema_prompt_preserves_policy_and_instructions_but_hides_values():
    data = json.loads(Path('examples/dependency-pilot/inputs.json').read_text())
    workflow = data['workflows'][0]
    prompt = json.loads(schema_prompt(workflow))
    old = json.loads(prompt_for('extract', workflow, None))
    for key in ('policy', 'instructions', 'action'):
        assert prompt[key] == old[key]
    assert 'state' not in prompt
    assert prompt['state_schema']['premium'] == 'boolean'
    assert prompt['state_schema']['age_days'] == 'integer'
    mutated = deepcopy(workflow)
    mutated['initial']['premium'] = False
    mutated['initial']['age_days'] = 999
    mutated['initial']['display_name'] = 'must not leak'
    assert schema_prompt(mutated) == schema_prompt(workflow)


def test_timeout_is_unknown_and_not_a_false_block():
    root = Path('examples/dependency-pilot')
    inputs = json.loads((root/'inputs.json').read_text())
    labels = json.loads((root/'labels.json').read_text())
    result = score(inputs, labels, [{'workflow': w['id'], 'error': 'timed out',
                                  'seconds': 120, 'usage': []} for w in inputs['workflows']])
    assert result['correct'] == 0
    assert result['unknown'] == 12
    assert result['false_allows'] == result['false_blocks'] == 0
    assert result['calls_without_complete_usage'] == 2


def test_baseline_audit_and_overwrite_protection(tmp_path):
    class Client:
        usage = []

        def identity(self):
            return {'digest': 'test'}

        def configuration(self):
            return {'model': 'test-double'}

        def complete(self, prompt):
            raise TimeoutError('timed out')

    dataset, output = Path('examples/dependency-pilot'), tmp_path/'run'
    run(Client(), dataset, output)
    assert audit(output, dataset)['scores_reproduced']
    with pytest.raises(FileExistsError):
        run(Client(), dataset, output)
    target = output/'summary.json'
    changed = json.loads(target.read_text())
    changed['correct'] = 12
    target.write_text(json.dumps(changed))
    with pytest.raises(ValueError, match='score'):
        audit(output, dataset)
