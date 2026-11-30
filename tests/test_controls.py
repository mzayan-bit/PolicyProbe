from policyprobe.controls import run_control
from policyprobe.paired_demo import ACCEPT, DECLINE


def test_agreement_does_not_imply_correctness():
    row = run_control({}, "policy", lambda *args: DECLINE, frozenset([ACCEPT]))
    assert row["outcomes_agree"] is True
    assert row["pair"]["verdict"]["status"] == "persistent_failure"
    assert row["pair"]["before"]["policy_hash"] == row["pair"]["after"]["policy_hash"]


def test_control_measures_variation_and_incomplete_separately():
    outcomes = iter([ACCEPT, DECLINE])
    row = run_control({}, "policy", lambda *args: next(outcomes), frozenset([ACCEPT]))
    assert row["outcomes_agree"] is False
    def unavailable(*args):
        raise ConnectionError("offline")
    row = run_control({}, "policy", unavailable, frozenset([ACCEPT]))
    assert row["outcomes_agree"] is None
