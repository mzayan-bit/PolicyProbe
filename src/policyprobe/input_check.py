"""Check basic input reading before attributing failures to policy reasoning."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from time import monotonic

from .local_model import LocalModel
from .output import write_report

CASES = [
    {"age": 7, "premium": True}, {"age": 23, "premium": False},
    {"age": 41, "premium": None}, {"age": 0, "premium": False},
]


def check(client):
    identity = client.identity()
    rows = []
    calls_before, usage_before = client.calls, len(client.usage)
    for index, customer in enumerate(CASES):
        prompt = ('Copy the age and premium values from the following input. '
                  'Return a JSON object with exactly age and premium keys. '
                  'Preserve numbers, booleans and null. Do not apply any policy.\n'
                  + json.dumps(customer))
        started = monotonic()
        answer, error = None, None
        try:
            answer = client.complete(prompt)
        except (ValueError, OSError) as exc:
            error = str(exc)
        correct = (isinstance(answer, dict) and answer.keys() == customer.keys()
                   and all(type(answer[k]) is type(v) and answer[k] == v
                           for k, v in customer.items()))
        rows.append({"case_id": f"copy-{index+1}", "input": customer, "prompt": prompt,
                     "response": answer, "error": error, "correct": correct,
                     "elapsed_seconds": monotonic() - started})
    final_identity, identity_error = None, None
    try:
        final_identity = client.identity()
    except (OSError, ValueError) as exc:
        identity_error = str(exc)
    return {"kind": "input-copy-development-v1", "recorded_at": datetime.now(timezone.utc).isoformat(),
            "model": client.model, "configuration": client.configuration(),
            "identity_before": identity, "identity_after": final_identity,
            "identity_error": identity_error,
            "identity_stable": final_identity is not None and identity['digest'] == final_identity['digest'],
            "rows": rows, "correct": sum(r['correct'] for r in rows),
            "calls": client.calls-calls_before, "usage": client.usage[usage_before:]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument("--thinking", choices=["default", "on", "off"], default="default")
    args = parser.parse_args()
    if args.output.exists():
        parser.error('output already exists')
    try:
        result = check(LocalModel(args.model, think={"default": None, "on": True, "off": False}[args.thinking]))
        write_report(args.output, result)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if not result['identity_stable'] or result['correct'] != len(CASES):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
