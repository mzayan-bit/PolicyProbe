from copy import deepcopy
import json
from pathlib import Path

import pytest
from policyprobe.target_comparison import compare_targets


def fixture():
    return json.loads((Path(__file__).parents[1] /
                       'results/local-pilot/qwen25-v1-2026-12-03.json').read_text())


def test_allows_different_models_but_requires_fixed_prompt():
    first = fixture()
    second = deepcopy(first)
    second['model'] = 'other'
    second['provenance']['client_configuration']['model'] = 'other'
    second['model_identity_before']['digest'] = 'other-digest'
    second['model_identity_after']['digest'] = 'other-digest'
    result = compare_targets([first, second])
    assert result['policy_calls'] == 96
    assert result['targets'][0]['summary']['model_calls'] == 48
    second['provenance']['prompt_version'] = 'different'
    with pytest.raises(ValueError, match='prompt_version'):
        compare_targets([first, second])


def test_rejected_responses_and_errors_are_not_hidden():
    report = fixture()
    report['traces'][0]['response'] = {'action': 'clarify', 'question': 'age'}
    report['traces'][0]['action_executed'] = False
    report['pairs'][0]['pair']['before']['error'] = 'invalid question'
    result = compare_targets([report, deepcopy(report)])
    assert result['targets'][0]['rejected_response_count'] == 1
    assert result['targets'][0]['execution_error_counts'] == {'invalid question': 1}


def test_unmatched_settings_and_identity_rejected():
    first = fixture()
    second = deepcopy(first)
    second['provenance']['client_configuration']['options']['temperature'] = 1
    with pytest.raises(ValueError, match='settings'):
        compare_targets([first, second])
    second = deepcopy(first)
    second['model_identity_stable'] = False
    with pytest.raises(ValueError, match='identity'):
        compare_targets([first, second])
