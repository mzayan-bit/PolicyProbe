# Stronger local target gate — December 5

Motivation: the user's objection that modern agents can handle simple policy edits. Small-model failure is not evidence of industry need. Preserve every previous run, but do not use it to justify method novelty or deployment relevance.

Target: locally installed qwen3:8b, exact digest recorded. This is a larger local model, not a frontier-agent proxy. Use explicit think=false, temperature zero, JSON output, 512 generated tokens and existing timeout. This evaluates the non-thinking deployment mode only. A failure does not establish failure with reasoning enabled or a larger budget. Do not compare its scores as an isolated capacity effect against previous models.

Stage A: four copy checks, then the unchanged premium-return-v1 four-case pilot with two repeats, controls and schedule seed 17: 52 calls total. Retain incomplete runs and costs.

Stage B: integrate the three draft domain fixtures with isolated state executors and an independent scorer. Review prose and labels before inference. Run one old/new pair per each of 30 cases with the same target configuration: 60 calls, no confirmation repeats or identical-policy controls yet. Alternate old/new execution order across cases. This is an exploratory integration run, not a controlled selector study. The target sees prose, facts and action schemas, never expected outcomes or transition labels. Save the exact prompt and observations before scoring.

Decision gate: if the larger target handles these simple cases reliably, stop treating them as motivating failures and move to realistic multi-document retrieval/action scenarios with predeclared baselines. If failures occur, inspect oracle, prompt and executor confounds and confirm on another configuration before claiming relevance. Either result can narrow or falsify the current method motivation. No paid inference and no model-weight redistribution.

Sources: https://ollama.com/library/qwen3:8b and https://docs.ollama.com/capabilities/thinking. The planned 112 inference calls exclude metadata requests and model download. Record actual attempts and errors separately. No result establishes paper readiness.

Pre-inference addition: while the 8B artifact downloads, run the 60-call domain condition once on the already-installed qwen2.5:3b with explicit think=false. Retain it as a development reference using identical domain prompts, facts, order and executor. This brings the planned total to 172 inference calls. This addition is recorded before either domain result is observed. Do not tune prompts based on the 3B results before running 8B.
