"""Descriptive pilot counts; no inference of policy causality or defect clusters."""

from collections import Counter


def summarize(report):
    pairs = report["pairs"]
    controls = report.get("controls", [])
    all_rows = pairs + controls
    executions = [row["pair"][side] for row in all_rows for side in ("before", "after")]
    usage = report["usage"]
    totals = {}
    for key in ("prompt_eval_count", "eval_count"):
        values = [entry.get(key) for entry in usage]
        known = [value for value in values if type(value) is int and value >= 0]
        totals[key] = {"known_total": sum(known), "recorded_calls": len(known),
                       "missing_calls": report["calls"] - len(known)}
    complete_controls = [row for row in controls if row["outcomes_agree"] is not None]
    disagreements = sum(row["outcomes_agree"] is False for row in complete_controls)
    return {
        "transition_status_counts": dict(Counter(row["pair"]["verdict"]["status"] for row in pairs)),
        "transition_group_counts": {
            group: dict(Counter(row["pair"]["verdict"]["status"] for row in pairs
                                if row["pair"]["verdict"]["expected_group"] == group))
            for group in ("change", "preserve", "clarify")},
        "control_status_counts": dict(Counter(row["pair"]["verdict"]["status"] for row in controls)),
        "complete_control_pairs": len(complete_controls),
        "control_disagreements": disagreements,
        "control_disagreement_rate": disagreements / len(complete_controls) if complete_controls else None,
        "execution_attempts": len(executions),
        "incomplete_executions": sum(row["outcome"] is None for row in executions),
        "execution_seconds": sum(row["elapsed_seconds"] for row in executions),
        "model_calls": report["calls"],
        "token_usage": totals,
    }
