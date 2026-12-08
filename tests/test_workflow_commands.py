import pytest
from policyprobe.workflow_commands import command_without_reason


def test_only_finish_explanation_is_removed_without_changing_original():
    answer={'tool':'finish','decision':'declined','reason':'outside window','amount_cents':10}
    normalized=command_without_reason(answer)
    assert normalized=={'tool':'finish','decision':'declined','amount_cents':10}
    assert answer['reason']=='outside window'
    refund={'tool':'refund','order_id':'a','amount_cents':10,'reason':'extra'}
    assert command_without_reason(refund)==refund


@pytest.mark.parametrize('reason',[None,1,[],{}])
def test_finish_reason_requires_text(reason):
    with pytest.raises(ValueError):
        command_without_reason({'tool':'finish','decision':'declined','reason':reason})
