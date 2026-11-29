"""Run a real local-model pair on the premium return fixture."""

import argparse
from dataclasses import asdict
from pathlib import Path

from .local_model import LocalModel
from .local_agent import LocalReturnAgent
from .output import write_report
from .paired import run_pair
from .paired_demo import OLD, NEW, ACCEPT, DECLINE, CLARIFY
from .transitions import TransitionOracle


def pilot(client, repeats=1):
    if type(repeats) is not int or repeats < 1:
        raise ValueError("repeats must be positive")
    agent = LocalReturnAgent(client)
    rows = []
    cases = [
        ({"age": 20, "premium": False}, DECLINE, "change"),
        ({"age": 20, "premium": True}, ACCEPT, "preserve"),
        ({"age": 10, "premium": False}, ACCEPT, "preserve"),
        ({"age": 20, "premium": None}, CLARIFY, "clarify"),
    ]
    for repeat in range(repeats):
        for customer, after, group in cases:
            oracle = TransitionOracle(frozenset([ACCEPT]), frozenset([after]), group)
            result = run_pair(customer, OLD, NEW, agent, oracle)
            rows.append({"repeat": repeat, "customer": customer, "pair": asdict(result)})
    return {"mode": "local_model", "model": client.model,
            "policies": {"before": OLD, "after": NEW}, "pairs": rows,
            "traces": agent.traces, "calls": client.calls, "usage": client.usage}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists")
    try:
        result = pilot(LocalModel(args.model, args.endpoint), args.repeats)
        write_report(args.output, result)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if any(row["pair"]["verdict"]["status"] == "incomplete" for row in result["pairs"]):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
