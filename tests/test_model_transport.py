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
