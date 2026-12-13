# Reproducing the development paper

Start with the [Data Showcase draft](showcase/policyprobe.pdf), [mixed-policy results](mixed-results.md), [data reuse guide](structures-dataset.md) and [offline evidence checklist](artifact-guide.md). The [longer manuscript](draft.md) describes the earlier studies. Run commands at the top of the extracted repository in Python 3.11 or later with pytest installed. The tests need no model, network or credentials.

```sh
PYTHONPATH=src python3 -m pytest -q
PYTHONPATH=src python3 -m policyprobe.transfer_audit results/transfer-2026-12-13
PYTHONPATH=src python3 -m policyprobe.structured_audit results/structured-2026-12-13
PYTHONPATH=src python3 -m policyprobe.transfer_grid
PYTHONPATH=src python3 -m policyprobe.rule_screen
```

The last four commands print JSON. Tests compare these outputs with the saved summaries. The audit checks internal consistency against recorded hashes. It cannot authenticate the chronology of a local study. Keep frozen source files and inputs unchanged. New studies should use separate versions and unused result directories.

| Evidence | Contents |
| --- | --- |
| [First protocol](../docs/transfer.md) and [follow-up](../docs/structured.md) | Schedules, exclusions, costs and decisions |
| [Original summary](../results/transfer-2026-12-13/summary.json) | All direct decisions, fallbacks and costs |
| [Paired follow-up](../results/structured-2026-12-13/summary.json) | Each extraction paired with its original prompt |
| [Grid](../results/structured-2026-12-13/grid.json) | Wrong approvals, wrong refusals and witnesses |
| [Screens](../results/structured-2026-12-13/screen.json) | All choices of two extra test positions |

The study folders contain 96 and 12 recorded response attempts. The analysis uses recorded client timings, including processing. One local offline run took about 13 ms for the first audit, 14 ms for the paired audit, 26 ms for the grid and 41 ms for screening including their input checks. These measurements overlap and should not be added to individual inference costs. The original JSON client saved parsed responses or errors rather than unparsed response bodies.

## Prospective feasibility replication

The [protocol](../docs/replication.md) and [fixture sources](../examples/replication/policies.json) describe six new policy adaptations. The [viewer](../results/replication-2026-12-13/viewer.html) opens offline in a browser. Expand any policy to inspect generated rules, witness inputs and rejected outputs.

Run these separately to reconstruct the [summary](../results/replication-2026-12-13/summary.json) and viewer. The tests compare both against the archived versions without making model calls.

```sh
PYTHONPATH=src python3 -m policyprobe.replication_audit
PYTHONPATH=src python3 -m policyprobe.replication_report > /tmp/policyprobe-replication.html
```

The 72 attempts use distinct numbered request and response files. The manifest fixes the schedule, selectors, model identities and input hashes. The end record lists the response digests. The same screened rules are evaluated under every selector. All call durations are recorded in seconds. The local models and their weights are unnecessary for replay and excluded from the bundle.

The [replication report](replication-results.md) separates the prospective and exploratory comparisons. Use `PYTHONPATH=src python3 -m policyprobe.replication_sensitivity` for the post hoc exact distribution over shared test pairs. The study archive also contains the [earlier proposal](replication-plan.md) for traceability.

## Controlled overlapping-reason study

The [locked protocol](../docs/masking.md) and [synthetic policies](../examples/masking/tasks.json) describe a separate 120-call follow-up. No model outputs were substituted for failed attempts. The [viewer](../results/masking-2026-12-13/viewer.html) shows all eight inputs per distance and the [summary](../results/masking-2026-12-13/summary.json) includes both model and calibration results. The [source review](source-review.md), [paired analysis](paired-analysis.md) and [related work](related-work.md) document limitations and sensitivity.

```sh
PYTHONPATH=src python3 -m policyprobe.paired_analysis
PYTHONPATH=src python3 -m policyprobe.masking_audit
PYTHONPATH=src python3 -m policyprobe.masking_report > /tmp/policyprobe-conditions.html
```

The final two commands use the project root for data and frozen sources. No Ollama server is required. Reproducing a saved decision is separate from sampling the model again. The raw files do not contain model weights.

See the [controlled results](controlled-results.md) for the distinction between model outputs, artificial faults and follow-up tests on two additional checkpoints. The following commands reproduce the exploratory numeric comparison, checkpoint validation, additional direct decisions and response-pattern counts respectively.

```sh
PYTHONPATH=src python3 -m policyprobe.interior
PYTHONPATH=src python3 -m policyprobe.interior_check
PYTHONPATH=src python3 -m policyprobe.direct
PYTHONPATH=src python3 -m policyprobe.decision_patterns
```

Running all tests also checks the archived reports. Do not add the collection flag for replay.

## Independent review status

No external review has been completed. The [review instructions](review/README.md) and [244-case CSV](review/requests.csv) omit reference labels and model responses. They cover the 148 replication inputs and 96 controlled inputs. They do not cover the separate exploratory mixed grid or earlier development examples. Share only the review packet with an authorized reviewer. To compare a completed file locally, run `PYTHONPATH=src python3 -m policyprobe.label_review compare returned.csv`. Blank and unclear decisions stay separate. Preserve the original reference, compare before adjudication and document any revisions.
