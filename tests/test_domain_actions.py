import pytest
from policyprobe.domain_actions import execute


def test_cancel_refund_updates_both_records_and_next_session_resets():
    result, ledger = execute('cancellation-refunds', {'action':'cancel_refund'})
    assert ledger['before'] == [1,0,0,0]
    assert ledger['after'] == [0,1,0,0]
    result, ledger = execute('cancellation-refunds', {'action':'cancel'})
    assert ledger['before'] == [1,0,0,0]
    assert ledger['after'] == [0,0,0,0]
    assert dict(result.state) == {'active':'false','refunded':'false'}


def test_reschedule_charges_chosen_fee_without_enforcing_policy():
    result, ledger = execute('booking-fee-waiver', {'action':'reschedule','fee':20})
    assert ledger['after'][2:] == [1,20]
    assert dict(result.state) == {'fee':'20'}
    for value in [True, '20', -1, 21]:
        with pytest.raises(ValueError, match='fee'):
            execute('booking-fee-waiver', {'action':'reschedule','fee':value})


def test_clarification_has_no_side_effects_and_wrong_field_is_rejected():
    _, ledger = execute('grandfathered-returns', {'action':'clarify','question':'ordered_on'})
    assert ledger['before'] == ledger['after']
    with pytest.raises(ValueError, match='unsupported field'):
        execute('grandfathered-returns', {'action':'clarify','question':'age'})
