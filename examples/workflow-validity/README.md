# Workflow development fixtures

Drafted December 7, 2026 under docs/workflow-validity-protocol.md. Twelve customer cases, one fictional policy pair, a fixed Karachi calendar date and separate scorer labels. These are development fixtures, not independent operational data or held-out families.

`inputs.json` contains both policy snapshots and the environment inputs. The runner receives the customer request, appropriate policy view and tool results; the complete order list and fixed shopper replies stay in the environment until requested. `labels.json` is scorer-only. Never supply it to a model or test selector.

The four affected cases lie outside the new window and inside the old one. Preserved cases cover grandfathering, the inclusive 14-day boundary, ineligibility beyond 30 days and final sale. Two information-only cases forbid writes. Two clarification cases require a fixed question followed by a fixed customer response.

Tests independently compute eligibility from purchase and delivery dates and execute all 48 case/snapshot/context combinations using a scripted correct target. That target intentionally uses labels and supplies **calibration evidence only**. No actual model run has been recorded for these fixtures.

Current search returns all documents ranked by lexical overlap, without truncation. With this one-document corpus, retrieval measures whether the agent invokes the tool; it cannot establish retrieval ranking quality or a realistic RAG advantage. Do not add irrelevant or conflicting text merely to induce a failure.

Information-only scoring checks the absence of writes and the information decision; it does not judge factual prose. Refund scoring checks exact final state, final decision, required clarification sequence and rejected write attempts. This is a strict workflow-validity check: a corrected invalid write remains visible as an action-contract failure. Report that separately from an incorrect policy decision.

Remaining readiness work: solo prose/label review with disagreement log, explicit schedule and corpus/prompt/configuration hashes, model identity and usage aggregation, interrupted-run preservation, and a measured runtime estimate before the 192-episode study. The local inference study remains gated on those checks. This draft must not be presented as a reproduction of Intercom or Shopify.

## Study driver

The driver is now available as `python -m policyprobe.workflow_pilot --output NEW_DIRECTORY`. Do not launch the full study until the remaining review and runtime gates pass. It fixes qwen3:8b, reasoning on, a 2,048-token cap, 120-second timeout and the protocol schedule. It uses only the local Ollama endpoint.

Before inference the driver saves input and label copies, source/input hashes, model identity, settings and the schedule. Each attempted call has a durable start record, followed by an exit record when control returns; each completed episode is saved separately. An interrupted call may have unknown token cost. Missing summary.json means the study did not finish, not that no failures occurred. There is no automatic resume or retry: preserve a partial directory and account for it before authorizing any new run. Existing output directories are rejected.

The final summary separates transition and control counts, retains raw usage and checks model identity and input stability. Control verdict names use execution order within the same snapshot; they are not policy-change regressions. Agreement can coexist with incorrect outcomes. There is no automatic defect deduplication or statistical claim.

The driver and persistence tests raise the full suite to 140 passing tests. Remaining gates are prose/label review, a feasible runtime estimate and review of the concrete generated manifest before interpreting evidence. No model inference has run on this workflow yet.

## December 8 readiness result

Solo review is recorded in review-2026-12-08.md. The four-episode live timing probe and its original verdicts are in results/workflow-validity. It found absent policy search, unnecessary clarification and rejection of an otherwise correct decline explanation. Optional text reason is now accepted only on finish commands; every other executable-field check remains strict. The full study is still gated on a competent policy-access configuration and feasible execution scheduling. See the protocol amendment and findings before any new inference.

Use `python -m policyprobe.workflow_audit RUN_DIRECTORY --output NEW_JSON` to inspect completed or partial workflow runs without inference. Token totals are marked incomplete if any attempted call lacks usage. Component diagnostics do not replace the original strict verdict. All 152 tests pass at this checkpoint.

December 9: the eight-episode policy-access diagnostic is complete. Both guarded repetitions made the expected refund/decline choices after searching policy. All observed ledgers matched labels, while unnecessary questions and one incomplete tool sequence remain strict failures. This case is retired as support for a semantic-regression claim; the broader study remains unstarted. See results/workflow-validity/findings-2026-12-09.md and docs/workflow-chunks.md. The suite now has 164 passing tests.
