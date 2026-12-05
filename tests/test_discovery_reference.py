from itertools import combinations
import pytest
from policyprobe.discovery_reference import chance, reference


def test_probability_matches_exhaustive_subsets():
    for size in range(1,7):
        for failures in range(size+1):
            for budget in range(size+1):
                sets = list(combinations(range(size),budget))
                actual = sum(any(i < failures for i in subset) for subset in sets)/len(sets)
                assert chance(size,failures,budget) == pytest.approx(actual)


def test_incomplete_cases_produce_bounds_not_false_certainty():
    report = {'domains':[{'domain':'x','cases':[{'pair':{'verdict':{'status':'incomplete'}}},
                                               {'pair':{'verdict':{'status':'correct_transition'}}}]}]}
    row = reference(report)['domains'][0]['budgets'][0]
    assert row['discovery_lower'] == 0
    assert row['discovery_upper'] == 0.5
