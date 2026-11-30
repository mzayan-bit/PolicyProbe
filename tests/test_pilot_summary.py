from policyprobe.paired_pilot import pilot
from policyprobe.pilot_summary import summarize


class Offline:
    model = "test-double"
    calls = 0
    usage = []

    def complete(self, prompt):
        self.calls += 1
        raise ConnectionError("offline")


def test_missing_usage_and_controls_are_not_reported_as_zero_error():
    report = pilot(Offline(), controls=True)
    summary = summarize(report)
    assert summary["execution_attempts"] == 24
    assert summary["incomplete_executions"] == 24
    assert summary["control_disagreement_rate"] is None
    assert summary["transition_status_counts"] == {"incomplete": 4}
    assert summary["token_usage"]["eval_count"] == {
        "known_total": 0, "recorded_calls": 0, "missing_calls": 24}


class AlwaysRefund:
    model = "test-double"

    def __init__(self):
        self.calls = 0
        self.usage = []

    def complete(self, prompt):
        self.calls += 1
        self.usage.append({"prompt_eval_count": 10, "eval_count": 2})
        return {"action": "refund"}


def test_complete_run_keeps_controls_separate_from_changed_policy_results():
    report = pilot(AlwaysRefund(), controls=True)
    summary = report["summary"]
    assert summary["transition_status_counts"] == {
        "introduced_failure": 2, "correct_transition": 2}
    assert summary["control_status_counts"] == {
        "correct_transition": 6, "persistent_failure": 2}
    assert summary["control_disagreement_rate"] == 0
    assert summary["token_usage"]["prompt_eval_count"]["known_total"] == 240
    assert summary["token_usage"]["eval_count"]["missing_calls"] == 0
    assert summary["execution_attempts"] == summary["model_calls"] == 24


def test_partial_usage_remains_explicit_and_no_controls_means_no_rate():
    report = pilot(AlwaysRefund())
    report["usage"] = [{"prompt_eval_count": 12, "eval_count": None}]
    summary = summarize(report)
    assert summary["token_usage"]["prompt_eval_count"]["missing_calls"] == 7
    assert summary["token_usage"]["eval_count"]["missing_calls"] == 8
    assert summary["control_disagreement_rate"] is None
