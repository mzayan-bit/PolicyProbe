# Response polarity follow-up · December 14, 2026

After inspecting the mixed-structure results we saw a larger redundancy contrast for approvals than denials. Test this observation by asking both whether to allow and whether to deny, with a matched response key. This changes two prompt features together. It does not isolate a specific word or a causal bias.

Select the only two checkpoints with no invalid responses in the original experiment. Use the original 96 states, forward field order, identical policy text, and true-first output examples. Alternate question polarity in a deterministic SHA-256 permutation and cross over after 96 calls per model. Verify that the allow prompts exactly match the previous forward prompts. Normalize valid deny responses by negation. Never convert malformed answers to denials. The earlier forward decisions serve as same-prompt controls for run variability.

Primary contrast for each wording is the redundancy gap for eligible cases minus the gap for ineligible cases, with the same within-policy, label and model weights as the original study. A reversal requires opposite signs. Report differences even if inconclusive, plus separate checkpoints, paired disagreements, repeat disagreement, directional errors and unknowns. One new observation per cell, no independent tasks or significance claims.

Use Qwen3 8B without thinking and Qwen2.5 1.5B locally, matching recorded artifact identities. JSON, temperature zero, 512 tokens, 90 seconds, 384 calls, no retries. Stop on model drift or interruption. Freeze these instructions, prompts and analysis locally before calls. No recoding or pooling with the previous study.
