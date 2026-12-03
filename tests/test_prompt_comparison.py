from copy import deepcopy
import json
from pathlib import Path

import pytest
from policyprobe.prompt_comparison import compare


@pytest.fixture
def report():
    path = Path(__file__).parents[1] / 'results/local-pilot/qwen25-v1-2026-12-03.json'
    return json.loads(path.read_text())


def test_comparison_recomputes_counts_and_cost(report):
    other = deepcopy(report)
    other['summary'] = {}  # Do not trust cached summary fields.
    result = compare(report, other)
    assert result['total_model_calls'] == 96
    assert result['conditions'][0]['summary'] == result['conditions'][1]['summary']


@pytest.mark.parametrize('field', ['policies', 'schedule', 'model'])
def test_unmatched_conditions_rejected(report, field):
    other = deepcopy(report)
    other[field] = None
    with pytest.raises(ValueError, match='unmatched'):
        compare(report, other)


def test_changed_customer_or_identity_rejected(report):
    other = deepcopy(report)
    other['pairs'][0]['customer']['age'] += 1
    with pytest.raises(ValueError, match='customer'):
        compare(report, other)
    other = deepcopy(report)
    other['model_identity_stable'] = False
    with pytest.raises(ValueError, match='identity'):
        compare(report, other)
