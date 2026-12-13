# Mixed Boolean structures · December 13, 2026

## Design fixed before collection

Does the higher direct accuracy on redundant decisions extend beyond simple conjunctions and disjunctions? Six new synthetic policies cover an overriding veto, a quorum with embargo, alternative conjunctive routes, a conditional branch with exemption, exclusive choice plus a requirement and a first-match priority list. Four facts per policy. Enumerate all 16 combinations including conflicting facts that the rule resolves. No live service, prior dialogue, generated rule or action executor. One authoring workflow, checked against explicit allow lists before inference.

A reason means an inclusion-minimal set of observed field values that fixes the reference decision across every completion of the remaining fields. Count all such sets, including overlapping ones. They need not be independent or correspond to written clauses. This is a truth-table property. Compare one reason against two or more. Neither labels nor reason counts appear in prompts.

Primary endpoint is accuracy on multiple reasons minus accuracy on one reason. Average equally over states within each policy, checkpoint, fact order and reference label, then over the two labels, orders, checkpoints and policies. Unknowns score as incorrect and are reported separately. All 12 policy-label groups have both categories. Positive aggregate contrast repeats the prior direction. Report ties, reversals and all six leave-one-policy-out contrasts. Do not infer causality or population significance.

Sensitivity analysis matches the number of fields in the shortest sufficient reason within each policy and label. Average eligible lengths within each policy-label group. Report coverage. Also report both fact orders separately, paired flips on valid pairs, constant and perfect truth tables, a constant baseline and the range over the eight single-field decision shortcuts per policy (each fact or its negation). A shortcut is diagnostic, not trained on held-out data.

## Collection

Four local checkpoints in order Qwen3 8B (thinking off), Granite 3.3 2B, Qwen2.5 1.5B and Qwen2.5 3B. Fresh chats, temperature zero, JSON, maximum 512 output tokens, 90 second timeout. Per checkpoint run two cycles of the same 96 states ordered by SHA-256 of seed, policy and state. Alternate whether the first presentation uses forward or reversed fact-key order. Reverse it in cycle two. Policy prose and true-first answer examples stay fixed. No identical-prompt replicates. Disagreements cannot isolate presentation effects from variability.

Maximum 768 attempts. No retries. Save hashes of implementation, inputs, analysis and this protocol before collection, and preserve costs and failures. Stop on interruption or identity drift. Internal freeze only. No external preregistration.
