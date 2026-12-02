# First live integration protocol

Recorded December 2, 2026 before execution. This is an integration check, not a test-selection comparison or a preregistration of the final paper.

- Target: locally served qwen2.5:1.5b, requested through Ollama. Record installed artifact digest before and after the run; tags can change.
- Inputs: the four existing premium-return customers and two existing policy snapshots. Do not tune prompts or labels after inspecting this run and silently replace it.
- Execution: two repeats, identical-policy controls enabled, schedule seed 17. There are 48 inference attempts: 16 changed-policy episodes and 32 control episodes. Each episode executes one action in a fresh SQLite ledger.
- Settings: current premium-return-v1 prompt, JSON output, temperature zero, 512 generated-token cap, 60-second network timeout. No model generation seed is set. Schedule randomness does not imply inference determinism.
- Preserve raw responses, traces, errors, usage, snapshot hashes, schedule and provenance in the JSON output. Retain incomplete results; a retry must have a distinct filename and count as additional cost.
- Inspect transition correctness separately from identical-policy agreement and correctness. Identify malformed actions separately from policy decisions. Count cases and repeated observations, not purported distinct underlying defects.
- Record wall time and supplied tokens. This run excludes model download/install time from inference cost; report setup separately. There are no selector or history-acquisition calls.
- Scope: one small model, one policy family, four manually authored cases, fixed single-decision action vocabulary, solo label review. No comparative efficacy, generalization, causal-effect or novelty claim is justified.

Model source: https://ollama.com/library/qwen2.5:1.5b. Artifact metadata endpoint: https://docs.ollama.com/api/tags.

Command, from the repository with the package installed:

```sh
python -m policyprobe.paired_pilot --model qwen2.5:1.5b --repeats 2 --controls --schedule-seed 17 --output results/local-pilot/qwen25-15b-2026-12-02.json
```
