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
