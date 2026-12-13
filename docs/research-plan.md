# PolicyProbe research plan

**December 14 · Mixed policy structures.** Six policies, four checkpoints and 768 decisions. Balanced accuracy rose from 60.8% with one sufficient reason to 80.5% with several. In a separate 384-call study, 77 of 192 paired decisions changed when both the question and output key switched from allow to deny. The smaller checkpoint accounted for 66 changes. These studies assess decisions on synthetic inputs.

[Short paper](../paper/showcase/policyprobe.pdf) · [Results and limitations](../paper/mixed-results.md) · [Evaluate your model](../paper/structures-dataset.md) · [192 unlabeled prompts](../paper/structures-inputs.csv) · [Offline replay](../paper/artifact-guide.md)

Verify 1,572 archived attempts across eight studies from a checkout with Python 3.11 or later.

```sh
python3 -I -B scripts/verify_evidence.py
```

**Controlled follow-up** — Across four checkpoints, direct questions with two sufficient reasons for the decision scored higher than those with one. For saved predicates, isolating each condition caught all 18 artificial omissions but retained the same five faulty model-generated rules as the overlapping checks. [Study report](../paper/controlled-results.md) · [Decision tables](../results/masking-2026-12-13/viewer.html) · [Paper draft](../paper/draft.md)

**December 13 replication** — On six new workflows, checking an approval and two targeted edits retained 17 rules that passed the remaining inputs. Random selection retained the same 17. The targeted check also admitted one faulty rule, versus 0.8 expected under random selection. [Results](../paper/replication-results.md) · [Interactive viewer](../results/replication-2026-12-13/viewer.html) · [Updated manuscript](../paper/draft.md)

**Earlier development study** — Out of 12 generated rules per format, 3 ordinary and 11 constrained rules executed. Only two constrained rules passed all examples, both on library renewal. The separate action controls failed the reliability check. See the [working paper](../paper/draft.md), [offline reproduction](../paper/README.md) and [prospective study design](../paper/replication-plan.md).

**December 13** — Can support agents safely reuse a saved decision? On one ineligible booking, swapping the JSON examples changed the action in all four matched blocks. Identical prompts gave consistent decisions. [Repeat study](../results/action-repeats-2026-12-13/findings.md) · [Original controls](../results/action-control-2026-12-13/findings.md) · [First pilot](../results/cancellation-study/findings.md)

The [rule tests](rule-grid.md) found a saved booking rule that ignored flown segments. The [cost replay](reuse-cost.md) found fresh decisions cheaper for one-off use in all four workflows. These are development findings on one local model. The [next comparison](next-comparison.md) separates permission decisions from execution. Run `python -m policyprobe.research_replay` from the checkout root with the package installed to verify today's evidence offline.

## Historical checkpoint — December 12

The [direction review](research-direction-2026-12-12.md) proposes evaluating learned decision dependencies. The completed diagnostic and simple baseline are recorded in the [findings](../results/dependency-pilot/findings-2026-12-12.md): 20 local calls, one timeout and 187 passing tests. A missing membership condition recurred in state-conditioned extraction; schema-only extraction matched all twelve development labels and resolved that example.

Do not rerun the resolved example or implement a complex method around it. The next gate is an independently justified, frozen comparison beyond these exposed examples, including the strong simple baseline. The broader method and live-agent studies remain unstarted. Publication and novelty remain unestablished.

## Historical selector plan and evidence

The original study below remains paused. Its plan and historical results are preserved for traceability; later dated decision gates govern execution.

Working title: Change-Conditioned Regression Testing for Policy-Grounded Agents.

Revised December 6, 2026. This research plan supersedes release-driven priorities. Later dated decision gates supersede the original expansion sequence. Actual local-model development runs are recorded below; publication claims still require stronger evidence and label validation.

## Question and experimental unit

Can policy-change semantics find incorrect action transitions at lower total selection and execution cost than strong simple selectors?

A test is a customer case executed against the same agent configuration under old and new policy snapshots. Reset the environment separately for each execution. Record both tool traces and resulting state, policy/index hashes, model identity, prompt version, seed where supported, usage, latency, and errors. Policy version is the controlled intervention.

Store permitted outcome sets for each snapshot, with action arguments and state predicates. Label expected transitions as change, preserve, or clarify. Preserve means both versions satisfy their respective oracle; repeating an incorrect action is a failure. Track old-correct/new-wrong separately from persistent errors and old-wrong/new-correct. A changed action can be correct. Clarification cases include a specified missing fact and allowed follow-up; generic abstention does not automatically pass. Unsupported or conflicting policies go to manual adjudication.

## Dataset

Keep v1 as a smoke-test artifact. Expansion to 30 independently authored policy-version pairs is conditional on the December 5–6 validity gates. If justified, initially allocate ten pairs per domain across returns, cancellation and booking modification, targeting 20 cases per pair. Include changed and unchanged outcomes, boundaries, exceptions, clause interactions and selected clarification cases. Verify realistic constraints and document exact temporal semantics.

Use structured rules to create expected state predicates, then independently review the prose and labels. The selector receives the policies and customer inputs, never the ground-truth transition group or expected actions. When using a policy parser, its inferred groups remain predictions. Include an oracle-information ablation separately.

Start with three development pairs and one real model before authoring all 30. For the pilot, reserve complete pairs before tuning. For final generalization, partition by policy family and change mechanism and perform leave-one-domain-out evaluation where sample counts support it. Specify these splits before collecting final results. Date/window substitutions of the same template do not establish unseen-family generalization.

## Selectors and comparisons

Use a common fixed candidate pool first. Compare random order, semantic similarity to the diff, category/diversity sampling, and semantic similarity plus explicit boundary-case selection. Add historical-failure ranking under an equally available history condition. Reproduce applicable black-box methods and document CASPER adaptation after reviewing its artifact and assumptions.

The candidate method infers changed conditions, exceptions, relevant tool actions, and expected transition groups, then prioritizes boundaries and interacting clauses while reserving coverage for predicted unaffected cases. Select allocation and scoring weights on development data only. Add adaptive reranking only after a fixed ranking demonstrates a useful signal.

Ablate transition prediction, exception retrieval, unchanged-case coverage, and adaptation. Match target model, prompts, environments, candidate pools, history access, and operational budgets. Report missing prerequisites for comparisons rather than substituting a weaker method under the same name.

## Measurements and cost

Primary curves show confirmed incorrect transitions discovered versus total execution count and versus total selection plus execution cost. Report discovery in expected-change and expected-preserve groups separately, time/cost to first confirmed failure, missed unaffected failures, and stochastic false alarms.

Deduplicate seeded defects by injected cause. For natural failures report unique failing cases and manually adjudicated mechanism clusters separately; count uncertainty explicitly. Use policy pairs as the resampling unit for confidence intervals.

Every old-policy execution, new-policy execution, confirmation repeat, failed attempt, selector call, embedding, and history acquisition has a recorded cost. Compare fresh runs and amortized reuse of old traces as separate settings. Include timeouts and censored runs in reports. A seed does not guarantee determinism.

Use full-pool repeated target runs as a reference on the small pilot to estimate detection recall. Allocate pilot repeats before final evaluation and measure stochastic error with identical-policy controls. Separate offline ranking over cached outcomes from prospective adaptive runs. Extend to at least two target models before broad model-generalization claims.

## Sequence and decision gates

1. Review the four related papers and available artifacts. Write a comparison matrix covering change type, oracle, history, prioritization, and cost. Lock the paired-run protocol.
2. Implement paired snapshots, action/state outcomes, and identical-policy controls. Verify refund, cancellation, and booking environments with deterministic fixtures.
3. Run one real model on three development pairs, approximately ten cases per pair, three repeats of each old/new execution: 180 agent episodes before selector and clarification costs. Measure actual resource use.
4. Implement strong simple selectors. Decide whether the proposed method warrants further development based on cost-adjusted failure discovery.
5. Expand to 30 pairs, review labels, freeze splits, and run evaluation. Compute the final budget from measured pilot costs before committing resources.
6. Publish code, dataset provenance, prompts, traces permitted for release, cost accounting, failure analysis, and a manuscript with claims limited to the results.

If semantic similarity plus boundary selection matches the method after total cost accounting, simplify the method claim. Consider a benchmark and empirical study only if its independent contribution is supported. Paper acceptance and novelty are unresolved.

## Constraints and continuity

The user confirmed free/local execution on November 27. Actual model availability is a pilot dependency. No paid calls are automatically authorized by this plan. The user confirmed solo work for now. Label checks will use independently implemented rule evaluators, blinded second-pass review, and disagreement logs. Independent human review remains a limitation to disclose.

Daily implementation continues with meaningful lowercase commits and actual dates. Preserve the existing installation, CLI, replay, adapters, and CI. Integration priorities now follow this research protocol; the remaining work can exceed 104 commits. Keep v0.1 release status separate from research completion.

## Initial sources

- TDAD, https://arxiv.org/abs/2603.08806
- CASPER, https://arxiv.org/abs/2608.00378
- Evaluating More with Less, https://arxiv.org/abs/2611.34617
- When Knowledge Changes, https://arxiv.org/abs/2607.26843

Their abstracts and the CASPER and black-box-selection HTML pages were consulted during this revision. Full artifact reproduction and comprehensive novelty review remain work items.

## November 29 implementation checkpoint

The local target-agent pilot now supports real Ollama inference, isolated execution of refund/decline/clarify actions, paired traces, and reported token counts. Four existing premium-return cases provide an integration check. They are not the planned three independently authored development pairs. No actual model performance has been established. Next, verify local model availability and execute this integration check before expanding the dataset or selectors.

## November 30 implementation checkpoint

The four-case integration pilot now has opt-in identical-policy controls for both snapshots, trace links, separate control correctness and agreement measures, and summaries retaining failed execution attempts and missing usage. Three repeats with controls require 72 local model calls. Deterministic test doubles verify the accounting and demonstrate that agreement can coexist with persistent errors; these tests establish no model-performance result.

No Ollama server was reachable at the default local endpoint on November 30, and neither ollama nor llama-server was on PATH. The real-model integration check remains blocked on provisioning a local inference runtime and model. No paid inference was used. Run the documented controlled pilot when a local model is available, inspect raw traces, and measure memory/runtime before expanding to the three development pairs. Fixed execution order, single-decision actions, absent independent human review, and the one-policy-family fixture remain explicit limitations. Counterbalanced ordering and a repeat protocol must be fixed before causal or comparative claims.


## December 1 implementation checkpoint

The pilot now records a seeded shuffled block schedule and counterbalances old-first/new-first transitions across the four cases, flipping each case's order between repeats. With an even repeat count, each case has equal order allocation; with odd counts it differs by one. Each block's two executions remain adjacent. Identical-policy controls are interleaved as separate shuffled blocks. Schema version 2 explicitly maps semantic snapshots to chronological traces and records runtime and inference configuration.

The local endpoint was still unreachable on December 1. All validation remains deterministic test-double evidence. The recorded schedule seed does not seed the model. Immutable model digest collection, real inference measurements, broader domain labels, and independent review remain pending. Use two controlled integration repeats (48 calls) for the first runtime check; freeze the final repeat count and ordering protocol after measuring resource use and before comparative evaluation. The November 30 fixed-order limitation is addressed by this implementation, without establishing causal identification or model performance.

## December 2 real-model checkpoint

Ollama 0.40.19 and qwen2.5:1.5b are installed locally. The 48-call controlled integration run completed with stable model digest and full usage records; see results/local-pilot/protocol.md, the raw JSON, manifest, and findings-2026-12-02.md. All responses asked for premium status, yielding six persistent failures and two recoveries among eight old/new pairs, with zero correct transitions. Identical-policy agreement was perfect despite mostly incorrect actions. The local-runtime blocker is resolved; no selector performance has been demonstrated.

The next decision gate is target suitability: predeclare a development-only comparison of a balanced action prompt and/or larger local model, retaining this negative result and all new evidence. Measure memory as well as latency. Only then expand to three independently authored development policy pairs and strong simple selectors. The final dataset, comparative experiments, independent label review and manuscript remain pending. Model identity is recorded around each pilot; do not modify the serving model during a run.

## December 3 prompt development checkpoint

Completed the fixed v1/v2 comparison: 96 actual local calls with raw prompts, responses, usage and stable model identity. V1 repeated yesterday's uniform membership question. V2 requested already-supplied age on 30/48 calls, which violated the action contract and made all eight old/new pairs incomplete. Neither condition produced a correct transition. See results/local-pilot/findings-2026-12-03.md and its manifest. Keep v1 default; preserve v2 as an audited negative development experiment.

Next, predeclare a target-capacity comparison and an input-reading sanity check. Hold prompts fixed when changing the model; measure runtime and memory. Do not expand the dataset or implement sophisticated selectors while the target uniformly ignores supplied facts. Separate contract-invalid outputs from transport failures in subsequent reporting, without rewriting historical reports. The three independent development policy pairs, broader benchmark, selector comparisons, independent review and manuscript remain outstanding.

## December 4 target and dataset checkpoint

Completed 104 real local calls with fixed v1 policy prompt: both models passed 4/4 input-copy checks; qwen2.5:3b achieved 4/8 correct paired observations versus 0/8 for 1.5B, while still producing repeatable wrong actions. Counts are over four development customers with repeats, not eight independent cases. Raw evidence and resource snapshots are in results/target-check. Use 3B provisionally for development, without attributing the difference solely to parameter count or claiming selector efficacy.

Drafted three independently structured policy changes and 30 customer cases: grandfathered returns, cancellation refunds and booking-fee waivers. Expected outcomes are separate from candidate inputs and checked by a separately written rule implementation. This is solo drafting, not independent human validation. The existing premium-return pilot does not load them. Next implement domain state adapters and a generic paired target runner, conduct a blinded label/prose review with disagreement logging, and execute these development pairs with the 3B target before strong selector comparisons. Dataset expansion and final held-out splits remain gated on that result. No historical negative runs were removed.

## December 5 usefulness gate — revised after reasoning checks

Completed 212 local inference calls: the 3B 30-case domain reference, 8B copying/premium integration checks, the 8B 30-case domain run, and a 40-call reasoning follow-up. Generic domain actions now execute against isolated SQLite state with labels withheld from target prompts. The initial 8B non-thinking domain result was 23/30 correct, with five introduced failures all in expected-preserve cases. However, every one of those five failures disappeared in both reasoning-enabled repetitions with the larger generation budget; five same-domain clean controls also stayed correct (20/20 paired observations).

The user's concern is supported for these examples. These resolved development errors do not justify an industry-need or selector-novelty claim. Do not expand this simple benchmark or start a sophisticated adaptive method as the next step. Prioritize an independently motivated realistic workflow, verify the oracle and target configuration, and establish reproducible regressions before selection research. Drop or narrow the method claim if capable configurations are reliable or simple baselines suffice. The local target is not a frontier-agent proxy, and outcome-selected diagnostics are not held-out evaluation.

See results/stronger-target/findings.md, reasoning-summary.json and manifest.json for evidence and costs; docs/related-work-gate.md reviews concrete overlap with existing work. Existing infrastructure remains useful engineering work. Publication readiness, production relevance, independent label review, realistic multi-step/retrieval cases, and a demonstrated cost-adjusted selection advantage remain unresolved.

## December 6 workflow evidence checkpoint

The primary-source review in [workflow-evidence.md](workflow-evidence.md) establishes product overlap and a documented answer-versus-action failure mechanism, not measured policy-change regressions. The broad missing-market claim is unsupported. No new model inference was performed for this checkpoint.

The [workflow validity protocol](workflow-validity-protocol.md) fixes a local study before implementation: one coherent policy pair, 12 cases, two context conditions, repeated transitions and identical-policy controls. It caps execution at 192 isolated episodes and 1,536 model decisions. This is development evidence with explicit stopping rules, not a selector benchmark. The existing single-decision runner cannot execute it yet.

Next implement the minimal multi-step tool loop and isolated workflow state, author/review the 12 cases, validate independent action/state scoring, and freeze prompts/retrieval/schedule hashes. Run only after those readiness checks. Preserve a clean result if the target adapts successfully. Selector comparisons, expanded datasets and manuscript claims remain gated; no calendar or commit target overrides that decision.

## December 7 workflow implementation checkpoint

Implemented an eight-decision workflow loop with policy search, order lookup, fixed shopper clarification, refund execution and terminal decisions. Each episode owns a fresh SQLite ledger; rejected writes and duplicate attempts remain recorded. Model responses, exact prompts and hashes, observations, per-call usage when available, elapsed time and incomplete executions are retained. No labels are passed to the target runner.

Twelve development cases and separate labels now live in examples/workflow-validity. An independent arithmetic check and scripted correct target validate all 48 case/snapshot/context combinations. The scorer distinguishes actual state from a refund promise, unauthorized writes, required clarification and incomplete runs. Its strict action-contract checks also flag rejected writes even if later corrected; report those separately from policy errors. The seeded schedule has 192 episodes and a maximum of 1,536 model decisions. The complete suite passes 138 tests.

No actual model inference ran for this checkpoint. The current one-document retrieval condition only tests tool invocation, not ranking effectiveness. Remaining pre-run dependencies are documented prose/label review, a frozen run manifest, an experiment orchestrator with identity/usage aggregation and durable partial-run records, and a runtime estimate. Do not call the scripted calibration a natural-failure result or start selector research from it. Next finish these readiness checks and run the predeclared local validity study if its runtime is feasible; preserve a clean result.

The same December 7 batch also completed the experiment driver: exclusive run directories, frozen input copies and source hashes, the explicit schedule, durable per-call start/exit records and per-episode reports, separate control summaries, usage records and endpoint identity checks. Interruption tests preserve completed episodes and the in-flight attempt without creating a success summary. The suite now passes 140 tests. Model inference, the prose/label review log and a runtime estimate remain pending. A partially executed attempt has unknown usage when the server did not return it; do not assign zero cost or silently rerun it.

## December 8 live workflow readiness checkpoint

Completed solo prose/label review with no fixture changes, then the predeclared four-episode timing probe: 14 actual local calls, stable Qwen3:8B identity, 4,938 input and 8,334 output tokens, 469.10 seconds. All original traces and strict verdicts are retained in results/workflow-validity. The full-context old-policy episode refunded correctly after unnecessary questions. The new-policy response correctly expressed a decline but was rejected for an extra explanatory field. Both retrieval episodes skipped policy search; the new-policy episode incorrectly refunded without observing the changed rule.

Do not interpret this as a confirmed semantic policy regression or selector signal. The timing probe has no repeated or same-policy controls, and its two retrieval executions saw identical target-visible inputs. It diagnoses missing policy access and a parser confound. Future runs now accept optional text reason on finish while retaining raw responses and strict executable-field validation; the amendment does not rewrite historical results. Offline audit and component diagnostics separate missing usage, incomplete runs, final state and conversational friction. The suite passes 152 tests.

The 192-episode projection is approximately 6.25 hours; the eight-decision projection is 14.3 hours, both uncertain estimates from one case. The full study remains unstarted. Next predeclare a competent policy-access configuration and compare it against full context in a small development check before spending the full-study budget. If direct policy access resolves the error, preserve that result and narrow the motivation; do not manufacture additional failure modes. A split-run protocol must preserve original schedule and all attempt costs before a long study spans sessions. No model-selection or production relevance claim is established.

## December 9 completed policy-access comparison

Implemented and tested append-only chunks with exclusive locking, source/data/configuration checks, episode publication hashes and pre/post model identity verification. Verified continuation skips completed episodes, and refuses interruptions or changed evidence. The full suite passes 164 tests. The execution guide is docs/workflow-chunks.md.

Completed all eight predeclared development episodes in four chunks, with 31 real local calls, 13,441 input and 16,872 output tokens, and 985.56 seconds of summed chunk time. Identity and evidence hashes verified. The local server was stopped. See results/workflow-validity/findings-2026-12-09.md and the complete access-2026-12-09 artifacts.

All eight observed ledgers matched expectations, but strict outcomes were two correct, five incorrect for unnecessary clarification, and one incomplete after duplicate/malformed commands. Both guarded repetitions searched policy and made the correct refund/decline choices. No access rejection occurred, so enforcement cannot be separated from the new instruction. These are not eight successful episodes or a causal improvement estimate. The original ineligible refund did not recur; no completed pair introduced a strict failure.

Retire this case as support for a semantic policy-regression or selector-advantage claim. Do not launch the 192-episode study merely because chunking now makes it feasible. Next independently justify a workflow and suitable target with relevant failures that survive ordinary integration fixes; review evidence before new fixtures or inference. If that cannot be supported, narrow the result to an engineering/negative-results artifact and change the method-paper direction. Preserve all costs and historical scores. The local target still exhibits conversation/tool unreliability, which cannot be relabelled as policy-change-specific failure.

## December 11 external-evidence gate

Reviewed the primary related-work sources, including CASPER's December 8 v2, plus existing state/trajectory evaluation designs. Audited TDAD's public repository at 9ed75232efeecd5420f1490192f413e1ffc0170e without importing or executing its code. The saved inventory identifies 24 individual aggregate run summaries, eight specification versions, matching combined run identities and a partial aggregate view. Case-level paired failures were not established from this material. New tests demonstrate why unchanged aggregate accuracy cannot identify introduced failures. All 170 tests pass; no new target inference or paid calls occurred.

The detailed source-backed decision and reproduction command are in docs/research-decision-2026-12-11.md. No-go for expanding the selector experiment or porting an external benchmark on current evidence. Go for preserving the reproducible engineering/negative-results artifact. Next conduct a bounded search for a public case-level version-change artifact with a clear intervention, oracle and suitable target; inspect actual files before integrating. If none supports a defensible problem, present a concrete research-direction change. Do not repeatedly rerun retired cases or substitute commit volume for research validation. No December 10 delivery is present in fetched main; do not backdate a replacement.
