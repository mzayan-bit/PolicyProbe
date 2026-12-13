# What prior testing research already covers

*Targeted review, December 13, 2026. This is a scope check of selected primary sources. A systematic search and direct baseline reproductions remain open.*

## The failure mechanism

A reviewer must be eligible, must not have authored the change and must not have contributed commits. The [generated rule](../results/replication-2026-12-13/62.json) checked only the last two conditions. A case failing all three checks still elicits the correct denial. To reveal the missing restriction, keep the reviewer outside both excluded groups and change only eligibility. The two implementations then disagree on the ineligible case.

This observation belongs to established software testing research.

- **Single faults.** [Sun, Sim, Tse and Chen, ICS 2004](https://i.cs.hku.hk/~tse/Papers/2000s/smumcutTR.pdf) evaluated MUMCUT on Boolean expressions with deliberately injected faults, including omitted literals. The reviewer defect has the same logical shape. A seeded mutation establishes what a test can detect under a specified fault model. Its frequency says little about how often a language model makes the mistake.
- **Independent effects.** The [NASA tutorial on modified condition/decision coverage](https://ntrs.nasa.gov/citations/20010057789) describes unique-cause independence pairs. A pair demonstrates that one condition can change the decision while the other conditions remain fixed. In a conjunction of three independently variable gates, an all-true case and three isolated denials suffice to demonstrate each gate. A budget of three examples cannot cover all three this way. Changing one customer field need not isolate one logical condition. Several predicates may read that field. A denial with multiple reasons also does not by itself demonstrate the distinct coverage criterion called masking MC/DC.
- **Policy-level testing.** [Xu, Shrestha and colleagues, Automated Coverage-Based Testing of XACML Policies](https://scholarworks.boisestate.edu/cs_facpubs/144/) compared rule, rule-pair, decision and MC/DC coverage for access-control policies. They found stronger fault detection with decision and MC/DC suites than with existing methods in their experiment. The present study does not establish superiority over those methods. Its three-example selector neither constructs nor verifies full MC/DC suites.

## What policy translation work already covers

[Policy→Tests](https://github.com/gautamvarmadatla/Policy-Tests-P2T-for-operationalizing-AI-governance) generates structured policy rules and executable checks. [Habib, Zhang and Haider's NGAC-IR preprint](https://arxiv.org/abs/2611.26941) uses grammar-constrained extraction, deterministic compilation and back-translation to verify access-control policies. [FORGE](https://arxiv.org/abs/2602.16708) addresses formal enforcement for agentic systems. [Selective revalidation](https://arxiv.org/abs/2609.08015) already distinguishes changes to stored facts from changes that invalidate a pending decision. These sources constrain novelty claims about compiling policies, constraining output, detecting omissions and reconsidering pending actions.

## Defensible scope for PolicyProbe

The [replication](replication-results.md) asks an empirical question. Given an already generated rule and a small labelled pool, which validation examples screen out rules that make incorrect approvals or refusals on additional inputs, and how much does fallback cost? The experiment retains malformed outputs in the denominator. It reports both faulty rules accepted and correct coverage retained. On this sample the targeted check retained the same 17 grid-correct rules as random selection and admitted one faulty rule against an expected 0.8. This is a bounded negative result. One observed reviewer omission cannot establish a general rate of hidden gate failures.

A stronger future comparison would derive condition-isolating pairs from a separately specified reference policy. Generating pairs only from the model output could hide the very condition that disappeared. Report how many reference conditions are independently testable, how often the candidate pool contains the needed pairs, and how much reference-authoring effort each method receives. Compare full suites and equal-budget subsets separately. Preserve the distinction between real extraction errors, seeded mutations, and errors in a model's choice of action. Verification on a finite grid does not imply correctness outside that grid.
