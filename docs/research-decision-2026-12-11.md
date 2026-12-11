# Research decision — December 11, 2026

**No-go for expanding the current selector-method experiment. Go for preserving a reproducible engineering and negative-results artifact.** This is a decision about current evidence, not a claim that policy regression research is impossible. No new fixtures, target inference or paid services were used in this review.

## What the primary sources establish

| Source reviewed | Relevant overlap or constraint | Consequence |
| --- | --- | --- |
| [TDAD paper](https://arxiv.org/abs/2603.08806) and [pinned artifact](https://github.com/f-labs-io/tdad-paper-code/tree/9ed75232efeecd5420f1490192f413e1ffc0170e) | Specification evolution, hidden evaluation and mutations already belong to this line of work. The runtime uses Claude Agent SDK; porting it to our local target would be a changed experiment. | Reusing this workflow is not itself novelty. Do not claim an official reproduction from a local substitute. |
| [CASPER v2, December 8](https://arxiv.org/html/2608.00378v2) | Updated method sections describe behavioral slices, historical execution signals and representative new-version runs. The paper states that the replication package is planned after acceptance. | Pin v2 for future comparison design. Charge history and representative executions; an independently implemented approximation must be labelled as such. Package availability was not established beyond that statement. |
| [Evaluating More with Less](https://arxiv.org/abs/2611.34617) | Studies multiple black-box task selectors and distinguishes performance estimation from early failure discovery. | A random-only comparison is inadequate. Our desired outcome must be defined before choosing baselines. |
| [When Knowledge Changes](https://arxiv.org/abs/2607.26843) | Already studies RAG corpus mutations and metamorphic consistency. | Changed versus preserved behavior is not a new contribution on its own. |
| [τ-bench evaluation documentation](https://raw.githubusercontent.com/sierra-research/tau2-bench/main/docs/evaluation.md) | Reference actions can construct a target end state without prescribing the agent's unique path. Reward components depend on the task's declared basis. | Do not equate deviation from a reference trace with a policy error, or collapse state success and communication requirements. |
| [ToolSandbox](https://github.com/apple-aiml-research/ToolSandbox) | Evaluates stateful trajectories using milestones and their ordering constraints. | Stateful multi-step evaluation is existing infrastructure territory, not a sufficient novelty claim. |

This was a targeted review, not a systematic literature search or a reproduction of benchmark scores. Mutable documentation was read on December 11. No new production incident was verified.

## Executed artifact audit

The read-only inventory is [tdad-2026-12-11.json](../results/artifact-audit/tdad-2026-12-11.json). It records the exact repository revision and file hashes. It found 24 individual run summaries across eight specification/version groups; all_runs lists the same run identities. The separate aggregated file covers two groups. Eight specification files exist. No test_*.py bodies were found in the two generated-test directories, and no JSONL files were found in that checkout. Individual records expose aggregate metrics rather than case identities and paired action/state traces.

These are availability observations at one revision, not an allegation about the paper's validity or proof that no other artifact exists. The [Hugging Face dataset card](https://huggingface.co/datasets/f-labs-io/SpecSuite-Core) and [file listing](https://huggingface.co/datasets/f-labs-io/SpecSuite-Core/tree/main/data) expose specifications, mutations and results; this review did not establish a case-level paired execution dataset there. Mutation activation examples are not naturally observed failures.

Reproduce the inventory without installing or executing external code:

```sh
python -m policyprobe.tdad_audit PATH_TO_CHECKOUT \
  --expected-revision 9ed75232efeecd5420f1490192f413e1ffc0170e \
  --output NEW_REPORT.json
```

Only PolicyProbe's reader and git revision lookup run. No external SDK or agent is imported. The checkout's LICENSE is Apache-2.0; no external implementation or dataset was copied into PolicyProbe.

## Why aggregate scores cannot supply our missing cases

For the same N binary-scored cases, with A passing before and B after, introduced failures can range from max(0, A-B) to min(A, N-B). For ten cases with eight passes in each version, zero or two introduced failures are both possible. Recoveries can offset regressions. The new unit tests construct both possibilities.

Those bounds require the identical case set, one execution per case and comparable labels. We did not apply them to TDAD's changing generated suites or infer its per-case failures. Aggregate scores cannot provide the identities, independent transition labels, traces or history needed to run our selector comparison.

## What changes in the plan

1. Keep the completed local results as an auditable negative diagnostic. The retired return case is not a motivating failure, and strict clarification/format errors remain distinct from semantic policy errors.
2. Do not expand the 192-episode study, author harder synthetic policies, port an entire external benchmark, or implement an adaptive selector on this evidence.
3. The next bounded research task is to locate a public, case-level version-change artifact with interpretable policy intervention, executable oracle and a suitable target. Inspect actual files before committing to integration. Existing static benchmark failures alone do not meet this requirement.
4. If no defensible artifact/problem is found, present a concrete change of research direction rather than continuing daily engineering as though a method paper were progressing. The current deliverable can still be an honest engineering portfolio project; publishability and a novel research contribution remain unestablished.

No external outreach is authorized. The free/local constraint remains. No December 10 delivery is visible in fetched main; this batch uses December 11 dates and does not backfill history.
