from policyprobe.pilot_schedule import make_schedule


def test_reproducible_balanced_and_complete_schedule():
    schedule = make_schedule(4, 3, True, 42)
    assert schedule == make_schedule(4, 3, True, 42)
    assert schedule != make_schedule(4, 3, True, 43)
    assert len(schedule) == 36
    for repeat in range(3):
        block = [row for row in schedule if row["repeat"] == repeat]
        transitions = [row for row in block if row["kind"] == "transition"]
        assert sum(row["after_first"] for row in transitions) == 2
        assert {row["case_index"] for row in transitions} == set(range(4))
        controls = [row for row in block if row["kind"] == "control"]
        assert {(row["case_index"], row["snapshot"]) for row in controls} == {
            (case, snapshot) for case in range(4) for snapshot in ("before", "after")}
    for case in range(4):
        orders = [row["after_first"] for row in schedule
                  if row["case_index"] == case and row["kind"] == "transition"]
        assert orders[0] != orders[1] and orders[0] == orders[2]
