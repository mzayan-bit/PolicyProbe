# When the same policy produces different scores

[Study design](../docs/structures.md) · [768-call summary](../results/structures-2026-12-13/summary.json) · [Sensitivity checks](../results/structures-2026-12-13/sensitivity.json) · [CSV reuse guide](structures-dataset.md)

Across six four-field policies, 60 states have a single sufficient reason and 36 have several. A reason is a minimal set of observed field values that forces a reference answer across every completion of the remaining facts. Reasons can share fields. Their count describes the reference rule, not a model's thought process.

The primary comparison gives equal weight to each combination of policy, label, model and order. A checkpoint that always denies therefore scores 50% in both groups. The raw accuracy is 528/768. Of the remainder, 19 decisions wrongly allowed, 145 wrongly denied and 76 produced no usable decision. Unknowns count against accuracy.

| Checkpoint | Single reason | Several reasons | Difference in points | Unknowns |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 8B | 83.9% | 97.2% | +13.3 | 0 |
| Granite 3.3 2B | 57.6% | 85.4% | +27.8 | 2 |
| Qwen2.5 1.5B | 57.7% | 77.8% | +20.0 | 0 |
| Qwen2.5 3B | 43.8% | 61.4% | +17.6 | 74 |
| Mean | 60.8% | 80.5% | +19.7 | 76 total |

The difference remained positive in every workflow. Matching the size of the shortest reason retained 752 observations and gave +20.7 points. The two complete checkpoints gave +16.7 points. Assigning all missing answers in opposite directions gave +13.4 to +28.6 points. These are extreme missing-data assignments, not confidence intervals. Raw responses include 44 token-limit failures, 18 invalid objects and 14 server errors with no token counts. Do not interpret missing usage as zero. Reversing fact order was associated with 28 changed decisions among 338 complete pairs. Identical-prompt variability was not measured for all four models.

## Question polarity

[Separate follow-up design](../docs/polarity.md) · [384-call summary](../results/polarity-2026-12-14/summary.json)

The original accuracy gap was +38.7 points for approvals and +0.6 for denials. We used only the two checkpoints with complete responses. Each of their 96 cases was asked once under each wording using forward fact order. Negating the deny response converts it into a permission decision.

| Checkpoint | Changed decisions | Allow prompt correct | Deny prompt correct |
| --- | ---: | ---: | ---: |
| Qwen3 8B | 11/96 | 88 | 87 |
| Qwen2.5 1.5B | 66/96 | 65 | 47 |

The interaction between reason count and eligibility went from +13.3 points under allow wording to −19.1 under deny wording. Only the smaller checkpoint showed an individual sign reversal. Of the 77 differences, 74 shifted toward approval. None of the 192 repeated allow prompts changed relative to the first study. Incorrect approvals rose from 7 to 52 and incorrect denials fell from 32 to 6.

In a concrete example, none of the editor, copywriter or publisher approved an article and the embargo was inactive. The policy requires two approvals. Qwen3 returned [allow false](../results/polarity-2026-12-14/038.json) and [deny false](../results/polarity-2026-12-14/134.json), opposite decisions despite matching raw booleans. The intervention changed the question and key together. It cannot distinguish a preference for a response token from an effect of question wording. There were no identical deny repeats.

These are finite comparisons over two related checkpoints in the follow-up, with synthetic policies and no external actions. The results warrant reporting case composition and both error directions. They do not estimate production prevalence.
