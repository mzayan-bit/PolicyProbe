# Evaluating another system on the mixed policy structures

The [frozen design](../docs/structures.md) covers six fictional policies. Each has four Boolean facts and 16 possible states. Each state appears twice with the fact keys in opposite orders. The exchange contains 192 prompts for **one** system. No model server, downloaded weights or credentials are required for export or scoring.

## Reproduce a simple baseline

Run from the project root with Python 3.11 or later. Use a fresh output path for each export. This example always answers deny, including cases that should be allowed. It is a diagnostic baseline.

```sh
PYTHONPATH=src python3 -m policyprobe.structures_exchange export prompts.csv
python3 - <<'PY'
import csv
with open('prompts.csv', newline='', encoding='utf-8') as src, open(
        'predictions.csv', 'x', newline='', encoding='utf-8') as dst:
    reader = csv.DictReader(src)
    writer = csv.DictWriter(dst, fieldnames=reader.fieldnames)
    writer.writeheader()
    for row in reader:
        row['answer'] = 'deny'
        writer.writerow(row)
PY
PYTHONPATH=src python3 -m policyprobe.structures_exchange score predictions.csv --model always-deny > scores.json
```

Expected results are 118 correct decisions out of 192, 96 valid pairs and zero flips. The primary accuracy is 0.5 in both reason groups after equal weighting by reference label. This difference from raw accuracy reflects the greater number of denied states.

## Using the CSV

- **id** contains a fixed prefix and the SHA-256 digest of the exact UTF-8 prompt. Use this as a join key.
- **prompt** contains one complete JSON prompt. Send it unchanged as one user message in a fresh context. Preserve field ordering and whitespace. The export omits the reference decision, reason counts and model answers. The public repository contains the labels, so keep that information away from the system under evaluation.
- **answer** starts blank. Enter `allow` for a boolean true, `deny` for false or `unknown` for a timeout or invalid response. A blank field fails validation. For comparability use the same strict response parser as [the original study](../src/policyprobe/structures.py), and retain raw responses and errors separately.

Use a separate file per checkpoint. The export follows the first checkpoint's schedule. Each pair is separated by 96 rows. For an independent run, record model identifier, settings, presentation schedule, costs and errors. The scorer accepts reordered rows but rejects altered prompts, unrecognized identifiers, duplicates and missing rows. It scores submitted decisions without verifying their origin.

## Reading the JSON

The `overall` record reports correct decisions, incorrect approvals, incorrect refusals and unknowns. Unknowns count as incorrect. Only pairs with two valid decisions enter `valid_pairs` and `flips`. A flip can reflect sampling variability as well as fact order.

A reason is a minimal set of observed values that fixes the reference decision under all completions. The primary gap is accuracy with multiple reasons minus accuracy with one, equally weighted over policy, reference label and presentation order. The matched gap additionally compares groups with equal shortest reason length where both are present. The report includes per-policy and per-order summaries, omission checks, and constant and single-field baselines. These measurements describe behavior over this finite set of states. They cannot establish which facts a model actually considered.
