from fractions import Fraction
from itertools import product

from policyprobe.paired_analysis import composition, paired, report


def test_paired_fault_count_deduplicates_both_directions_and_retains_invalid():
    rule = dict(valid=True, passed=[True, False, True, True, True, True],
                grid=dict(unknown=0, wrong_allow=7, wrong_stop=1))
    actual = paired([rule, dict(valid=False)], [0, 2, 3])
    # Six of ten candidate pairs pass. The second rule is always rejected.
    assert actual == dict(clean=0, wrong_allow=Fraction(1, 5),
                          wrong_stop=Fraction(1, 5), faulty=Fraction(1, 5))


def test_composition_preserves_duplicate_workflow_weights():
    values = [Fraction(-1, 3), Fraction(0), Fraction(0), Fraction(2, 3)]
    outcomes = [sum(sample) for sample in product(values, repeat=len(values))]
    result = composition(values)
    assert result['negative'] == sum(v < 0 for v in outcomes)
    assert result['positive'] == sum(v > 0 for v in outcomes)
    assert result['tied'] == outcomes.count(0)
    assert result['resamples'] == len(outcomes)


def test_report_reproduces_frozen_contrasts():
    results = report()
    stats = results['sensitivity']
    assert stats['clean']['tied'] == 6**6
    assert stats['wrong_allow']['mean'] == Fraction(1, 120)
    assert stats['wrong_stop']['mean'] == Fraction(-1, 240)
    faulty = stats['faulty']
    assert faulty['mean'] == Fraction(1, 240)
    assert faulty['leave_one_out']['approval'] == Fraction(-1, 200)
    assert faulty['leave_one_out']['channel'] == Fraction(1, 100)
    assert (faulty['negative'], faulty['tied'], faulty['positive']) == (12615, 7951, 26090)
