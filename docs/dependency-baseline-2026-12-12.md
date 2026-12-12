# Schema-only baseline — December 12

The user requested continuation after the initial 18-call batch. This protocol supersedes the earlier stopping point for today's work, before two additional model calls. The original results and four-call follow-up remain unchanged.

Question: does a simple schema-only extraction prompt avoid the observed missing membership condition? Compare against the already saved state-conditioned extraction. This is an adaptive development comparison on exposed examples, not a held-out or causal generalization result.

Use identical policy, pending action, expression instructions and model configuration. Replace the initial state-value object with a state_schema object containing each field's name and JSON scalar type. Do not provide initial or future values, expected outcomes, previous responses or the known error. This changes both the presence of values and their representation; attribute results to this prompt variant, not a proven internal model mechanism.

Run exactly one extraction for refund and one for cancellation, in that order. Use Qwen3:8B, thinking enabled, temperature zero, 2,048 generated tokens and a 120-second timeout, matching the earlier run. No prompt repair, retry or silent timeout extension. Evaluate both returned expressions offline against the original twelve states. Retain all errors and usage; absent usage is unknown. Pin source/data/model identities and save prompts before calls. Stop the local server afterward.

The comparison reuses the initial two extracted expressions and twelve full-policy decisions; it does not pretend these were collected again. Report the historical cost and the two new calls separately. New output hashes, source hashes and scores must replay offline. If both expressions match all twelve labels, call this a successful development baseline and do not build a more complex method to solve this example. If not, classify omission, overrestriction, format error and timeout separately. One run per workflow cannot establish superiority or robustness.

Next after this batch: decide from the baseline whether a broader learned-dependency study has enough motivation. The two-mechanism gate, stronger baselines, independently justified tasks and held-out families remain necessary before the live-agent study.
