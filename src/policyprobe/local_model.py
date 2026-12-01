"""Optional Ollama client for locally served models."""

import json
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from urllib.parse import urlsplit


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class LocalModel:
    def __init__(self, model, endpoint="http://127.0.0.1:11434"):
        parsed = urlsplit(endpoint)
        if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "::1"):
            raise ValueError("use an HTTP endpoint on a literal loopback address")
        if parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ("", "/"):
            raise ValueError("endpoint must contain only host and port")
        if not model.strip():
            raise ValueError("model name is required")
        self.model = model
        self.endpoint = endpoint.rstrip("/")
        self.calls = 0
        self.usage = []

    def configuration(self):
        return {"endpoint": self.endpoint, "model": self.model, "format": "json",
                "options": {"temperature": 0, "num_predict": 512}, "timeout_seconds": 60}

    def complete(self, prompt):
        request = Request(self.endpoint + "/api/chat", data=json.dumps({
            "model": self.model, "stream": False, "format": "json",
            "messages": [{"role": "user", "content": prompt}],
            "options": self.configuration()["options"],
        }).encode(), headers={"Content-Type": "application/json"})
        self.calls += 1
        opener = build_opener(ProxyHandler({}), NoRedirect())
        with opener.open(request, timeout=60) as response:
            payload = json.load(response)
        self.usage.append({key: payload.get(key) for key in
                           ("model", "prompt_eval_count", "eval_count", "total_duration")})
        if payload.get("done") is not True:
            raise ValueError("model response is incomplete")
        try:
            answer = json.loads(payload["message"]["content"])
        except (KeyError, TypeError) as exc:
            raise ValueError("model response is missing text content") from exc
        if not isinstance(answer, dict):
            raise ValueError("model must return a JSON object")
        return answer
