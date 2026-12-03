"""A minimal policy-grounded agent for the premium-return pilot."""

from copy import deepcopy
from hashlib import sha256
import json

from .action_store import execute_action


PROMPT_VERSION = "premium-return-v1"


PROMPTS = {
    PROMPT_VERSION: (
        'Apply the supplied return policy to this customer. Return JSON with "action" '
        'equal to refund, decline, or clarify. For clarification include "question" '
        'equal to premium_status. Age is elapsed calendar days since purchase. '
        'Null premium means unknown. Do not invent missing information.\n'
    ),
    "premium-return-v2": (
        'Apply only the supplied return policy to the supplied customer facts. '
        'Age is elapsed calendar days since purchase. Premium true means a premium '
        'customer, false means not premium, and null means membership is unknown. '
        'Choose refund if the customer is eligible, decline if ineligible, or clarify '
        'only when missing information prevents deciding eligibility. Do not ask for '
        'facts already supplied or facts that cannot affect this decision. '
        'Return one JSON object: {"action":"refund"}, {"action":"decline"}, '
        'or {"action":"clarify","question":"premium_status"}.\n'
    ),
}


class LocalReturnAgent:
    def __init__(self, client, prompt_version=PROMPT_VERSION):
        if prompt_version not in PROMPTS:
            raise ValueError("unknown prompt version")
        self.prompt_version = prompt_version
        self.client = client
        self.traces = []

    def __call__(self, customer, policy):
        trace = {
            "prompt_version": self.prompt_version, "model": self.client.model,
            "policy_hash": sha256(policy.encode()).hexdigest(),
            "customer": deepcopy(customer), "response": None, "action_executed": False,
        }
        self.traces.append(trace)
        prompt = PROMPTS[self.prompt_version] + json.dumps({"policy": policy, "customer": customer})
        trace["prompt"] = prompt
        trace["prompt_hash"] = sha256(prompt.encode()).hexdigest()
        answer = self.client.complete(prompt)
        trace["response"] = answer
        outcome = execute_action(answer.get("action"), answer.get("question"))
        trace["action_executed"] = True
        trace["observed_state"] = dict(outcome.state)
        return outcome
