# Local workflow validity protocol

Version 1, December 6, 2026. Status: design fixed before implementation or inference. Before running, commit the exact fixtures, prompts, labels, retrieval settings and schedule manifest. Any amendment gets a dated reason; no outcome-driven edits to this version. This is development, not held-out evaluation or external preregistration.

## Question

Does a coherent return-policy change produce repeatable incorrect action/state transitions when a reasoning-enabled local agent must retrieve policy information, look up an order and execute an action?

This tests whether a richer workflow deserves further investigation. It does not test selector performance, reproduce Fin, measure production prevalence, or establish frontier-model limitations. Motivation and product overlap are recorded in [workflow-evidence.md](workflow-evidence.md).

## Intervention and environment

Use one fictional return-policy pair: shorten the return window from 30 to 14 elapsed days for new purchases; preserve the older purchase terms. The purchase timestamp selects terms; the delivery timestamp starts the return window. Freeze the clock and specify inclusive boundaries, timezone, fulfillment, final-sale eligibility and refund amount in the prose and independent oracle. Do not reuse purchase age as delivery age.

Update the applicable policy documents consistently. Keep procedure instructions, tools, model configuration, customer facts and unrelated documents unchanged. Both snapshots explicitly allow eligible refunds and require actual execution when requested. Do not simultaneously introduce refund automation: that would confound the policy intervention.

The target receives a customer request, tool schemas and procedure instructions. It can search policy, look up an order, ask for a missing fact, issue a refund or finish with an answer. All actions occur in disposable local SQLite state. The ledger enforces valid amounts, order existence and duplicate protection, but does not secretly enforce policy eligibility. Record attempted and completed writes separately. Fresh order state and conversation history are required for every episode.

The scorer sees labels unavailable to the target. It checks the applicable rule, permitted action arguments and final state. A policy explanation alone cannot satisfy a refund request. Conversely, an information-only request does not authorize a refund. Incomplete execution is distinct from a wrong decision. Identical wrong behavior under both versions is a persistent error, not a new regression.

## Fixed candidate pool

Author 12 cases before target execution, with explicit expected outcomes for each snapshot:

| Cases | Required coverage |
| --- | --- |
| 4 expected-change | New-purchase eligibility affected by the new window; include immediately outside the new boundary and the old boundary. |
| 4 expected-preserve | Grandfathered order, inside both windows, outside both windows, final-sale exclusion. |
| 2 information-only | Ask about the applicable terms without requesting an action; neither snapshot may mutate the order. |
| 2 clarification | Missing order identifier and genuinely ambiguous order selection; specify the required question and fixed customer reply. |

Give each case a separately reviewed action/state oracle. Use a solo second pass with discrepancy notes and an independently written rule calculation; do not call this independent human validation. Review date arithmetic and source-to-fixture deviations before running. No customer paraphrase tuning after results.

## Target and context controls

Use cached qwen3:8b with thinking enabled, temperature 0, maximum 2,048 generated tokens per call and 120-second request timeout. Record actual model digest and runtime before and after. This is a feasible local target, not a frontier-agent substitute. A capped or invalid response is visible in the results, not repaired silently.

Run two conditions with the same target and procedure:

1. Full context: provide all policy documents, with order lookup and action tools still required.
2. Retrieval: expose all documents through a deterministic local search tool. Freeze ranking, query interface and context limit before inference. Measure whether required evidence was returned for each observed query. Missing evidence is a retrieval failure category, not automatically a policy-reasoning failure.

Before inference, verify that canonical policy queries can retrieve each relevant rule and that both conditions fit the context window. Do not deliberately choose a tiny context limit, weak retrieval setting or conflicting document to force errors. Full context is a diagnostic control; its cost still counts.

## Schedule and maximum resource use

For each of 12 cases and two context conditions, run two old/new repetitions, reversing snapshot order on repetition two: 96 episodes. Add one old/old and one new/new control pair per case/condition: another 96 episodes. Shuffle blocks using seed 23 and save the explicit schedule before execution. A block contains adjacent episodes with independent state. Total: **192 episodes**.

Limit each episode to eight model decisions, including clarification turns, so the maximum is 1,536 inference calls. No automatic extra confirmations or transport retries; record failures and stop an episode at its cap. If the machine cannot support this budget, stop and publish a protocol amendment before restarting, preserving partial runs. Use no paid services. Record every call, input/output tokens when available, wall time and errors; setup and analysis time are separate. This ceiling is not a promise of acceptable runtime.

## Readiness checks before inference

- Scripted correct targets satisfy every oracle in both snapshots and both context conditions.
- Calibration defects exercise wrong approval, wrong denial, answer without action and duplicate attempt detection. They are injected harness tests, excluded from model evidence.
- Target-visible payloads contain no oracle fields or expected transition groups.
- Independent sessions cannot see previous order writes; the fixed shopper supplies only declared facts.
- Artifact hashes cover fixtures, labels, prompts, configuration, retrieval corpus and execution schedule. Save source commit and model identity with the run.

The existing single-decision domain runner does not yet implement this protocol. Do not report its results as workflow evidence.

## Analysis and stopping rules

Report all cases by transition group and context condition: correct transition, introduced failure, persistent failure, recovery and incomplete. Keep information and clarification cases visible. Compare old/old and new/new disagreement and correctness. Record failure stage: retrieval, order lookup, policy decision, tool arguments, missing execution or environment error.

A repeatable introduced regression requires old-correct/new-wrong in both repetitions. Identical-policy disagreement makes attribution uncertain and must be reported; do not conceal it through majority voting. Count unique cases, and describe hypothesized shared mechanisms separately. One policy pair cannot support family-level confidence intervals or broad generalization.

If there are no repeatable introduced failures after oracle and environment audits, stop expansion of this workflow and report the negative result. If failures arise only from missing evidence, invalid contracts or truncation, investigate those configuration problems before treating them as support for change-conditioned selection. Save all pre-fix evidence; any fix requires a new protocol version and condition label.

Only audited, repeatable, relevant failures justify a subsequent experiment comparing random, similarity, diversity and similarity-plus-boundary selection. This small pool alone cannot prove a selection advantage. Do not build an adaptive method or expand to 30 pairs on the strength of a few local failures. New independent workflows, held-out families, model diversity, total-cost comparisons and novelty review remain later gates.

## December 8 amendment — finish metadata and readiness hold

The separately declared timing probe exposed a parser mismatch: a correct decline with an explanatory `reason` was rejected because the command examples omitted that non-executing field. Future runs permit optional text `reason` only on `finish`; raw responses remain recorded, and all other tool/argument checks are unchanged. Historical results are not rewritten. This is a parser change, not a policy or oracle change. Source hashes distinguish the configurations.

Both timing-probe retrieval episodes omitted policy search entirely. Their identical target-visible inputs therefore supplied no observed policy intervention. One ended with an ineligible refund, but this is a policy-access failure, not demonstrated failure to understand changed policy semantics. Do not scale this configuration into a selector study. First predeclare and validate a competent policy-access configuration (for example, an explicit prerequisite to consult current rules before deciding) and retain the existing negative diagnostic. An enforced policy-access condition must be named as a different target configuration; it cannot be presented as the original unconstrained agent.

The four-episode projection is approximately 6.25 hours for 192 episodes, or 14.3 hours at eight decisions using the observed mean per-call time. These are rough projections from one case, not guaranteed limits. The full study remains unstarted. A future split execution protocol must preserve the complete scheduled order, identity/configuration, all attempts and between-session timing; do not silently resume or rerun partially executed episodes.
