# Offline evidence checklist

The [verifier](../scripts/verify_evidence.py) checks eight archived studies dated December 13–14, 2026. Its scope is 1,572 recorded attempts, including invalid outputs. Derived reports reuse those attempts. Earlier pilots are outside this count.

## Quick start

1. Extract the complete source archive or check out the matching revision. Keep the original file names and line endings. Start in the directory containing `pyproject.toml`, `src`, `examples`, `docs`, `results` and `scripts`.
2. Record the archive checksum or Git revision and the Python version. Use CPython 3.11 or later with its standard library, including SQLite. The verifier requires no installation, model weights, inference server, credentials or network connection.
3. Run the two commands below. Substitute the local Python executable if it has a different name. The verifier reads source directly, skips Python bytecode writes and blocks Python socket connections during replay.

```sh
python3.11 --version
python3.11 -I -B scripts/verify_evidence.py
```

A successful run exits with status 0 and ends with this line.

```text
PASS  1572 archived calls across eight studies, two viewers and paired analysis
```

## What to inspect

| Study | Calls | Evidence to cross-check |
| --- | ---: | --- |
| [Mixed structures](../results/structures-2026-12-13/summary.json) | 768 | Reference labels, two orders, errors and [sensitivity](../results/structures-2026-12-13/sensitivity.json) |
| [Question polarity](../results/polarity-2026-12-14/summary.json) | 384 | Matched decisions and same-prompt controls |
| [Transfer](../results/transfer-2026-12-13/summary.json) | 96 | Separate action and rule results, unknowns, fallback costs |
| [Structured generation](../results/structured-2026-12-13/summary.json) | 12 | Grammar comparison, [grid](../results/structured-2026-12-13/grid.json) and [screening](../results/structured-2026-12-13/screen.json) |
| [Replication](../results/replication-2026-12-13/summary.json) | 72 | [Viewer](../results/replication-2026-12-13/viewer.html), [sensitivity](../results/replication-2026-12-13/sensitivity.json) and [paired contrasts](paired-analysis.md) |
| [Overlapping conditions](../results/masking-2026-12-13/summary.json) | 120 | [Viewer](../results/masking-2026-12-13/viewer.html), generated rules, separate artificial faults and [numeric coverage](../results/masking-2026-12-13/interior.json) |
| [Additional rule generations](../results/interior-2026-12-13/summary.json) | 24 | Agreement on unused numeric combinations |
| [Additional direct decisions](../results/direct-2026-12-13/summary.json) | 96 | Single and double changes plus [answer patterns](../results/direct-2026-12-13/patterns.json) |

- Check that each directory passes its SHA-256 fingerprint before its stored summary is compared. The script hashes the sorted non-hidden filenames relative to the project root, each followed by a zero byte and the binary SHA-256 digest of its file contents.
- Inspect a numbered request, response and corresponding manifest entry. The original collectors preserved different amounts of response detail. Some saved only parsed answers or errors.
- Compare the [manuscript](draft.md) against the report tables. The verifier checks the JSON and both rendered viewers, plus selected exact statistics in the paired analysis. Recomputed floats permit absolute roundoff of at most 0.0000000001. Archived files must still match byte for byte.
- Record any discrepancy, including the first failing path and interpreter version. A failure exits nonzero. Check archive completeness, line endings, source revision and whether additional files were placed in a frozen directory. Keep new outputs outside those directories.

The script uses the study's own scoring code. It verifies artifact consistency and replayability. It cannot establish independent human agreement, collection chronology or real-world reliability. Compare the archive hash against a trusted copy for provenance. The [reproduction notes](README.md) include individual audits and review instructions.
