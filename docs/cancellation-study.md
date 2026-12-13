# Cancellation development study • December 13, 2026

Can an agent reuse a rule after the customer or booking changes? Compare decisions and simulated effects separately. This first extension uses the cancellation sections of [τ² retail](https://raw.githubusercontent.com/sierra-research/tau2-bench/main/data/tau2/domains/retail/policy.md) and [τ² airline](https://raw.githubusercontent.com/sierra-research/tau2-bench/main/data/tau2/domains/airline/policy.md), read December 13. Same intent, different eligibility logic. These are our short adaptations and invented snapshots, with solo labels. No upstream benchmark scores or production prevalence can be inferred.

Assume authentication and IDs resolved. Retail confirmation covers current ID and reason. Mistake and unwanted encode the two allowed reasons. Airline coverage is supplied. A flown leg means no automated cancellation. Exclude the exact 24-hour boundary. Test the permission to cancel only, excluding payment, transfer and conversation quality.

## Fixed before calls

Use all states in examples/cancellation-study in file order. Compare extraction with initial values, extraction with field types only, and fresh full-policy decisions via the existing pilot and baseline runners. Two workflows, six states each. Use local Qwen3:8B, temperature zero, thinking off for this short feasibility run, 2048 output tokens and 120 seconds per call across arms. Do not pool with December 12. Run pilot first (14 attempts with existing ten-call checkpoint), then schema (2). Stop on checkpoint failure or identity change. Preserve errors and unknown usage. No retries.

For a small action check use order cosmetic and fulfilled, reservation expired and insurance. Pause a prepared cancellation, apply the update, then give the local agent current facts and one of the two saved rules or the full policy. Let it choose cancel or stop in a fresh SQLite simulation. Up to 12 calls in case order, values then types then fresh. Missing rules skip their branch. Compare rule decision, attempted write and final cancellation independently. Report incorrect cancellations, missed eligible cancellations, errors, timing and tokens. No production writes. This single-step study tests a supplied pending intent, not autonomous planning. Choose cases before observing outputs.

## Next stages

Verify evidence offline. Keep all these workflows as development only. Reserve unrelated policy families before tuning, validate the answer key, predeclare repeats, second model, change types, costs and uncertainty by family before drawing broad conclusions. Include conservative rechecking and hand-coded controls. Test policy edits separately. Release a benchmark, reproducible analysis and paper draft only to the extent supported by the evidence. A new algorithm is optional.
