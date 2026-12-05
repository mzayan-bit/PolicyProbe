"""Optional Ollama client for locally served models."""

import json
import math
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from urllib.parse import urlsplit


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class LocalModel:
    def __init__(self, model, endpoint="http://127.0.0.1:11434", *, think=None, max_tokens=512, timeout=60):
        parsed = urlsplit(endpoint)
        if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "::1"):
            raise ValueError("use an HTTP endpoint on a literal loopback address")
        if parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ("", "/"):
            raise ValueError("endpoint must contain only host and port")
        if not model.strip():
            raise ValueError("model name is required")
        if think is not None and type(think) is not bool:
            raise ValueError("think must be a boolean or None")
        if type(max_tokens) is not int or max_tokens < 1:
            raise ValueError("max_tokens must be a positive integer")
        if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be positive and finite")
        self.max_tokens, self.timeout = max_tokens, timeout
        self.think = think
        self.model = model
        self.endpoint = endpoint.rstrip("/")
        self.calls = 0
        self.usage = []

    def configuration(self):
        config = {"endpoint": self.endpoint, "model": self.model, "format": "json",
                  "options": {"temperature": 0, "num_predict": self.max_tokens}, "timeout_seconds": self.timeout}
        if self.think is not None:
            config["think"] = self.think
        return config

    def identity(self):
        opener = build_opener(ProxyHandler({}), NoRedirect())
        with opener.open(self.endpoint + "/api/tags", timeout=10) as response:
            payload = json.load(response)
        name = self.model if ":" in self.model else self.model + ":latest"
        matches = [entry for entry in payload.get("models", []) if entry.get("name") == name]
        if len(matches) != 1 or not matches[0].get("digest"):
            raise ValueError("installed model with an artifact digest was not found")
        entry = matches[0]
        return {key: entry.get(key) for key in ("name", "digest", "size", "details")}

    def complete(self, prompt):
        body = {
            "model": self.model, "stream": False, "format": "json",
            "messages": [{"role": "user", "content": prompt}],
            "options": self.configuration()["options"],
        }
        if self.think is not None:
            body["think"] = self.think
        request = Request(self.endpoint + "/api/chat", data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json"})
        self.calls += 1
        opener = build_opener(ProxyHandler({}), NoRedirect())
        with opener.open(request, timeout=self.timeout) as response:
            payload = json.load(response)
        if not isinstance(payload, dict):
            raise ValueError("server response must be a JSON object")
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
