from policyprobe.paired import run_pair
from policyprobe.paired_demo import ACCEPT, DECLINE
from policyprobe.transitions import TransitionOracle


def test_reversed_execution_preserves_semantic_sides_and_oracle():
    calls = []
    def execute(customer, policy):
        calls.append(policy)
        return ACCEPT if policy == "old" else DECLINE
    oracle = TransitionOracle(frozenset([ACCEPT]), frozenset([DECLINE]), "change")
    result = run_pair({}, "old", "new", execute, oracle, after_first=True)
    assert calls == ["new", "old"]
    assert result.before.outcome == ACCEPT
    assert result.after.outcome == DECLINE
    assert result.verdict.status == "correct_transition"


def test_failed_first_execution_keeps_second_result():
    def execute(customer, policy):
        if policy == "new":
            raise ConnectionError("offline")
        return ACCEPT
    oracle = TransitionOracle(frozenset([ACCEPT]), frozenset([DECLINE]), "change")
    result = run_pair({}, "old", "new", execute, oracle, after_first=True)
    assert result.after.outcome is None
    assert result.before.outcome == ACCEPT
    assert result.verdict.status == "incomplete"
