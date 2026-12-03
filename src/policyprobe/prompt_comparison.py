"""Compare matched development pilot reports without making efficacy claims."""

import argparse
from collections import Counter
import json
from pathlib import Path

from .output import write_report
from .pilot_summary import summarize


def compare(left, right):
    for key in ("policies", "schedule", "controls_enabled", "model"):
        if left[key] != right[key]:
            raise ValueError(f"unmatched {key}")
    for key in ("client_configuration", "schedule_version"):
        if left["provenance"][key] != right["provenance"][key]:
            raise ValueError(f"unmatched {key}")
    for report in (left, right):
        if report.get("model_identity_stable") is not True:
            raise ValueError("model identity must be verified")
    if left["model_identity_before"]["digest"] != right["model_identity_before"]["digest"]:
        raise ValueError("unmatched model digest")
    def inputs(report):
        return [(row["case_id"], row["repeat"], row["customer"])
                for row in report["pairs"] + report["controls"]]
    if inputs(left) != inputs(right):
        raise ValueError("unmatched customer inputs")
    def condition(report):
        return {"prompt_version": report["provenance"]["prompt_version"],
                "summary": summarize(report),
                "executed_actions": dict(Counter(trace["response"]["action"]
                    for trace in report["traces"] if trace["action_executed"]))}
    return {"scope": "development prompt comparison; no selector efficacy claim",
            "conditions": [condition(left), condition(right)],
            "total_model_calls": left["calls"] + right["calls"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.before.read_text()), json.loads(args.after.read_text()))
        write_report(args.output, result)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
