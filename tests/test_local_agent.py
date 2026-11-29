from unittest.mock import Mock

from policyprobe.local_agent import LocalReturnAgent
from policyprobe.paired import run_pair
from policyprobe.paired_demo import OLD, NEW, ACCEPT, DECLINE
from policyprobe.transitions import TransitionOracle


def test_agent_choices_execute_in_separate_ledgers():
    client = Mock(model="test-double")
    client.complete.side_effect = [{"action": "refund"}, {"action": "decline"}]
    agent = LocalReturnAgent(client)
    oracle = TransitionOracle(frozenset([ACCEPT]), frozenset([DECLINE]), "change")
    result = run_pair({"age": 20, "premium": False}, OLD, NEW, agent, oracle)
    assert result.verdict.status == "correct_transition"
    assert agent.traces[0]["observed_state"]["refunded"] == "true"
    assert agent.traces[1]["observed_state"]["refunded"] == "false"
    assert all("expected" not in call.args[0] for call in client.complete.call_args_list)


def test_invalid_model_action_becomes_incomplete():
    client = Mock(model="test-double")
    client.complete.side_effect = [{"action": "delete"}, {"action": "refund"}]
    agent = LocalReturnAgent(client)
    oracle = TransitionOracle(frozenset([ACCEPT]), frozenset([ACCEPT]), "preserve")
    result = run_pair({"age": 10, "premium": False}, OLD, NEW, agent, oracle)
    assert result.verdict.status == "incomplete"
    assert agent.traces[0]["action_executed"] is False
    assert result.after.outcome == ACCEPT
