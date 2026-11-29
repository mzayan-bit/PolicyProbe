"""A minimal policy-grounded agent for the premium-return pilot."""

from copy import deepcopy
from hashlib import sha256
import json

from .action_store import execute_action


PROMPT_VERSION = "premium-return-v1"


class LocalReturnAgent:
    def __init__(self, client):
        self.client = client
        self.traces = []

    def __call__(self, customer, policy):
        trace = {
            "prompt_version": PROMPT_VERSION, "model": self.client.model,
            "policy_hash": sha256(policy.encode()).hexdigest(),
            "customer": deepcopy(customer), "response": None, "action_executed": False,
        }
        self.traces.append(trace)
        answer = self.client.complete(
            'Apply the supplied return policy to this customer. Return JSON with "action" '
            'equal to refund, decline, or clarify. For clarification include "question" '
            'equal to premium_status. Age is elapsed calendar days since purchase. '
            'Null premium means unknown. Do not invent missing information.\n'
            + json.dumps({"policy": policy, "customer": customer})
        )
        trace["response"] = answer
        outcome = execute_action(answer.get("action"), answer.get("question"))
        trace["action_executed"] = True
        trace["observed_state"] = dict(outcome.state)
        return outcome
