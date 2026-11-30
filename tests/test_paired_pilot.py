from policyprobe.paired_pilot import pilot


class UnavailableModel:
    model = "unavailable"
    calls = 0
    usage = []

    def complete(self, prompt):
        self.calls += 1
        raise ConnectionError("no local server")


def test_unavailable_model_keeps_incomplete_pairs():
    result = pilot(UnavailableModel())
    assert result["calls"] == 8
    assert len(result["pairs"]) == 4
    assert all(row["pair"]["verdict"]["status"] == "incomplete" for row in result["pairs"])
    assert all(trace["action_executed"] is False for trace in result["traces"])


def test_controls_are_budgeted_and_traces_are_linked():
    client = UnavailableModel()
    client.calls = 11  # Earlier work on this client is excluded from the report.
    result = pilot(client, repeats=2, controls=True)
    assert result["calls"] == 48
    assert len(result["controls"]) == 16
    assert all(row["outcomes_agree"] is None for row in result["controls"])
    indices = [index for row in result["pairs"] + result["controls"]
               for index in row["trace_indices"]]
    assert sorted(indices) == list(range(48))
