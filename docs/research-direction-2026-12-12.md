# Research direction review — December 12, 2026

## Recommendation

Investigate **whether automatically extracted decision conditions are reliable enough to reuse an agent's pending action after a policy or state change**. Keep PolicyProbe as the experimental harness. This is a candidate research direction with a bounded pilot, not an established novelty or publication claim. Do not restart the retired selector experiment.

Working question: Can a system identify which pending actions need reconsideration from natural-language policies and observed tool state, while avoiding unsafe reuse and charging the full cost of extracting and checking dependencies?

Possible paper title: *What Must Be Rechecked? Evaluating Learned Dependencies for Resumable Agents.*

## Plain example

A support agent has prepared an $80 refund and is waiting for approval. Before it resumes:

* Changing the customer's display name should not require deciding refund eligibility again.
* Lowering the refund limit from $100 to $90 still permits this action.
* A new requirement for manager approval on this product may invalidate the pending action even if none of the agent's previously cited clauses changed.
* Another worker already issuing the refund must prevent a duplicate; this is a transaction/idempotency control, not our proposed contribution.

The hard question is not whether a capable model understands a newly supplied rule. It is whether the system knows when its saved decision needs that new information. Reading everything again is a serious baseline and may win. There is no assumed advantage from adding an agent.

## Closest work and the remaining question

These are primary-source scope checks, not a systematic review or independent reproduction. Preprints are not treated as peer-reviewed acceptance evidence. Links were inspected on December 12.

| Source | Established contribution and constraint on our claim |
| --- | --- |
| [ATR, September 2026](https://arxiv.org/html/2609.08015), especially sections 4–7 | Selective revalidation of pending actions already exists. Its conditions and oracle are developer-authored; it does not evaluate natural-language condition extraction. Dependency omission is already a recognized failure mode. We must evaluate automatic extraction and its consequences, not claim to invent selective revalidation. |
| [Runtime Control, October 2026](https://arxiv.org/html/2610.27480), section IX | Explicitly identifies incomplete read sets, including derived and policy-applicability dependencies, as a limit on safe retention. This supports a concrete research question, not a production prevalence estimate. |
| [Invalidation Contracts, September 2026](https://arxiv.org/html/2609.00243), sections 3–4 | Studies row changes, dependency vectors and graphs for cached API recovery suggestions. Supplied dependency information is an important comparator; inferred conditions from prose must be evaluated separately. |
| [Matoi, October 2026](https://arxiv.org/html/2610.21394), sections 12 and 22 | Checks dependencies in a bounded executable language. It makes generic caching, dependency certificates and checking completeness insufficient novelty. Its exact finite semantics do not establish natural-language extraction correctness. |
| [StateAuditor, August 2026](https://arxiv.org/html/2608.01619), sections 4 and 7 | Already investigates implicit stale dependencies and state-to-response auditing. Our candidate difference is measured consequences for pending tool actions and the cost of retaining versus rechecking them. Merely reversing retrieval direction is not novel. |
| [FORGE v4, October 2026](https://arxiv.org/html/2602.16708), appendix H | Already translates prose policies with traceability, back-translation and observed-decision checks. It reports translation errors on unseen branches despite agreement during construction. Policy-to-code and counterexample validation alone are not sufficient novelty. Include a compilation-based comparator. |
| [Correct Is Not Governed, August 2026](https://arxiv.org/html/2608.12761), section 5.8 | Its contract-transfer experiment over-blocked valid packets. Structural completeness and real task validity must be measured separately; blocking everything cannot count as success. |

The candidate distinction is an empirical study of **learned dependency completeness under changes that preserve, invalidate, or introduce an applicability condition**, with end-to-end task utility and complete cost accounting. This search did not establish that nobody has studied it. A closer matching artifact would require narrowing or abandoning the method claim.

Other directions were screened: generic retry recovery, stale memory repair, trajectory debugging, and policy-based test generation. They have substantial existing coverage. This proposal was selected for an explicit assumption in close work and reuse of our environment, not because a different project name implies novelty.

## Artifact check and reuse

Inspected the [ATR repository](https://github.com/ezreal13/atr-decision-validation), its root file listing and `anchored_workloads.py` (blob `6e53e820442ed88df4eb1588dda7145b2b7e6bc8`). The file defines explicit Python conditions and controlled mutations for office and AIOps workflows. These are benchmark-inspired fixtures, not complete upstream benchmark runs. No external code was executed or copied. The repository API returned no recognized license; confirm reuse terms before incorporating files. The paper cites artifact revision `89c32fa`; this review did not reproduce its results.

PolicyProbe already supplies policy snapshots/diffs, lexical retrieval, isolated SQLite effects, local inference, frozen input identities, per-call costs, saved traces, replay and resumable experiment chunks. Reuse those components. The current chunk mechanism resumes an experiment between episodes; it does **not** yet provide an agent checkpoint before a pending write. That hook, state-change events, extracted-condition records and new scoring are missing.

Existing strict question-sequence scoring is unsuitable as the main metric. Score allowable actions and resulting state; report dialogue quality, incomplete executions and parsing errors separately. Historical results stay unchanged. Do not call this feature implemented or tested on a live model yet.

## Bounded pilot before substantial implementation

1. **Specify the contract and data.** Start with six development workflows and six sealed evaluation workflows across refunds and subscription cancellation. Use natural-language rules, current state and a pending action. Freeze allowed outcomes independently of each extractor's output. All changes arrive through an explicit event feed; hidden delivery failures are outside scope. Record whether each rule is retroactive or applies only to future transactions.
2. **Create six change conditions per workflow.** No change; irrelevant edit; relevant value change preserving eligibility; value change invalidating eligibility; newly applicable exception; cross-step state change. These are 72 controlled cells, not 72 independent workflows or production incidents. Use distinct workflow families for the held-out set, not paraphrases. Unsupported or genuinely ambiguous rules require review and stay in coverage accounting.
3. **Establish competent controls first.** A full-current-context local model must demonstrate it can make the underlying decision. Compare no revalidation, full reconsideration, cited/read-source invalidation, and extracted-condition validation. Add a policy-compilation comparator and a developer-authored dependency control. Only the latter gets oracle conditions, and it is labelled an information-advantaged reference. All operational methods get the same events, schemas and access to current documents.
4. **Test a small candidate method.** Extract executable conditions and supporting clauses before revealing the change. On resume, combine old-decision dependency checks with a search from the changed clause toward potentially affected actions. This second route can discover a newly applicable condition absent from the old citation list. Validate proposed predicates with a restricted interpreter; never execute arbitrary generated Python. Unknown coverage triggers full reconsideration. The mechanism is a hypothesis, not a completeness proof.
5. **Run the cheap diagnostic first.** Evaluate saved pending decisions and conditions before adding full multi-turn execution. Use the installed Qwen3:8B configuration with explicit token limits and full usage capture. Measure ten inference calls to estimate the next batch, then chunk it. Repeat matched cells to distinguish instability from change effects. One model supports only a local feasibility result. Broader claims require another model family and stronger external validation when feasible.
6. **Expand only after a decision gate.** Add live pre-write checkpoints and end-to-end action/state evaluation if the diagnostic shows reproducible missing-condition errors under a competent control. Do not author increasingly tricky exceptions merely to force a failure.

## Measurements and decision gate

Primary outputs are unsafe retained decisions, unnecessary reconsiderations, legitimate completed tasks, and total latency/tokens. Count extraction, document access, validation, fallback, retries and amortization over one versus many resumptions. Keep condition-extraction error separate from validator bugs, stale event delivery, and failure to act correctly after a correct revalidation decision. Transactional write guards are shared by every method.

Report safety–cost curves rather than a single mixed score. Compare cost at matched observed error levels; zero observed errors on a small pilot does not establish safety. Cluster uncertainty by workflow family. Include stable-policy controls and hold out both workflow families and change mechanisms for any later confirmatory study.

Proceed toward a method study only if (a) missing-condition errors occur in at least two distinct workflow mechanisms, (b) ordinary full reconsideration handles those cases, and (c) a selective approach shows a useful cost/error trade-off against the strongest simple control after all overhead. The first two requirements diagnose the proposed problem; the third justifies a method. Freeze numerical improvement and error-tolerance criteria after development timing, before inspecting sealed evaluation results.

Stop or narrow the claim if full reconsideration is equally cheap, a simple scope/version rule is equally effective, errors are primarily malformed outputs, extraction only works with hidden answer-key access, or gains vanish on held-out families. A reproducible negative study is a possible outcome, not a guaranteed paper.

Solo-authored prose and labels remain a validity limitation. A deterministic oracle proves conformance to its encoded rules, not that those rules faithfully represent prose. Keep clause-to-label mappings, separate authoring from extraction, retain disagreements, and seek independent review before making strong publication claims. No outreach or paid inference is authorized by this plan.

## Progress accounting

Retire the uncalibrated percentage. The engineering harness exists; the old motivating failure did not survive the competent policy-access control. This review establishes a source-backed candidate question and pilot design. It establishes neither new experimental results nor a publishable contribution. Track the next evidence milestones: contract/data frozen; competent controls; reproducible extraction failure; held-out comparison; paper-ready evidence.
