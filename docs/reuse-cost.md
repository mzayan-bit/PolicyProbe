# When does a saved rule pay for itself?

Exploratory offline replay of December 12 and 13 development calls. No new inference. The two batches used different thinking settings on different workflows. Keep results separate. Assume the caller knows the initial request is allowed, as in these fixtures. The first snapshot is a consistency check. The other five are alternative resumptions from that snapshot, not a timeline. Report a one-resumption average and a five-resumption total. Reusing a compiled rule across all five is an optimistic amortization scenario.

Compare always continuing, asking the model every time, rechecking on any state change, and using the two saved expressions with a start check. Reject a rule that disagrees with the known starting permission or fails validation. Use the matched full-policy answer for each rejected or unevaluable resumption. Count that call and its errors. No fallback based on the correct answer at resumption. Always continuing provides a floor on cost, not a proposed operating mode. All five resumptions change facts in these fixtures.

Charge extraction once for each saved method even if rejected. Charge the full recorded seconds and reported tokens for each used call. The one-resumption estimate charges the entire setup plus the mean incremental call cost. Original approval and the unused full-policy original control are excluded equally. Timings cover reported model calls only. Python evaluation, storage, queueing, label authoring and review are excluded. These are replay estimates, not measured end-to-end latencies. Do not assume that identical calls will return identical answers in a new run. December 12 follow-up replication calls are separate from the original comparison.

## Replay results

Each cell gives seconds for one average resumption / five resumptions, followed by wrong permissions out of five. All calls used here reported usage. The [JSON](../results/reuse-cost-2026-12-13.json) includes tokens, per-state decisions and error directions. Run `python -m policyprobe.reuse_cost` to reproduce it.

| Workflow | Fresh | Saved with values | Saved from types |
| --- | --- | --- | --- |
| Refund, thinking on | 40.20 / 201.00 · 0 | 84.48 / 84.48 · 1 | 104.80 / 104.80 · 0 |
| Subscription, thinking on | 37.81 / 189.05 · 0 | 103.13 / 103.13 · 0 | 78.71 / 78.71 · 0 |
| Order, thinking off | 0.49 / 2.45 · 2 | 12.00 / 12.00 · 0 | 9.03 / 10.99 · 2 |
| Booking, thinking off | 0.57 / 2.85 · 1 | 9.46 / 9.46 · 1 | 13.89 / 16.17 · 1 |

**A one-off resumption was cheaper to reconsider in all four fixtures.** Over five resumptions, compiling from types took less model time at equal observed correctness on the first two workflows. On the last two, both type-based rules failed the starting check. They incurred extraction plus all five fresh decisions. The fresh booking error was a refusal, while the values-based error was an approval. Equal error counts can mask very different outcomes.

Rechecking on any change matched fresh checking here. Always continuing wrongly authorized three refunds, three subscription cancellations, three order cancellations and two booking cancellations, respectively. No result supports a general speed or reliability claim. Thinking mode and workflow both changed between batches. The study needs matched settings across new families and a realistic distribution of reuse counts.
