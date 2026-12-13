# How sensitive is the comparison to the workflows?

Post hoc analysis of the [six-workflow study](replication-results.md). A validation method admits a faulty rule if it accepts a predicate that makes at least one error on the separate evaluation grid. We count such a rule once even if it makes both kinds of error. Invalid expressions remain in the denominator as rejected attempts.

We averaged the ten random test pairs exactly for each rule and subtracted this expectation from the targeted result for that same rule. We then averaged the eight paired differences within each workflow. All entries below are percentage points per attempted rule. Negative differences in the error columns favor targeted selection.

| Workflow | Admitted clean | Admitted with wrong approval | Admitted with wrong refusal | Admitted with either error |
| --- | ---: | ---: | ---: | ---: |
| Scheduled workflow | 0 | 0 | 0 | 0 |
| Username syntax | 0 | 0 | 0 | 0 |
| Question comment | 0 | 0 | 0 | 0 |
| Audience thresholds | 0 | 0 | −2.50 | −2.50 |
| Reviewer approval | 0 | +5.00 | 0 | +5.00 |
| File recovery | 0 | 0 | 0 | 0 |
| Equal-weight mean | 0 | +0.83 | −0.42 | +0.42 |

**Removing one workflow can reverse the conclusion.** Four workflows tied and the median difference was zero. The mean difference in faulty admissions was −0.50 points when omitting reviewer approval, +1.00 when omitting audience thresholds and +0.50 when omitting any other workflow. For any nonnegative workflow weights summing to one, the difference in points equals five times the reviewer weight minus 2.5 times the audience weight. Targeted selection admits fewer faulty rules only when the audience weight exceeds twice the reviewer weight. The two errors have different consequences, so this combined count alone cannot establish a preferred method.

## Reweighting the observed cases

We enumerated all 46,656 ordered ways to draw six whole workflows with replacement from the six observed workflows. Every draw retained both models, both input representations, both formats and their paired outcomes together. In 12,615 compositions targeted selection admitted fewer faulty rules, in 7,951 it tied and in 26,090 it admitted more. Clean admissions tied throughout.

This calculation varies the workflow mix while holding the exact random-pair expectation fixed. The [test-pair sensitivity calculation](../results/replication-2026-12-13/sensitivity.json) varies the selected checks while holding the six workflows fixed. Their balanced-pair and workflow analyses happen to have the same number of combinations. Neither produces additional model observations. We selected these workflows deliberately and generated each expression once. These finite counts cannot estimate the probability of superiority on new workflows or quantify variability across regenerated rules.

Run `PYTHONPATH=src python3 -m policyprobe.paired_analysis` from the repository root for exact fractions in rate units and the complete omission analysis. No model server is required.
