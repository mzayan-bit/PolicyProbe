# Workflow evidence review

Reviewed December 6, 2026. This is a focused primary-source review, not a systematic market survey. Product documentation can change. No customer incident dataset or commercial agent was accessed.

## Evidence and its limits

| Source | Evidence type | Supported conclusion | Not established |
| --- | --- | --- | --- |
| [Intercom Fin Evals](https://www.intercom.com/help/en/articles/15899411-fin-evals-explained) | Existing product capability | Multi-turn simulated conversations, automatic checks, repeated regression tests and testing release-specific content/procedures already exist. The page explicitly excludes execution of workflows after handoff. | A market-wide testing gap; absence of all state checks; superiority of PolicyProbe. |
| [Intercom procedure troubleshooting](https://www.intercom.com/help/en/articles/13704396-troubleshooting-fin-procedures-and-data-connectors) | Vendor-documented failure mechanism with illustrative example | A relevant help article can lead to a policy answer instead of triggering the requested refund procedure. The described procedure collects an order number, checks eligibility and processes a refund. | Measured incident frequency, a demonstrated policy-change regression, or failure of our local target. The vendor also documents mitigations. |
| [Shopify return rules](https://help.shopify.com/en/manual/fulfillment/managing-orders/returns/return-rules) | Operational semantics | Rules are associated with purchases; changes affect future orders. Returns concern fulfilled items. This motivates separating order lookup, applicable policy version and the requested action. | Evidence that an LLM fails; a complete Shopify simulation; permission to describe our fictional environment as Shopify-compatible. |

The Evals handoff limitation is specific to that documented feature. It is not evidence that downstream state verification is a new research contribution. Other products and agent benchmarks must still be compared.

## Decision

Withdraw the broad premise that end-to-end policy regression testing is missing from the market. Existing tools support the general developer workflow we originally proposed. A smaller possible research contribution remains **cost-effective selection of action-transition tests**, conditional on relevant failures and stronger comparisons.

The documented answer-versus-action mechanism motivates a small, local workflow validity study. It does not prove the mechanism will occur after our policy edit. Preserve both successful and unsuccessful executions. Do not disable procedures, hide required instructions, or inject stale content to manufacture a natural failure result.

A procedure rollout from human handoff to automated refund is another plausible study, but changes the intervention from policy semantics to workflow configuration. Keep it separate rather than silently extending the original question.

## What evidence would change the decision?

- Reproducible failures under a coherent policy update and a competent target could justify a limited workflow study.
- A clean local study weakens that motivation; retain it as a negative result instead of expanding templates until something breaks.
- Production relevance still needs independent operational evidence or a partner-supplied historical edit. Public troubleshooting prose alone cannot supply that validation.
- Research novelty still needs artifact-level comparisons and measured gains against strong simple selectors. Product overlap neither proves nor disproves a narrower algorithmic contribution.

The follow-up design is in [workflow-validity-protocol.md](workflow-validity-protocol.md). It is a local pre-execution specification, not an externally registered study or a result.
