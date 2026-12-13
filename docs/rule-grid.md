# Cancellation rule stress test

Exploratory analysis of the four frozen expressions in [the cancellation pilot](../results/cancellation-study/findings.md). No new extraction or model calls. This grid was designed after inspecting the expressions. It does not change the earlier protocol or estimates.

Cross pending, shipped and delivered orders with both confirmation values and all three reason categories. For flights cross 20, 21, 23, 24, 25 and 32 hours with flown, airline cancellation, class and three insurance states. Exclude coverage without insurance. Use 24 as a separate boundary check under the local strict "under 24" adaptation. The initial pilot excluded equality. Keep display names fixed. These are logical policy inputs, including combinations of exceptions, not a sample of reachable customer histories.

Score each rule at its original snapshot first. Count incorrect approvals and refusals across the grid even for rules failing initially, but only interpret later errors as reuse failures when the initial decision was correct. Include the initial snapshot in the grid exactly once. For each error direction save a witness changing the fewest fields from the original. Also pair states differing in exactly one field where the policy decision changes. Count how often the rule gives the same answer across that pair, broken down by field. Pairs overlap and include nonadjacent values. A constant wrong rule can miss every change. Do not pool the two domains, treat pairs as independent samples or claim that counts measure real-world risk.

## What the grid exposed

| Workflow | Rule input | Correct at start | Wrong approvals / prohibited | Wrong refusals / permitted |
| --- | --- | --- | ---: | ---: |
| Order | Values | Yes | 0/16 | 0/2 |
| Order | Types | No | 0/16 | 2/2 |
| Booking | Values | Yes | 62/78 | 4/66 |
| Booking | Types | No | 1/78 | 63/66 |

The values-based booking rule ignored every one of the 66 decision changes caused by flipping only the flown flag. Four of those pairs already had a wrong refusal before that flip, explaining why there are 62 wrong approvals. It also missed 12 of 18 time-sensitive pairs. In contrast, all eight policy-changing order pairs were handled correctly by the values-based order rule.

The types-based booking rule looked like it always stopped in the earlier six snapshots. The wider grid finds an incorrect approval at 24 hours without insurance, outside the initial pilot's scope. Both types-based rules fail at the starting snapshot, so neither qualifies for a claim about later drift.

Because coverage implies insurance in this grid, insurance alone never changes the correct decision. Its absence in the pair table means there is no isolating pair. A separate implementation of the bounded decision table in tests cross-checks the labels. Both are solo-authored.

Run `python -m policyprobe.rule_grid` from the checkout root to regenerate [the counts and minimal examples](../results/rule-grid-2026-12-13.json). An empty witness object indicates failure on the original facts. A null witness means there was no error in that direction.
