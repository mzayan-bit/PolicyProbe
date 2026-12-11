# Related-work and usefulness gate

Targeted methods-section review, December 5, 2026. This is not a comprehensive systematic review or an artifact reproduction. It revises the motivation in response to the user's concern that capable agents may already handle simple policy updates.

| Work and reviewed sections | Established overlap | Implication for PolicyProbe |
| --- | --- | --- |
| [TDAD](https://arxiv.org/html/2603.08806), sections 3.2–3.5 and 4 | Converts behavioral specifications into tests, inspects structured tool traces, separates hidden evaluation, and includes specification evolution and directional tests. | Neither testing policy compliance nor checking tool actions after a specification update is sufficient novelty. Preserve independent outcome labels and distinguish prompt development from evaluation. |
| [CASPER](https://arxiv.org/html/2608.00378), sections 2.1–2.2 | Uses original-version execution outcomes and interaction logs, groups behavioral slices, and ranks change impact after representative new-version executions. | A comparison must match access to history and charge acquisition/representative executions. An adaptation requires domain-specific signal definitions; generic similarity ranking cannot be named CASPER. |
| [Evaluating More with Less](https://arxiv.org/html/2611.34617), sections 3.1 and Table 1 | Studies random, task-feature, category, text/embedding diversity and task-difficulty selectors, with a separate historical baseline. | Random alone is inadequate. Distinguish failure discovery from overall success-rate estimation. Reproduce applicable task-side baselines before arguing that change semantics adds value. |
| [When Knowledge Changes](https://arxiv.org/html/2607.26843), sections 4.5–5.2 | Uses invariance and controlled-variance relations across RAG mutations, including judges of mutation semantics and answer relations. | “Must change versus must stay” is already established. Actual action/state transitions and budgeted selection are candidate distinctions to investigate, not demonstrated novelty. |

## Decision before scaling

Current model evidence is synthetic, development-only, primarily single-decision and full-context. Small-model errors cannot establish a production need, and an 8B non-thinking run cannot stand in for frontier agents. Separate three questions:

1. Do realistic, unambiguous policy changes produce reproducible action/state regressions on a capable target after prompt, oracle and environment confounds are checked?
2. Are those regressions sparse enough that selection matters, and can simple random/diversity/boundary methods already find them cheaply?
3. Does a change-conditioned method improve confirmed discovery after including selector, history, repeat and execution cost on held-out whole policy families?

If the current fixtures are solved reliably, retain that negative evidence about their usefulness and stop presenting them as motivating failures. A more realistic follow-up must be independently motivated (for example, versioned documents and exceptions in separate sources), not chosen solely to make an agent fail. If simple baselines match the method, drop or narrow the method claim. Do not fabricate complexity, hide clean targets, or confuse deliberate fault injection with naturally occurring failures.

## Next evaluation prerequisites

Confirm target configuration and at least a second operating mode or target before broad claims. Review labels independently when possible; disclose solo review otherwise. Model multi-step actions and retrieval only when an actual workflow requires them. Freeze scenarios and baseline access before examining held-out results. Keep the existing scripts as engineering evidence even if the research hypothesis fails.

## Development null reference

For the finite ten-case pools, compute the exact probability that uniform sampling without replacement finds at least one observed introduced failure: one minus choose(n-f,k)/choose(n,k). Here f is the count of old-correct/new-wrong pairs; persistent errors and recoveries are reported separately. An incomplete pair is unresolved: report lower/upper discovery bounds by treating unresolved pairs as nonfailures/all failures. These are not confidence intervals.

This calculation consumes cached verdicts only for retrospective scoring, not for selection. It cannot establish prospective adaptive performance, reproducibility, or failure-mechanism diversity. With only ten candidates per policy, the original budget of twenty paired tests would exhaust the pool; realistic selector evaluation needs a larger candidate pool and explicit repeat costs. High failure density may make sophisticated selection unnecessary. Low failure density may make detection useful, but is not evidence that our method can outperform existing selectors.

## December 6 product and workflow evidence

See [workflow-evidence.md](workflow-evidence.md) for primary-source product overlap and its limits. End-to-end regression testing around content/procedure changes is already offered commercially. The candidate contribution must be narrower than providing that workflow. A vendor-documented failure mode motivates a local validity study but does not establish incidence, novelty, or failures on our target. The [pre-execution protocol](workflow-validity-protocol.md) comes before further selector engineering.

## December 11 artifact and version check

CASPER now has a December 8 v2; the older section references above describe the earlier review and should not be used as current method numbering. The [dated decision](research-decision-2026-12-11.md) records the updated review, competing state/trajectory evaluation designs and the pinned TDAD artifact inventory. Aggregate scores are insufficient to reconstruct paired case failures. Current decision: no-go for selector-study expansion; retain the engineering/negative-results artifact and require independently grounded case-level evidence before further integration or inference.
