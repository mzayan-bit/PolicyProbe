# Resuming the policy-access comparison

The December 9 development comparison has a fixed eight-episode plan, distinct from the unstarted 192-episode study. Run from the repository root with local Ollama serving the cached model:

```sh
python -m policyprobe.workflow_access --output results/workflow-validity/NEW_RUN --initialize --episodes 2
python -m policyprobe.workflow_access --output results/workflow-validity/NEW_RUN --episodes 2
```

The second command continues the same manifest. It does not initialize a new attempt or repeat an existing episode. Do not start a fresh copy of a completed comparison without declaring the additional experiment and its costs.

The runner saves input/label copies, source hashes, configuration, model identity and the entire ordered plan before inference. A process lock prevents simultaneous chunks. Each call receives durable start/exit events; completed episode reports get publication hashes. Chunk start/end records preserve timing, costs and identity checks. A cleanly recorded incomplete episode consumes its place in the schedule and is not retried.

Continuation requires unchanged sources, configuration, data, manifest and completed reports, plus verified model identity. Any partial episode or session without a verified end record requires manual audit. Do not delete events, publication markers or session files to bypass that stop. A failed final identity check also prevents continuation. Evidence already written remains inspectable; unknown usage must stay unknown.

An interrupted session can have a completed episode but an unfinished next call. The engine deliberately refuses automatic recovery because it cannot prove the state of that attempt. A documented amendment must account for the interruption before further execution. It is not a general mid-conversation resume mechanism.

Keep the experiment's execution code at its frozen revision across sessions. If development has changed it, run the frozen revision in a separate checkout rather than silently substituting a new implementation. Hashes detect accidental changes; they are not a security boundary against intentional rewriting of both evidence and hashes.

The optional policy-access guard requires exposure to policy before refund or finish. It does not decide eligibility. Invalid eligibility choices still execute against the ledger and must be caught by independent scoring. Guard rejection events are recorded in the trace and consume model calls; they are distinct from rejected ledger writes.

After execution, `python -m policyprobe.workflow_access_summary RUN_DIRECTORY --output NEW_JSON` creates descriptive analysis. It preserves strict verdicts and reports final-state components, search calls, access rejections, usage completeness, chunk times and gaps. Incomplete pairs remain incomplete. This development comparison has one outcome-selected case and no same-policy controls; it cannot establish production prevalence, causality or a selector advantage.
