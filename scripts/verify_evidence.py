"""Replay the eight archived paper studies offline from a source checkout."""
from fractions import Fraction
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
# Each digest covers non-hidden filenames and file contents, including the summaries.
FROZEN = {
    "transfer": (96, "e87dd8bc5c9f4a3ba7745d5dbf886f307384bba2c41f9e1c0e15b72c5b4101f5"),
    "structured": (12, "34c929a076240299b19627f78ed31f25f61184b637ea54feb9ec3129f54219f1"),
    "replication": (72, "b777ad8b9fd60378d15fd3da65c9908f29b32b619766174ba9e4e93942c968a4"),
    "masking": (120, "0765c71147f2a2f91a2c12b53ae683a0d3d2dc034d6f96f7ddb946e05167e24c"),
    "interior": (24, "0a88da83db90184c0eb9af7f4e5894a849d0d44b69e59c8197b31432fdcf56fe"),
    "direct": (96, "8926d87eb35f9015cf253ab5437eb2d882b47e4d4b529c327a5263197735f613"),
    "structures": (768, "f7df9cb96feae06bb2952b1c44068c9585fbe507628a0df834ff8a136a8aeadf"),
    "polarity": (384, "54e00ef557baa70801ca0a644de08780a08adb0704245bfc822c1da09a37a999"),
}


def offline(event, args):
    if event in ("socket.connect", "socket.getaddrinfo", "socket.sendto"):
        raise RuntimeError(f"unexpected network access during replay ({event})")


def compare(actual, expected, location):
    """Keep booleans and integers exact. Python 3.12 changed float summation."""
    if type(actual) is type(expected):
        if isinstance(actual, dict) and actual.keys() == expected.keys():
            for key in actual:
                compare(actual[key], expected[key], f"{location}.{key}")
            return
        if isinstance(actual, list) and len(actual) == len(expected):
            for index, (a, b) in enumerate(zip(actual, expected)):
                compare(a, b, f"{location}[{index}]")
            return
        if isinstance(actual, float):
            if math.isfinite(actual) and math.isclose(actual, expected, rel_tol=0, abs_tol=1e-10):
                return
        elif actual == expected:
            return
    raise ValueError(f"{location} differs from the archived report")


def run():
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT / "src"))
    sys.dont_write_bytecode = True
    sys.addaudithook(offline)
    from policyprobe import (decision_patterns, direct, interior, interior_check, masking_audit,
                             masking_report, paired_analysis, replication_audit, replication_report,
                             replication_sensitivity, rule_screen, structured_audit, transfer_audit,
                             transfer_grid, structures_audit, structures_sensitivity, polarity_audit)

    audits = dict(transfer=transfer_audit.audit, structured=structured_audit.audit,
                  replication=replication_audit.audit, masking=masking_audit.audit,
                  interior=interior_check.audit, direct=direct.audit, structures=structures_audit.audit,
                  polarity=polarity_audit.audit)
    extras = {"structures": {"sensitivity": structures_sensitivity.sensitivity},
              "structured": {"grid": transfer_grid.report, "screen": rule_screen.screens},
              "replication": {"sensitivity": replication_sensitivity.sensitivity},
              "masking": {"interior": interior.analyze}, "direct": {"patterns": decision_patterns.report}}
    viewers = {"replication": replication_report.render, "masking": masking_report.render}

    for study, (count, expected) in FROZEN.items():
        date = '14' if study == 'polarity' else '13'
        folder = Path("results") / f"{study}-2026-12-{date}"
        fingerprint = sha256()
        for path in sorted(folder.iterdir()):
            if not path.name.startswith("."):
                fingerprint.update(path.as_posix().encode() + b"\0" + sha256(path.read_bytes()).digest())
        if fingerprint.hexdigest() != expected:
            raise ValueError(f"{folder} SHA-256 mismatch, check files and line endings")
        summary = audits[study](folder)
        compare(summary.get("cost", summary.get("total"))["calls"], count, study)
        for key, value in [("summary", summary)] + [(k, fn()) for k, fn in extras.get(study, {}).items()]:
            path = folder / f"{key}.json"
            compare(value, json.loads(path.read_bytes()), str(path))
        if study in viewers:
            path = folder / "viewer.html"
            compare(viewers[study](summary) + "\n", path.read_text(encoding="utf-8"), str(path))
        print(f"PASS  {study:12} {count:3} calls")

    stats = paired_analysis.report()["sensitivity"]["faulty"]
    compare(stats["mean"], Fraction(1, 240), "paired mean")
    compare([stats[k] for k in ("negative", "tied", "positive")],
            [12615, 7951, 26090], "workflow sensitivity counts")
    print("PASS  1572 archived calls across eight studies, two viewers and paired analysis")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        sys.exit(f"FAIL  {type(exc).__name__}  {exc}")
