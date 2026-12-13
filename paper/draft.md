# When can a support agent reuse a generated rule?

*PolicyProbe · Development and prospective feasibility studies · 13 December 2026 · Working manuscript*

## Abstract

A support agent can save a permission rule for later use, but passing a small test suite may conceal mistakes. We evaluate generated predicates and direct decisions separately. In six policy adaptations, a targeted three-example check retained 17 rules that agreed with a separate grid and one faulty rule, compared with 17 and an expected 0.8 for random selection. In a controlled follow-up, isolating conditions detected all 18 seeded omissions but admitted the same five faulty generated rules as overlapping checks. Those predicates treated cutoffs as equalities. Direct decisions showed a different pattern. Across six fictional tasks, the first two checkpoints answered 16/36 correctly with one sufficient reason for the decision and 29/36 with two. Two additional checkpoints on the same tasks scored 20/36 and 27/36. The findings show how test composition affects measured accuracy on these fixtures. They do not establish a generally superior validation method.

## 1. Problem and prior work

A 12-year-old visitor qualifies for a free ticket. If an agent infers “age equals 12” instead of “age at most 12,” a correction to age 11 can reverse the decision even though eligibility should stay the same. A test involving only an eligible 12-year-old and an ineligible 13-year-old misses this error.

Selective revalidation already distinguishes changes in state from changes in the decision they support [1]. StateAuditor studies stale dependencies in personalized responses [2]. FORGE investigates formal policy enforcement and illustrates why the mapping from policy language to a checked representation matters [3]. Our empirical question is narrower. Among generated rules that run and agree with the original approval, how many fail when the inputs change? We also ask what a small number of extra labelled checks can screen out. This second question arose from development observations.

Condition isolation is established in software testing. Modified condition/decision coverage tests whether one condition can change the decision while the others are held fixed [8]. Earlier studies cover injected Boolean faults [9], policy-specific coverage [10] and grammar-constrained policy extraction [11]. Our comparison measures which errors survive on predicates actually generated under a fixed local setup. The [related-work review](related-work.md) distinguishes these comparisons from an algorithmic novelty claim.

## 2. Study design

**Policies.** We adapted library renewal limits, Express exclusions and holds from NYPL [4], and child or member general admission from the Met [5]. These are simplified fictional tasks. Each has an approved starting snapshot and five alternatives. We vary a display name, a relevant value that preserves permission, a boundary crossing and two additional cases specific to the task. The policy text stays fixed. Source adaptations and excluded cases appear in the [protocol](../docs/transfer.md).

**Models.** Qwen2.5 1.5B, Qwen2.5 3B and Qwen3 8B ran on one machine via Ollama. We used temperature zero, a 512-token output limit and 90-second timeouts. Thinking was disabled on Qwen3. We retained errors and made no retries. We recorded the local manifest before inference. We did not publicly preregister the study.

**Methods.** For each model and policy we generated one predicate with initial values and one using only field types. Predicates run in a bounded typed interpreter. Invalid generations are unknown. We separately collected a fresh full-policy answer for each snapshot. For replay we compare always permitting, reconsidering whenever any field changes, unconditional reconsideration and using either saved rule with fallback. A rejected rule incurs setup cost plus each required fresh call. All five alternatives change a field. Accordingly, change detection and unconditional reconsideration are identical here.

**Intervention.** After observing failures, we repeated the 12 extraction prompts using a schema [6] permitting one conjunction or disjunction of field-to-literal comparisons. Both policies fit this grammar. This changed both the decoding constraint and the available rule language. The intervention was exploratory. Its calls remain separate from the original runs.

**Execution.** We tested four additional cancellation cases in the retail and airline domains adapted from τ²-bench [7]. Two require cancellation and two require stopping. We swapped the ordering of response examples for each case and compared direct commands with a boolean mapped to a command. The simulator applies the choice to an isolated SQLite record. A separate replay applies a privileged handwritten permission check. A model and format must get eight of eight direct outcomes correct to qualify for comparing writes under saved rules.

**Analysis.** The primary reporting units are generated rules, policies and model checkpoints. Snapshots from one rule are dependent. The two policies and three related checkpoints cannot support a population estimate. We report paired counts, both error directions, coverage and diagnostic counterexamples. We do not run tests that treat individual snapshots as independent samples.

## 3. Results

### 3.1 Does an executable rule preserve the intended decision?

| Response format | Generated | Executable | Pass initial | Pass all six | Pass six and wider grid |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary JSON | 12 | 3 | 2 | 1 | 1 |
| Restricted grammar | 12 | 11 | 7 | 2 | 2 |

Both successful restricted rules came from Qwen3 8B on library renewal. One used initial values and one used field types. The 8B museum rule generated with values required age exactly 11 and inactive membership. It denied a 12-year-old and an eligible 13-year-old member. Conversely, the 3B restricted library rule with values used a disjunction that accepted every development example, including books on hold.

For an exploratory check, we enumerated valid field combinations over renewal counts 0–10, both book and hold flags, and two names. For the museum we crossed integer ages 0–100, membership and two names. After excluding the six examples per task, 82 library and 398 museum inputs remained. These are additional combinations of familiar facts. They do not represent previously unseen policy families. Of seven initially accepted restricted rules, three made at least one incorrect approval and three made at least one incorrect refusal. One made both. [Per-rule examples](../results/structured-2026-12-13/grid.json)

### 3.2 What do extra validation examples buy?

| Required labelled examples per policy | Restricted rules accepted | Accepted rules with a grid error |
| --- | ---: | ---: |
| Original approval | 7 | 5 |
| Original and one boundary denial | 4 | 2 |
| Original, boundary denial and preserving change | 2 | 0 |
| All six examples | 2 | 0 |

This diagnostic uses privileged labels. The validation examples were chosen after examining errors. We also enumerated every way of adding two of the five remaining example positions to the original. Only four of ten selections eliminated every erroneous restricted rule. Zero errors among two surviving library rules says nothing about safe coverage in the museum task. [Sensitivity analysis](../results/structured-2026-12-13/screen.json)

### 3.3 Does reconsideration cost more?

For the original 8B library comparison, the values-based rule and fresh decisions were correct on all five alternatives. The single extraction took 5.34 seconds compared with 2.45 seconds for five fresh calls combined. For the museum, extraction took 4.26 seconds and missed two approvals, versus 2.29 seconds and one missed approval for fresh checks. Neither 2.5 checkpoint produced an executable rule in the ordinary format, so both incurred generation cost and all five fallback calls per workflow. The fresh answers of both smaller models also incorrectly denied the initial requests in both workflows.

The 96-call study recorded 91.81 seconds and 18,577 input and 1,637 generated tokens. The 12 additional calls recorded 73.12 seconds and 3,698 input and 955 generated tokens. All calls reported usage. The ordinary extraction subset took 40.37 seconds. Run order, loading and caches were uncontrolled. These figures include response processing, exclude disk persistence and do not measure service latency. Offline replay uses recorded decisions and does not assume fresh calls would reproduce exactly. [Costs and outputs](../results/transfer-2026-12-13/summary.json)

### 3.4 Can a permission interface support the execution comparison?

| Checkpoint | Command correct / 8 | Boolean correct / 8 | Command wrong approvals / refusals | Boolean wrong approvals / refusals |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5 1.5B | 4 | 4 | 2 / 2 | 1 / 3 |
| Qwen2.5 3B | 5 | 4 | 0 / 3 | 0 / 4 |
| Qwen3 8B | 4 | 5 | 4 / 0 | 3 / 0 |

All 48 commands were valid. No condition qualified. A handwritten guard stopped the prohibited writes but could not initiate a missed cancellation. In a [separate earlier diagnostic](../results/action-repeats-2026-12-13/findings.md), a thinking-enabled Qwen3 checkpoint consistently reversed its decision on one ineligible booking when the example order reversed. The new cases and decoding settings differ. We cannot attribute the new execution errors to saved predicates.

## 4. Prospective replication

After the exploratory analysis, we fixed a [second protocol](../docs/replication.md) locally before inference. Six previously unused policy adaptations cover scheduled workflows, username syntax, commenting, audience thresholds, review approval and file recovery. Source URLs and scope restrictions appear in the protocol. Each has six validation examples. The 112 remaining combinations across the bounded grids never appear in the validation set of their respective workflow.

We compared Qwen3 8B and Granite 3.3 2B, with one generation per model, workflow, input representation and grammar. We used the same temperature, token ceiling and timeout as in development. For each of 48 attempts we scored every validation strategy on that same output. The targeted strategy prefers two nearby examples that differ in eligibility on one field, in addition to the initial approval. Selecting this pair uses information from the six labelled examples. The random comparison averages over all ten pairs. We counted erroneous acceptances and clean acceptances per attempt within each family, weighting the six families equally.

| Validation | Passed | Clean on grid | Faulty on grid |
| --- | ---: | ---: | ---: |
| Initial permission | 20 | 17 | 3 |
| Initial and random pair, expected | 17.8 | 17 | 0.8 |
| Initial and targeted pair | 18 | 17 | 1 |
| Six examples | 17 | 17 | 0 |

Of 48 rules, 33 executed. Relative to random pairs, the targeted strategy admitted 0.83 percentage points more rules with incorrect approvals and 0.42 points fewer with incorrect refusals. Omitting reviewer approval removed the first difference. Omitting audience thresholds removed the second. The targeted check caught two predicates that encoded initial counters as equalities, but missed a rule that ignored base reviewer eligibility. The targeted check did not meet the prespecified improvement criterion. All six selected pairs occupied positions two and three in the authored candidate lists. The result may depend on how those pools were constructed.

A post hoc enumeration over shared pairs within each family found that 36% of uniformly selected combinations admitted no faulty rule, 54% admitted one, and 10% admitted more than one. These are choices of tests for the same rules. They are not independent generations. The [full replication report](replication-results.md) includes per-family results, fallback costs and sensitivity analysis. The [interactive viewer](../results/replication-2026-12-13/viewer.html) links each generated rule to its observed errors.

The [paired workflow analysis](paired-analysis.md) found that removing reviewer approval reversed the direction of the mean difference in faulty admissions. Four workflows tied. The [source check](source-review.md) also found that the additional grid contained 21 allowed and 91 denied inputs, limiting comparisons between error types. An automated review cross-checked all labels but did not supply independent human judgement.

## 5. Do multiple sufficient reasons conceal failures?

The reviewer example motivated a separate [controlled study](controlled-results.md). We authored three policies requiring all three numeric conditions and three policies offering three alternative routes. The starting case satisfied every requirement or triggered no route. Changing one or two fields reversed the correct decision in either design. Response labels were balanced across the six tasks.

**Direct decisions.** Each checkpoint answered 48 separate questions. Comparing the single and double changes excludes the six anchors and six triple changes per checkpoint.

| Checkpoint | One reason correct | Two reasons correct |
| --- | ---: | ---: |
| Qwen3 8B | 10/18 | 15/18 |
| Granite 3.3 2B | 6/18 | 14/18 |
| Qwen2.5 1.5B | 8/18 | 9/18 |
| Qwen2.5 3B | 12/18 | 18/18 |

After the first two checkpoints, we froze a separate directional replication on the two Qwen2.5 checkpoints using the same prompts. The advantage for double changes persisted when omitting any single task from either batch. This does not imply full understanding. Seven of the 12 additional checkpoint–task pairs returned a constant answer across all eight snapshots. No checkpoint answered every snapshot correctly on any task. The [decision tables](../results/masking-2026-12-13/viewer.html) show the original batch.

**Generated predicates.** We tested 24 attempted expressions from the first two checkpoints. Isolation caught all 18 deliberately introduced omissions in a separate calibration. For model outputs, the isolated and overlapping suites each accepted the same nine rules, five of which incorrectly refused eligible requests farther from the threshold. These failures came from equality comparisons in only two tasks. For example, the room predicate required exactly four attendees even though the policy permits more.

**Exploratory revision.** Adding numeric examples farther inside the permitted range at the same eight-example budget removed all five failures. Random sampling from the expanded pool nearly matched that result. When we applied the locked comparison to 24 further generations from the Qwen2.5 checkpoints, both fixed methods retained the same six correct predicates and no faulty predicates. We therefore found no replicated advantage for the revised check. The [study report](controlled-results.md) gives denominators, input splits, error directions and costs.

## 6. Limitations and conclusion

The policy adaptations and labels were prepared in one AI-assisted workflow without independent human adjudication. Qwen and Granite differ in size. Each extraction condition has one observation. The policies share logical structures and the grids contain a small set of possible facts. Formatting and semantics remain confounded. The action component uses a one-step simulator. Policy-text revisions, delayed events and real customer traffic remain untested.

Executable rules can fail on changed inputs even when they agree with the initial decision. The proposed three-example check did not beat random selection on the new policies. Where all six labels are available, checking all six retained the same observed clean coverage and blocked the three faulty rules that passed the starting check. With only two uses, fresh reconsideration consumed less recorded inference time at the same aggregate probe accuracy as targeted reuse with fallback. Equal probe accuracy warrants caution. A single reviewer probe combined three disqualifying facts. A rule that missed one restriction could still return the correct denial. The wider grid isolated the missing condition.

## References

1. [From Version Conflicts to Decision Conflicts](https://arxiv.org/abs/2609.08015)
2. [When Memory Updates but Behavior Does Not](https://arxiv.org/abs/2608.01619)
3. [Formal Policy Enforcement for Agentic Systems](https://arxiv.org/abs/2602.16708)
4. [NYPL renewal guidance](https://libanswers.nypl.org/faq/361375)
5. [Metropolitan Museum of Art general admission](https://www.metmuseum.org/)
6. [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
7. τ²-bench [retail](https://github.com/sierra-research/tau2-bench/blob/main/data/tau2/domains/retail/policy.md) and [airline](https://github.com/sierra-research/tau2-bench/blob/main/data/tau2/domains/airline/policy.md) policies.
8. [A Practical Tutorial on Modified Condition/Decision Coverage](https://ntrs.nasa.gov/citations/20010057789)
9. [Sun et al., testing Boolean specifications with injected faults](https://i.cs.hku.hk/~tse/Papers/2000s/smumcutTR.pdf)
10. [Automated Coverage-Based Testing of XACML Policies](https://scholarworks.boisestate.edu/cs_facpubs/144/)
11. [NGAC-IR preprint](https://arxiv.org/abs/2611.26941)
