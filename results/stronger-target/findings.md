# Stronger-target gate — December 5, 2026

The user questioned whether capable agents already handle simple policy changes. This experiment tests a larger local target and adds domain action execution; it does not establish frontier-agent reliability or production need.

## Initial non-thinking conditions

The existing 3B reference and Qwen3 8B target received the same domain prompts, policies, facts and action contracts with explicit thinking disabled. Each executed one old/new pair for all 30 draft cases. All model identities were stable. Every action used a fresh SQLite ledger, and labels stayed in the independent scorer. Single-pass observations have not been confirmed for stochastic reproducibility.

| Domain | 3B correct pairs | 8B correct pairs | 8B introduced failures |
| --- | ---: | ---: | ---: |
| Grandfathered returns | 5/10 | 8/10 | 2 |
| Cancellation refunds | 3/10 | 7/10 | 3 |
| Booking fee waiver | 6/10 | 8/10 | 0 |
| Total | 14/30 | 23/30 | 5 |

The other two 8B outcomes were one recovery and one persistent failure in booking clarification. All five introduced failures were in expected-preserve cases: a same-day return was denied, an irrelevant missing purchase date triggered clarification, two ineligible cancellations received refunds, and an irrelevant missing usage count triggered clarification. These are five failing customer cases, not five independently established defect mechanisms. Extra explanatory fields were ignored; executed actions and ledger state determined correctness.

The unchanged premium-return-v1 integration check produced 4/8 correct paired observations on 8B, with two introduced failures and two recoveries. Its 16 identical-policy controls had no observed disagreements, while 4 control pairs were persistently wrong. The four input-copy checks passed. This small repeated sample does not establish a zero stochastic-error rate.

## Random discovery reference

For the observed 8B domain pool, three uniformly sampled paired tests would find at least one observed introduced failure with probability 53.3% for returns and 70.8% for cancellations. The booking pool has no observed introduced failures to discover. These are exact finite-pool calculations conditional on the cached single-pass verdicts, not prospective measurements or confidence intervals. A paired test uses two fresh model executions; confirmation calls add cost. We have not evaluated our proposed selector or shown an advantage over existing methods.

## Reasoning follow-up

See reasoning-protocol.md for the outcome-selected diagnostic: all five introduced failures plus five same-domain clean cases, two old/new repetitions each, using thinking enabled, a 2,048-token generation cap and 120-second request timeout. This changes both mode and budget. It is development diagnosis, not held-out evaluation. Its results and costs must be read separately from the initial condition.

## Limits

Policies are short and full-context, actions are single-decision, and state is simulated in isolated ledgers. There is no live multi-document retrieval, multi-turn clarification completion, staging partner, independent human label review, or held-out family evaluation here. The solo review is documented in examples/development-pairs/review-2026-12-05.md. An 8B non-thinking model is not a frontier-agent proxy; parameter count is not an isolated experimental intervention.

The initial /api/ps snapshot reported 5,586,592,726 bytes of model allocation. That is not peak process or system memory. Download and installation time are setup costs outside inference measurements. All inference was local; no paid API calls were used.

## Completed reasoning follow-up and decision

All 20 paired observations were correct: the five initially failing customer cases and five same-domain clean cases each passed both repetitions. All 40 requests completed with a stable model identity. The originally introduced failures were absent in both repeats under this stronger operating configuration. This supports the user's challenge to using the simple fixtures as motivating evidence; it does not prove universal correctness on other cases or workflows.

The follow-up used 7,012 reported input tokens and 12,204 reported generated tokens, taking 719.390 seconds of summed execution time. Generated usage includes the server's reasoning/output accounting; no separate answer-only token count is claimed. Thinking and generation budget changed together, so attribution to either alone is not possible. The cases were selected after seeing earlier outcomes, and five clean controls were matched only by domain. No unbiased success-rate or generalization estimate is claimed.

Decision: do not scale the simple fixture benchmark or develop a sophisticated selector on the strength of these now-resolved errors. Keep all negative and corrected results. First identify an independently motivated realistic workflow and establish reproducible action/state regressions under capable configurations, checking prompt, oracle and retrieval/environment confounds. If reliable failures cannot be established, narrow the contribution or change the research direction. Even if failures persist, compare strong simple selection methods at full selection-plus-execution cost before proposing a method advantage.

The day's manifest records every inference report and source hash. The initial approval-review attempt for the follow-up did not execute; only the subsequently completed inference calls are counted. No result from an unexecuted attempt is included.
