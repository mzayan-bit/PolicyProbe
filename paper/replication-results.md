# Three checks did not outperform random selection

**Prospective feasibility replication · December 13, 2026**

[View the evidence](../results/replication-2026-12-13/viewer.html) · [Frozen protocol and source ledger](../docs/replication.md) · [Full results](../results/replication-2026-12-13/summary.json)

## Main comparison

We asked Qwen3 8B and Granite 3.3 2B to produce a permission rule for each of six new workflows. Each model received either the initial facts or their types and used ordinary or restricted JSON. Those four conditions produced eight attempts per family. Only 33 of 48 rules were executable. Of 15 rejected generations, 11 failed the interpreter shape check, two used incompatible types, one omitted the required expression and one hit the token limit.

The targeted check used the initial approval, one permitted edit and one denied edit, preferring nearby examples on the same field. Random selection used the same initial approval and two uniformly chosen alternatives. For each rule we scored every possible pair and averaged the results. We separately tested the surviving rules on 112 input combinations outside the six validation examples per workflow.

| Validation | Accepted | Clean on remaining grid | Faulty | Wrong approval | Wrong refusal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reject every rule | 0 | 0 | 0 | 0 | 0 |
| Initial only | 20 | 17 | 3 | 1 | 2 |
| Random pair plus initial, expected | 17.8 | 17 | 0.8 | 0.6 | 0.2 |
| Targeted pair plus initial | 18 | 17 | 1 | 1 | 0 |
| All six examples | 17 | 17 | 0 | 0 | 0 |

The targeted method retained the same 17 grid-correct rules as random selection. Per 48 attempts, it accepted 0.4 more rules with wrong approvals and 0.2 fewer rules with wrong refusals. The prespecified advantage did not materialize. The all-six check eliminated the three observed faulty rules that agreed with the initial decision. We already labelled all six examples to choose the targeted pair, so we cannot claim a saving in human annotation work.

## What changed the result?

- **Audience thresholds.** Two Qwen generations hard-coded the original 1,001 subscribers and 4,001 hours. Reaching exactly 1,000 and 4,000 still qualified. Both rejected it. The targeted check caught both errors. [First rule](../results/replication-2026-12-13/18.json) · [Second rule](../results/replication-2026-12-13/19.json)
- **Reviewer approval.** One Granite rule blocked authors and committers but omitted base reviewer eligibility. A display change and an author restriction could not expose the omission. The fresh negative probe combined ineligibility with authorship and a commit contribution. Even the defective rule correctly denied that probe because two other disqualifiers remained. An ineligible person who neither authored nor contributed commits was wrongly allowed. The full six-example check caught it. [Saved rule](../results/replication-2026-12-13/62.json)

Omitting reviewer approval eliminated the targeted method's excess wrong approvals. Omitting audience thresholds eliminated its reduction in wrong refusals. The other four families showed no aggregate difference. Neither effect establishes a general trade-off. Each targeted check used the second and third authored alternatives. Candidate construction may therefore influence transfer to new sets.

| Family | Attempts | Executable | Targeted clean | Targeted faulty | Random faulty, expected |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scheduled workflow | 8 | 6 | 2 | 0 | 0 |
| Username syntax | 8 | 6 | 3 | 0 | 0 |
| Question comment | 8 | 4 | 4 | 0 | 0 |
| Audience thresholds | 8 | 6 | 0 | 0 | 0.2 |
| Reviewer approval | 8 | 5 | 4 | 1 | 0.6 |
| File recovery | 8 | 6 | 4 | 0 | 0 |

## Sensitivity analysis after inspecting results

For a policy, developers can reuse the same test pair across models and rule formats. We therefore counted all ten pair choices within each family and combined the six histograms exactly. This accounts for the two audience errors occurring together.

| Faulty rules admitted | Share of the 1,000,000 possible random test selections |
| --- | ---: |
| 0 | 36% |
| 1 | 54% |
| 2 | 4% |
| 3 | 6% |

All combinations retained 17 grid-correct rules. A random selection would have beaten the targeted check 36% of the time, tied 54% and admitted more faulty rules 10%. Restricting random pairs to one allowed and one denied alternative gave an expected 0.67 faulty rules across 46,656 combinations. These are exact distributions over test selection on the same outputs. They do not add model observations or quantify uncertainty about new policies. [Distribution](../results/replication-2026-12-13/sensitivity.json)

## Format, latency and coverage

Qwen produced 11/12 executable rules using ordinary JSON and 12/12 with the restricted grammar. Granite produced 0/12 and 10/12 respectively. The restricted grammar made many more outputs executable for Granite, yet only one of its twelve restricted generations both passed the targeted check and agreed with the remaining grid. Qwen contributed the other 16 clean rules. Different parameter counts and inference settings prevent attributing these differences solely to model family.

The 72 local calls took 157.67 seconds and reported 17,513 prompt and 4,007 generated tokens. The 24 fresh calls, two per model and policy, took 11.61 seconds and matched 20/24 labels. Counting each fresh pair four times to align with extraction conditions gives 46.45 seconds across 48 rule attempts with two probes each, with 80/96 matched outcomes. Targeted reuse plus matched fallback took an estimated 169.94 seconds and matched 80/96. The random strategy took an expected 169.90 seconds with 79.8/96 correct. These are counterfactual replays of recorded answers. Fallback calls are charged on rejection. The shared fresh answers are dependent. Model startup, caching and ordering limit timing comparisons. Inference costs exclude label creation and offline analysis.

## Implications

For these tasks, ask fresh when only two decisions are needed. When six labels already exist, checking all six caught more faulty rules at the same observed clean coverage. Neither conclusion guarantees safety. A passing rule may still fail outside these small grids. Future work should compare cases with multiple independent eligibility gates against pure thresholds and validate with different authors. These results address fixed policies under changing inputs. They do not validate end-to-end agent behavior after a policy edit.
