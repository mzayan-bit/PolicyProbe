"""Run a real local-model pair on the premium return fixture."""

import argparse
from datetime import datetime, timezone
import platform
from time import monotonic
from dataclasses import asdict
from pathlib import Path

from .controls import run_control
from .local_model import LocalModel
from .local_agent import LocalReturnAgent, PROMPT_VERSION, PROMPTS
from .output import write_report
from .paired import run_pair
from .pilot_summary import summarize
from .pilot_schedule import make_schedule
from .paired_demo import OLD, NEW, ACCEPT, DECLINE, CLARIFY
from .transitions import TransitionOracle


def pilot(client, repeats=1, controls=False, schedule_seed=0, prompt_version=PROMPT_VERSION):
    if type(repeats) is not int or repeats < 1:
        raise ValueError("repeats must be positive")
    if prompt_version not in PROMPTS:
        raise ValueError("unknown prompt version")
    started_at = datetime.now(timezone.utc).isoformat()
    started = monotonic()
    identity_before = client.identity() if hasattr(client, "identity") else None
    agent = LocalReturnAgent(client, prompt_version)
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
    schedule = make_schedule(len(cases), repeats, controls, schedule_seed)
    for block_index, block in enumerate(schedule):
        case_index = block["case_index"]
        customer, after, group = cases[case_index]
        oracle = TransitionOracle(frozenset([ACCEPT]), frozenset([after]), group)
        trace_start = len(agent.traces)
        row = {"case_id": f"premium-{case_index + 1}", "repeat": block["repeat"],
               "block_index": block_index, "customer": customer,
               "trace_indices": [trace_start, trace_start + 1]}
        if block["kind"] == "transition":
            after_first = block["after_first"]
            result = run_pair(customer, OLD, NEW, agent, oracle, after_first=after_first)
            row["execution_order"] = ["after", "before"] if after_first else ["before", "after"]
            row["trace_by_snapshot"] = dict(zip(row["execution_order"], row["trace_indices"]))
            rows.append({**row, "pair": asdict(result)})
        else:
            snapshot = block["snapshot"]
            policy = OLD if snapshot == "before" else NEW
            permitted = oracle.before if snapshot == "before" else oracle.after
            control = run_control(customer, policy, agent, permitted)
            control_rows.append({**row, "snapshot": snapshot, **control})
    report = {"schema_version": 2, "mode": "local_model", "model": client.model,
            "schedule_seed": schedule_seed, "schedule": schedule,
            "policies": {"before": OLD, "after": NEW}, "pairs": rows,
            "controls": control_rows, "controls_enabled": controls,
            "traces": agent.traces, "calls": client.calls - starting_calls,
            "usage": client.usage[starting_usage:]}
    report["provenance"] = {
        "started_at": started_at, "finished_at": datetime.now(timezone.utc).isoformat(),
        "wall_seconds": monotonic() - started, "python_version": platform.python_version(),
        "system": platform.system(), "architecture": platform.machine(),
        "prompt_version": prompt_version,
        "client_configuration": client.configuration() if hasattr(client, "configuration") else None,
        "schedule_version": "balanced-blocks-v1",
    }
    report["model_identity_before"] = identity_before
    try:
        identity_after = client.identity() if hasattr(client, "identity") else None
        report["model_identity_error"] = None
    except (OSError, ValueError) as exc:
        identity_after = None
        report["model_identity_error"] = str(exc)
    report["model_identity_after"] = identity_after
    report["model_identity_stable"] = (
        identity_before["digest"] == identity_after["digest"]
        if identity_before is not None and identity_after is not None else None)
    report["summary"] = summarize(report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--schedule-seed", type=int, default=0)
    parser.add_argument("--controls", action="store_true",
                        help="run old/old and new/new controls for each case")
    parser.add_argument("--prompt-version", choices=sorted(PROMPTS), default=PROMPT_VERSION)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--thinking", choices=["default", "on", "off"], default="default")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists")
    try:
        result = pilot(LocalModel(args.model, args.endpoint, think={"default": None, "on": True, "off": False}[args.thinking]), args.repeats, args.controls, args.schedule_seed, args.prompt_version)
        write_report(args.output, result)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if result["model_identity_stable"] is not True:
        raise SystemExit(2)
    if any(row["pair"]["verdict"]["status"] == "incomplete" for row in result["pairs"] + result["controls"]):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
