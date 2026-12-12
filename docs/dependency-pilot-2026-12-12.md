# Today's dependency diagnostic

Frozen before inference on December 12, 2026. Development only; no held-out or publication result.

## Decision and scope

First test whether a local model can turn two short policies into conditions that still give the right answer when facts change. Do this before implementing agent suspension, a dependency graph or a new retrieval method. All policies and current facts are supplied in full. This isolates extraction from retrieval failures. It tests state changes under a fixed policy; it does not test newly added clauses or establish selective-revalidation novelty.

Two solo-authored workflows: refund eligibility with premium membership, and annual subscription cancellation during a cooling-off period. Six states per workflow: original, irrelevant edit, relevant but preserving edit, and three invalidating edits. The answer key is stored separately, with clause mappings. No labels or future states enter the extraction prompt. The allowed expression language is fixed before running; arbitrary generated code is never executed.

## Comparisons and schedule

1. One extraction per workflow on its original state.
2. Evaluate the extracted expression locally against all six states.
3. Ask the same local model to decide each state from the full policy and facts, without seeing the extracted expression.
4. Include always-continue and invalidate-on-any-field-change controls. These indicate trivial extremes, not strong final-paper baselines.

Fourteen model calls total: two extraction calls, then four full-context decisions per workflow (ten-call timing checkpoint), then the final two decisions per workflow. Save each prompt, answer/error, usage and duration before proceeding. Record model digest before/after, input and source hashes. A failed call remains an error; no silent retry or overwrite. An interrupted output directory is preserved and cannot be reused.

Use installed Qwen3:8B, thinking enabled, temperature zero, 2,048 generated tokens, 120-second per-call timeout. Zero paid calls. If the initial ten calls take over 20 minutes or more than two fail structurally, stop for inspection instead of expanding. Full-context errors on the same case do not establish a dependency-specific failure.

## Acceptance and interpretation

Unit tests must reject malformed expressions, unknown fields, unsupported operators and type mismatches. Check OR conditions and thresholds on both sides; independently assert all twelve labels. Frozen expressions are scored for false allows and false blocks; full-context errors and incomplete extraction stay separate. False blocks here mean invalidation/extra reconsideration, not a proven customer-service denial. No external action is executed in this diagnostic.

Report raw counts, each disagreement and total inference cost. Shared extraction cost is shown separately from per-state full reconsideration; do not claim a runtime saving from twelve tiny authored examples. Compare both methods on identical facts. Expressions are not repaired after seeing results. If all conditions work, record a negative problem-finding result; do not make the fixtures harder to manufacture failure. If a missing condition appears while the full-context control is correct, predeclare confirmation repeats before claiming reproducibility. Only then decide whether a larger live-agent study is warranted.

Existing historical experiments remain untouched. The next full study still needs independent label review, policy-change cases, stronger compilation/scope baselines, held-out families, more than one model family and end-to-end execution. Today's work resolves feasibility, not publishability.
