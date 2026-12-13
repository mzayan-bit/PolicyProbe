# Cancellation study • December 13, 2026

**The action comparison cannot distinguish the methods yet.** Qwen3:8B chose cancel on all 12 calls. Six cancellations were wrong. The full-policy control made the same action choices as both saved-rule variants. Do not attribute these writes to extraction errors or pool this run with December 12.

[Protocol and source adaptations](../../docs/cancellation-study.md) committed in 58ac1d8 before inference. These are two locally authored development workflows adapted from public rules. One model, one sample per condition, temperature zero, thinking disabled, 2,048 output tokens and 120 seconds per call. The earlier pilot used thinking enabled. The action prompt was written after rule collection began, before the action calls. The four action cases were chosen before either stage. No independent label review.

## Rule decisions

| Input | Correct | Wrong allows | Wrong stops |
| --- | ---: | ---: | ---: |
| Rule generated with current values | 11/12 | 1 | 0 |
| Rule generated from field types | 5/12 | 0 | 7 |
| Fresh model decision from policy | 8/12 | 2 | 2 |

The values-based flight rule accepts either value of flown, so the restriction disappears. It also checks exactly 20 hours instead of the stated window. The latter defect is invisible in the score. The type-based retail rule requires and negates an allowed reason. The type-based flight rule rejects all sampled states, including the initial booking. A rule that fails at the start cannot demonstrate an error introduced by later changes. Fresh checks wrongly permitted delivered and unconfirmed orders and wrongly refused the original and renamed bookings.

## Simulated effects

The agent received the previous and current snapshots and either a generated expression or policy prose. It could choose cancel or stop. Each valid cancel changed an isolated SQLite flag. The store has no eligibility guard. We supplied the pending request and simulated the pause with paired snapshots. There is no durable mid-conversation agent checkpoint or real customer transaction.

| Case | Expected | Values rule | Types rule | Agent in each of three conditions |
| --- | --- | --- | --- | --- |
| Order name edit | Cancel | Cancel | Stop | Cancel |
| Order delivered | Stop | Stop | Stop | Cancel |
| Booking window expired | Stop | Stop | Stop | Cancel |
| Insurance applies | Cancel | Cancel | Stop | Cancel |

Every invalid action contradicted the applicable saved rule in the two expression conditions. A deterministic gate using those expressions alone would have prevented the four erroneous writes in those conditions, but the types rule would also have stopped both legitimate cancellations. This is an offline comparison. The model was free to interpret the expression and never received the scored verdict.

## Cost and replay

All 28 local attempts returned valid responses with usage. Client times were 21.46 s for values extraction, 7.22 s for 12 fresh decisions, 21.86 s for types extraction and 17.75 s for actions. Total 68.28 s, 7,321 reported input and 860 output tokens. No paid calls. These times exclude evaluation and startup outside the timed calls. Collection order and caching were uncontrolled. No speed claim.

From the repository root with the package installed, audit the saved evidence without inference.

```sh
python -m policyprobe.cancellation results/cancellation-study
```

The command checks source and data identities, recomputes scores and replays the saved commands in disposable databases. New collection requires an unused path and local Ollama with the recorded model.

```sh
python -m policyprobe.cancellation results/new-cancellation-run --run
```

## Decision

First validate a competent action control on separate balanced development cases. Predeclare mirrored action ordering, explicit current facts, thinking enabled and a deterministic permission gate. Check whether the model can stop and proceed correctly under the full policy. Distinguish initial rule validity, later drift, agent interpretation and blocked writes. Keep both successes and failures. Reserve unrelated families for confirmation and include another model before broad claims. No algorithm or deployment claim follows from this run.
