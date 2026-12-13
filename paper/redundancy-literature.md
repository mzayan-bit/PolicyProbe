# When extra reasons change a test score

*Targeted review of primary research, December 13, 2026. This note complements the [software testing review](related-work.md). It does not establish priority or exhaustive coverage.*

## Closest comparisons

| Research question | Earlier evidence | Implication for PolicyProbe |
| --- | --- | --- |
| Can a request violate more than one policy? | [Cisneros-Velarde, ACL Industry 2026](https://aclanthology.org/2026.acl-industry.21.pdf), especially the data design on page 3, evaluates organizational policy compliance with a single violated policy per noncompliant request. | Our direct decision task varies how many conditions within a fixed rule independently justify the same outcome. The cases are synthetic and score a single permission. We do not identify every violated policy. |
| How many proofs can justify an answer? | [multiPRover, NAACL 2021](https://aclanthology.org/2021.naacl-main.287/) generates multiple proof graphs over language rules. [LogicGraph, 2026 preprint](https://arxiv.org/abs/2602.21044) evaluates reasoning with solver-verified minimal proofs. [Juran et al., 2026 preprint](https://arxiv.org/abs/2611.33303) distinguish intended proof difficulty from what any successful proof must establish. | Counting sufficient justifications is established. Our contrast holds policy text and answer balance fixed while changing numeric facts. The model supplies no proof. A decision gives no direct evidence about the proof it used. |
| Does more than one path make reasoning harder? | [Khalid et al., ACL 2025](https://aclanthology.org/2025.acl-long.433/) find that disjunctive reasoning about spatial and temporal relations can be difficult when models must generalize across paths. | Requiring a model to resolve several paths differs from letting any one of several true conditions suffice. Both effects can coexist. Avoid a general claim that redundancy improves reasoning. |
| Can correct answers conceal shortcuts? | [McCoy et al., ACL 2019](https://aclanthology.org/P19-1334/) use counterexamples to diagnose syntactic heuristics. [Jiang et al., EMNLP 2024](https://aclanthology.org/2024.emnlp-main.272/) test token biases on synthetic logic problems. | Use the entire decision table, include constant and partial-rule baselines, and report answers consistent with a shortcut as behavioral matches. Internal computation remains unobserved. |
| Does order matter? | [Chen et al., ICML 2024](https://proceedings.mlr.press/v235/chen24i.html) vary premise order while preserving the logical problem. [Pezeshkpour and Hruschka, NAACL Findings 2024](https://aclanthology.org/2024.findings-naacl.130/) examine answer-option permutations. | Varying the order of input facts, policy clauses, output options and independently issued calls tests four different effects. Rotating the request schedule alone cannot control the first three. |
| Is a reproducible label necessarily justified? | [Xiao and Cai, 2026 preprint](https://arxiv.org/abs/2611.07042) trace policy benchmark decisions to source rules and rescore fixed responses to detect reference and evaluator failures. | A second implementation can reproduce a mistaken adaptation. Keep [source assumptions](source-review.md), disagreements and independent human review status visible. |

## A baseline that explains the direction without better reasoning

In the [three-condition experiment](controlled-results.md), a decisive condition is a failed requirement for an AND rule or a satisfied route for an OR rule. Consider a deterministic evaluator that inspects a fixed subset of the conditions and reverses the anchor only if it sees a decisive condition. Among the three possible single changes and three possible double changes, every position occurs equally often.

| Conditions inspected | Single-change accuracy | Double-change accuracy | Difference |
| --- | ---: | ---: | ---: |
| None, always keep the anchor | 0/3 | 0/3 | 0 |
| One | 1/3 | 2/3 | +1/3 |
| Two | 2/3 | 3/3 | +1/3 |
| All three | 3/3 | 3/3 | 0 |

For example, a rule that ignores just the attendance requirement can still deny every doubly disqualified room request correctly. One request that fails only attendance exposes the omission. This calculation conditions on changed cases. A strategy that always reverses the anchor also scores 3/3 in both columns but fails the anchor. Report anchor performance alongside this contrast.

More generally, under uniform placement of *r* decisive conditions among *n* positions, a fixed subset of *k* inspected positions misses all of them with probability C(*n* − *k*, *r*) / C(*n*, *r*), where C counts combinations. This is an analytic baseline for the stated design. It does not estimate how many conditions any checkpoint actually inspects. For nested rules or overrides, enumerate the minimal sufficient sets under the reference semantics before adopting a comparable baseline.

## Defensible contribution

The strongest claim is a bounded comparison of **test composition** across direct answers and saved predicates. In the original six numeric fixtures each of four checkpoints scored higher on changes with two sufficient reasons, even though no checkpoint answered every snapshot correctly on any of the six policies. In contrast, both screening methods retained exactly the same generated rules in the initial controlled test. The two outcomes address different questions. They cannot establish a general causal effect of redundancy on reasoning, a new coverage criterion or safe autonomous execution.

For each new structure, describe what a sufficient reason means and whether reference outcomes are balanced. Report policy-specific contrasts and all tied or reversed results. Check whether a partial-rule baseline predicts the direction. When labels, numeric magnitude or feature positions change together, describe the residual confounding explicitly. Additional checkpoints on the same tasks test checkpoint transfer. They cannot substitute for new task structures or independent labels.
