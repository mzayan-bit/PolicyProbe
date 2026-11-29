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
