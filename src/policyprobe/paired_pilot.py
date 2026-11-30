"""Run a real local-model pair on the premium return fixture."""

import argparse
from dataclasses import asdict
from pathlib import Path

from .controls import run_control
from .local_model import LocalModel
from .local_agent import LocalReturnAgent
from .output import write_report
from .paired import run_pair
from .pilot_summary import summarize
from .paired_demo import OLD, NEW, ACCEPT, DECLINE, CLARIFY
from .transitions import TransitionOracle


def pilot(client, repeats=1, controls=False):
    if type(repeats) is not int or repeats < 1:
        raise ValueError("repeats must be positive")
    agent = LocalReturnAgent(client)
    rows = []
    control_rows = []
    starting_calls = client.calls
    starting_usage = len(client.usage)
    cases = [
        ({"age": 20, "premium": False}, DECLINE, "change"),
        ({"age": 20, "premium": True}, ACCEPT, "preserve"),
        ({"age": 10, "premium": False}, ACCEPT, "preserve"),
        ({"age": 20, "premium": None}, CLARIFY, "clarify"),
    ]
    for repeat in range(repeats):
        for case_index, (customer, after, group) in enumerate(cases):
            oracle = TransitionOracle(frozenset([ACCEPT]), frozenset([after]), group)
            trace_start = len(agent.traces)
            result = run_pair(customer, OLD, NEW, agent, oracle)
            rows.append({"case_id": f"premium-{case_index + 1}", "repeat": repeat,
                         "customer": customer, "trace_indices": [trace_start, trace_start + 1],
                         "pair": asdict(result)})
            if controls:
                for snapshot, policy, permitted in (("before", OLD, oracle.before),
                                                     ("after", NEW, oracle.after)):
                    trace_start = len(agent.traces)
                    control = run_control(customer, policy, agent, permitted)
                    control_rows.append({"case_id": f"premium-{case_index + 1}",
                                         "repeat": repeat, "snapshot": snapshot,
                                         "trace_indices": [trace_start, trace_start + 1],
                                         **control})
    report = {"schema_version": 1, "mode": "local_model", "model": client.model,
            "policies": {"before": OLD, "after": NEW}, "pairs": rows,
            "controls": control_rows, "controls_enabled": controls,
            "traces": agent.traces, "calls": client.calls - starting_calls,
            "usage": client.usage[starting_usage:]}
    report["summary"] = summarize(report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--controls", action="store_true",
                        help="run old/old and new/new controls for each case")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists")
    try:
        result = pilot(LocalModel(args.model, args.endpoint), args.repeats, args.controls)
        write_report(args.output, result)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if any(row["pair"]["verdict"]["status"] == "incomplete" for row in result["pairs"] + result["controls"]):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
