# Next comparison after the cancellation studies

**Question.** If a pending request resumes only once, does compiling its permission rule offer any benefit over a fresh decision? If the same rule serves multiple requests, how often must it be reused before the cost is recovered without additional errors?

## Development gates

1. Test a simpler action interface. Keep full policies and current facts fixed. Ask for one boolean permission, then deterministically map true to cancel and false to stop. Keep invalid outputs unknown. Freeze the wording, paired controls, budget and stopping rule before the first call. Include new examples to avoid qualifying on the same four prompts that informed the change. Treat this as model classification followed by a deterministic executor. Report direct tool choice separately.
2. For the rule track, lock two additional development workflows from independently documented policies, with source references, any adaptations, applicability dates, typed fields and solo clause-level labels. Use distinct permission mechanisms. Keep confirmation families unexposed. Preserve rejected or ambiguous cases in a coverage ledger. Cross-check labels with a second representation before inference.
3. For each workflow, keep the same local model, thinking setting and generation limits across all methods. Predeclare the initial allowed state, one irrelevant change, one relevant preserving change, one boundary crossing, an exception and one override. Log the complete current-policy answer and both extracted predicates. Keep malformed, initially invalid and later incorrect rules separate. Do not infer performance on policy text revisions from a fixed policy with changed customer facts.
4. Charge extraction, evaluation, fresh fallback and storage. Report incorrect permissions and refusals separately, including the always-continue and recheck-on-any-change baselines. Show one-off and repeated use separately. Include uncertainty by workflow only once there are enough independent families. Keep findings descriptive while samples are small.
5. Before confirmation, freeze policy-family and change-type splits, a second locally feasible model, budgets, label-review limitations and the intended comparisons. If full reconsideration or a simple typed rule wins, report that outcome. A method claim requires additional evidence beyond these development checks.

A working action control is required before attributing simulated writes to saved-rule defects. It is unnecessary for testing the semantics of an expression directly.
