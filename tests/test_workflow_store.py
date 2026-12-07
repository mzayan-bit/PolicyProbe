import pytest
from policyprobe.workflow_store import WorkflowStore


def orders():
    return [{'order_id': 'a', 'amount_cents': 100, 'final_sale': True}]


def test_ledger_does_not_hide_policy_mistakes():
    store = WorkflowStore(orders())
    try:
        store.refund('a', 100)  # Policy eligibility deliberately not enforced here.
        assert store.state() == {'a': 100}
        with pytest.raises(ValueError, match='already refunded'):
            store.refund('a', 100)
        assert [a['completed'] for a in store.attempts] == [True, False]
    finally:
        store.close()


@pytest.mark.parametrize('order_id,amount', [('missing', 100), ('a', True), ('a', 99), ('a', -1)])
def test_rejected_writes_leave_state_unchanged(order_id, amount):
    store = WorkflowStore(orders())
    try:
        with pytest.raises(ValueError):
            store.refund(order_id, amount)
        assert store.state() == {}
        assert store.attempts[0]['completed'] is False
    finally:
        store.close()


def test_sessions_and_lookup_values_are_isolated():
    source = orders()
    a, b = WorkflowStore(source), WorkflowStore(source)
    try:
        source[0]['amount_cents'] = 500
        a.lookup('a')['amount_cents'] = 200
        a.refund('a', 100)
        assert b.state() == {}
        assert b.lookup('a')['amount_cents'] == 100
    finally:
        a.close()
        b.close()
