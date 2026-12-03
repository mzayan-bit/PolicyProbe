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


def test_default_prompt_keeps_original_text_and_records_exact_input():
    import hashlib
    import json
    client = Mock(model="test-double")
    client.complete.return_value = {"action": "refund"}
    agent = LocalReturnAgent(client)
    customer = {"age": 10, "premium": False}
    agent(customer, OLD)
    expected = ('Apply the supplied return policy to this customer. Return JSON with "action" '
                'equal to refund, decline, or clarify. For clarification include "question" '
                'equal to premium_status. Age is elapsed calendar days since purchase. '
                'Null premium means unknown. Do not invent missing information.\n'
                + json.dumps({"policy": OLD, "customer": customer}))
    assert client.complete.call_args.args[0] == expected
    assert agent.traces[0]["prompt"] == expected
    assert agent.traces[0]["prompt_hash"] == hashlib.sha256(expected.encode()).hexdigest()


def test_balanced_prompt_does_not_override_model_action():
    client = Mock(model="test-double")
    client.complete.return_value = {"action": "decline"}
    agent = LocalReturnAgent(client, "premium-return-v2")
    result = agent({"age": 10, "premium": False}, OLD)
    assert result == DECLINE  # Wrong choice must survive to independent scoring.
    assert agent.traces[0]["prompt_version"] == "premium-return-v2"


def test_unknown_prompt_rejected_before_inference():
    import pytest
    client = Mock(model="test-double")
    with pytest.raises(ValueError, match="prompt"):
        LocalReturnAgent(client, "unknown")
    client.complete.assert_not_called()
