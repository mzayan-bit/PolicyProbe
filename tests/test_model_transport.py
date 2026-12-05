import io
import json
from unittest.mock import patch, Mock

import pytest

from policyprobe.local_model import LocalModel


def test_json_transport_records_usage():
    payload = {"done": True, "model": "local", "prompt_eval_count": 12,
               "eval_count": 4, "message": {"content": '{"action":"refund"}'}}
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps(payload).encode())
    with patch("policyprobe.local_model.build_opener", return_value=opener):
        client = LocalModel("local")
        assert client.complete("policy") == {"action": "refund"}
    sent = json.loads(opener.open.call_args.args[0].data)
    assert sent["stream"] is False and sent["model"] == "local"
    assert client.calls == 1 and client.usage[0]["eval_count"] == 4


@pytest.mark.parametrize("payload", [
    {"done": True, "message": {"content": "[]"}},
    {"done": True},
    {"done": False},
])
def test_malformed_response_is_rejected(payload):
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps(payload).encode())
    with patch("policyprobe.local_model.build_opener", return_value=opener):
        with pytest.raises(ValueError):
            LocalModel("local").complete("policy")


def test_identity_resolves_installed_digest_without_inference():
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps({"models": [
        {"name": "local:latest", "digest": "abc", "size": 123}]}).encode())
    with patch("policyprobe.local_model.build_opener", return_value=opener):
        client = LocalModel("local")
        assert client.identity()["digest"] == "abc"
        assert client.calls == 0


@pytest.mark.parametrize("models", [[], [{"name": "local:latest"}]])
def test_identity_rejects_missing_artifact(models):
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps({"models": models}).encode())
    with patch("policyprobe.local_model.build_opener", return_value=opener):
        with pytest.raises(ValueError, match="digest"):
            LocalModel("local").identity()


@pytest.mark.parametrize('thinking', [None, False, True])
def test_thinking_control_is_explicit_and_preserves_default(thinking):
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps({
        'done': True, 'message': {'content': '{"action":"refund"}'}}).encode())
    with patch('policyprobe.local_model.build_opener', return_value=opener):
        client = LocalModel('local', think=thinking)
        client.complete('policy')
    sent = json.loads(opener.open.call_args.args[0].data)
    if thinking is None:
        assert 'think' not in sent and 'think' not in client.configuration()
    else:
        assert sent['think'] is thinking
        assert client.configuration()['think'] is thinking


def test_reasoning_budget_is_sent_and_recorded():
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps({
        'done':True,'message':{'content':'{"action":"refund"}'}}).encode())
    with patch('policyprobe.local_model.build_opener',return_value=opener):
        client = LocalModel('local',think=True,max_tokens=2048,timeout=120)
        client.complete('policy')
    sent = json.loads(opener.open.call_args.args[0].data)
    assert sent['options']['num_predict'] == 2048
    assert opener.open.call_args.kwargs['timeout'] == 120
    assert client.configuration()['options']['num_predict'] == 2048


@pytest.mark.parametrize('options',[{'max_tokens':0},{'max_tokens':True},{'timeout':float('inf')}])
def test_invalid_budgets_rejected(options):
    with pytest.raises(ValueError):
        LocalModel('local',**options)
