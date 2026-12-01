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


def test_reordered_traces_match_their_semantic_snapshot():
    result = pilot(UnavailableModel(), repeats=2, controls=True, schedule_seed=17)
    for row in result["pairs"]:
        for side, index in row["trace_by_snapshot"].items():
            assert result["traces"][index]["policy_hash"] == row["pair"][side]["policy_hash"]
    assert result["provenance"]["schedule_version"] == "balanced-blocks-v1"
    assert result["provenance"]["wall_seconds"] >= 0
    assert result["provenance"]["client_configuration"] is None
    assert result["schema_version"] == 2


def test_local_configuration_records_inference_settings_without_calling_server():
    from policyprobe.local_model import LocalModel
    client = LocalModel("test-model")
    config = client.configuration()
    assert config["options"] == {"temperature": 0, "num_predict": 512}
    assert config["timeout_seconds"] == 60
    assert client.calls == 0
