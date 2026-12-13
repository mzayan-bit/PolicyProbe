# PolicyProbe

PolicyProbe tests whether customer-support agents apply a changed store policy to the right orders. The first fixture models a return window shortened from 30 to 14 days while older purchases retain their original terms.

## Research status

**December 14 · Mixed policy structures.** Six policies, four checkpoints and 768 decisions. Balanced accuracy rose from 60.8% with one sufficient reason to 80.5% with several. In a separate 384-call study, 77 of 192 paired decisions changed when both the question and output key switched from allow to deny. The smaller checkpoint accounted for 66 changes. These studies assess decisions on synthetic inputs.

[Short paper](paper/showcase/policyprobe.pdf) · [Results and limitations](paper/mixed-results.md) · [Evaluate your model](paper/structures-dataset.md) · [192 unlabeled prompts](paper/structures-inputs.csv) · [Offline replay](paper/artifact-guide.md)

Verify 1,572 archived attempts across eight studies from a checkout with Python 3.11 or later.

```sh
python3 -I -B scripts/verify_evidence.py
```

**Controlled follow-up** — Across four checkpoints, direct questions with two sufficient reasons for the decision scored higher than those with one. For saved predicates, isolating each condition caught all 18 artificial omissions but retained the same five faulty model-generated rules as the overlapping checks. [Study report](paper/controlled-results.md) · [Decision tables](results/masking-2026-12-13/viewer.html) · [Paper draft](paper/draft.md)

**December 13 replication** — On six new workflows, checking an approval and two targeted edits retained 17 rules that passed the remaining inputs. Random selection retained the same 17. The targeted check also admitted one faulty rule, versus 0.8 expected under random selection. [Results](paper/replication-results.md) · [Interactive viewer](results/replication-2026-12-13/viewer.html) · [Updated manuscript](paper/draft.md)

**Earlier development study** — Out of 12 generated rules per format, 3 ordinary and 11 constrained rules executed. Only two constrained rules passed all examples, both on library renewal. The separate action controls failed the reliability check. See the [working paper](paper/draft.md), [offline reproduction](paper/README.md) and [prospective study design](paper/replication-plan.md).

**December 13** — Can support agents safely reuse a saved decision? On one ineligible booking, swapping the JSON examples changed the action in all four matched blocks. Identical prompts gave consistent decisions. [Repeat study](results/action-repeats-2026-12-13/findings.md) · [Original controls](results/action-control-2026-12-13/findings.md) · [First pilot](results/cancellation-study/findings.md)

The [rule tests](docs/rule-grid.md) found a saved booking rule that ignored flown segments. The [cost replay](docs/reuse-cost.md) found fresh decisions cheaper for one-off use in all four workflows. These are development findings on one local model. The [next comparison](docs/next-comparison.md) separates permission decisions from execution. Run `python -m policyprobe.research_replay` from the checkout root with the package installed to verify today's evidence offline.

The current candidate question is whether automatically extracted conditions are complete enough to reuse an agent's pending decision after relevant changes. The [direction review](docs/research-direction-2026-12-12.md) describes related work and the evidence required before a larger study.

**December 12 development result:** fresh policy checks matched all 12 states across two authored workflows. State-conditioned extraction missed a membership condition; schema-only extraction resolved that omission and matched all 12 labels. Across the initial run, repeats and baseline: 20 local calls, one timeout and 187 passing tests. This supports the simple baseline on these examples, not a novel method or live-agent safety claim. The [findings](results/dependency-pilot/findings-2026-12-12.md) retain all attempts, costs and offline replay commands.

The original change-conditioned test-selection study remains paused under the [December 11 decision](docs/research-decision-2026-12-11.md). Next establish independently justified cases beyond the exposed development examples, retaining the simple baseline and separate labels. See the [research plan](docs/research-plan.md).

## First checkpoint

Install the package and test extra from a checkout using Python 3.11 or newer:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install '.[test]'
python -m pytest -q
```

The initial test exercises a handwritten retail reference rule and an isolated SQLite store. It requires no model credentials. Implemented demos, replay and local-model diagnostics are described below; these are separate from a demonstrated research contribution.

## Run the offline demo

After installation, run:

```sh
python -m policyprobe.demo
python -m policyprobe.demo --json > orders.json
```

Both shoppers request a return on November 20. The correct shop refunds the October 31 order under the earlier policy and declines the November 1 order. The flawed shop declines both. Look for the single failing row for the October 31 shopper. The JSON output includes the support reply, applicable clause, and refund status before and after each request. Each run uses fresh test orders.

These shoppers and bots are scripted. The expected failure is part of the demonstration. To try the demo with a support team, use the [interview guide](docs/pilot.md).

## Inspect a policy edit

From the repository root after installation:

```python
from pathlib import Path
from policyprobe.policy import compare_policies

root = Path("examples/returns")
for change in compare_policies(root / "before", root / "after"):
    clause = change.after or change.before
    print(change.kind, clause.document, clause.line, clause.headings, clause.date_boundaries)
```

The example reports an added exception and an edited return window. Sections are matched by document path, Markdown heading path, and occurrence. Renames appear as removal and addition. Explicit timing phrases retain their dates. The wording label covers simple prose wrapping and a narrow return-policy paraphrase. Other edits remain available for review.

## Find exceptions in other documents

The gift-order example changes the standard return window to 14 days. A separate gift-receipt policy keeps its 30-day window. Compare the context retrieved for the edit with every section in the new snapshot:

```sh
python -m policyprobe.compare_context examples/gift-orders/before examples/gift-orders/after --limit 2
```

The first citation identifies the edit. The second points to the unchanged gift exception. Full context also includes an unrelated delivery rule. Both outputs count body characters and preserve document and line references. The search ranks shared words; an exception with entirely different vocabulary can be missed. Conflict flags cover matching headings and wording with a single differing day count. Reviewing the cited clauses establishes whether their scopes actually overlap.

## Generate shoppers around a policy change

```sh
python -m policyprobe.shopper_preview --cutoff 2026-11-01 --requested-on 2026-11-20
```

This prints three order records purchased on October 31, November 1, and November 2. Each shopper requests a return on November 20. Supply a request date on or after the last purchase. The simulated dates and order IDs stay the same on replay, and the inputs carry no answer key. Use `shopper_store(order)` to run each generated shopper in a fresh SQLite session.

## Run against a local staging bot

Run `python -m policyprobe.demo --target-url http://127.0.0.1:9000 --json` with a staging server implementing this contract. Each shopper gets a fresh client-generated session ID. The client sends two messages, first requesting a return and then supplying its order ID.

| Method and path | Server behavior |
| --- | --- |
| PUT /sessions/{id} | Create an isolated test order from order_id, purchased_on, and requested_on. Return an empty JSON object. |
| POST /sessions/{id}/messages | Accept a JSON message string field, advance the conversation, and return a reply string field. |
| GET /sessions/{id}/order | Read the underlying order and return a boolean refunded field. |
| DELETE /sessions/{id} | Discard the session. Accept repeated cleanup and unknown IDs. |

The client uses a five-second network timeout per operation. An incomplete conversation includes the recorded turns and an error in the JSON report and exits with status 2. The runner attempts cleanup even if a request fails. Staging servers should expire abandoned sessions if cleanup cannot reach them.

## Read a verdict

Each demo report includes a status and a reason. The expected decision and clause are captured before the conversation. An eligible order left unrefunded produces `missing_refund`, including when the bot claims it issued a refund. An ineligible refunded order produces `wrong_approval`. Missing observations, operation failures, or an already refunded starting order produce `incomplete`. An unresolved expectation or missing policy reference produces `ambiguous`.

The evaluator checks the final ledger. A missing refund alone does not establish whether the bot explicitly denied the request. Read the saved transcript to investigate the cause. Callers can supply an unresolved expectation when policy review is needed; automatic interpretation of arbitrary policy ambiguity remains a later capability.

## Watch an investigation choose its next test

Run `python -m policyprobe.investigate_demo --budget 5` after installation. The deterministic return-window baseline tries the older purchase, observes a missing refund, repeats it in a fresh session, and then requests a return ten days after the same purchase. It records the reason, expectation, transcript, ledger observations, and verdict for every attempt. Repeats consume the conversation budget.

The ten-day probe is a programmed experimental choice. This baseline establishes a runnable adaptive loop; language-model test selection and measured comparisons are upcoming milestones. A request-date probe may fall before a policy's effective date, so its result alone cannot establish that the policy cutoff caused the original failure. The caller supplies each expectation before the corresponding conversation.

## Check and replay from the CLI

Reinstall the package after updating to get the console command.

```sh
policyprobe check --target flawed --budget 5 --output run.json
policyprobe replay run.json --case-id CASE_ID
```

Replace CASE_ID with a case identifier printed by the check. The check saves JSON and prints a Markdown report; redirect stdout to save that report. Existing output files are protected from overwriting. Replay uses the saved dates, expectation, and bundled target in a fresh session. Matching inputs share an ID even when the investigation repeats them. Replay selects the first occurrence.

This first CLI supports the bundled November 2026 return scenario and the correct or flawed scripted shop. Arbitrary policy interpretation and staging replay require further integration. Check returns success when its report was generated, including reports containing findings; inspect verdicts to assess the target. The separate staging demo exits with status 2 for incomplete runs.

## Try a locally served model

With an installed model served through Ollama on your machine:

```sh
policyprobe check --model YOUR_LOCAL_MODEL --budget 5 --output model-run.json
```

The optional client uses Ollama's JSON chat endpoint at http://127.0.0.1:11434. Set --model-endpoint to another literal loopback address and port if needed. Every response must complete within the network timeout and provide the required JSON fields. Invalid output ends the command with an error.

The model selects among three dated candidates, can repeat a candidate or stop, and writes the opening shopper request. The runner supplies the order ID on the second turn. Reports record selection mode, requested model name, and call count. Replay uses the saved shopper messages. Candidate selection receives observed outcomes and transcripts; expectations remain in the scorer.

CI uses mocked model responses. Model-backed performance measurements require an actual installed local model and remain pending until such a run is recorded. The baseline can change request dates; this initial model selector uses a fixed pool, so comparisons must control candidate availability.

## Recover a failed run

JSON reports are serialized to a temporary file and published only after the complete write. An existing destination is preserved, including when two processes select the same path. A failed publication can be retried with the same path if no report was published. An abrupt process kill can leave a temporary file in the output directory; the destination remains complete or absent.

A retry starts fresh test sessions and reruns the investigation. Mid-investigation checkpoint resume is still pending. Saved findings can be replayed individually. If a staging request and session cleanup both fail, the report preserves both errors. Benchmark file hashes are checked before execution and again before scoring to reject changes during a run.

## Review policies in a pull request

The Policy review workflow compares examples/returns/after against the pull request base. It writes edited clauses and retrieved evidence to the Actions summary and uploads JSON and Markdown artifacts. A manual run compares the current snapshot with itself to check the workflow wiring.

The workflow also runs the bundled flawed-shop smoke test and saves a replayable report. That smoke test uses the fixed demo rules. Editing arbitrary Markdown does not change the scripted bot or its scorer. The document comparison and the regression smoke result are separate evidence; automatic execution of newly interpreted policy rules remains pending.

To reproduce the document comparison locally, run python -m policyprobe.change_report BEFORE_FOLDER AFTER_FOLDER --output policy-change.json. Existing report paths are preserved.

## Inspect paired policy transitions

Run python -m policyprobe.paired_demo after installation. It executes four scripted customers under both a 30-day policy and a 14-day policy with a premium exception. The output records separate snapshot hashes, outcomes, and elapsed times.

The scorer checks each outcome against its own permitted set. It distinguishes correct transitions, introduced failures, persistent failures, recovery, and incomplete pairs. A premium customer wrongly declined twice is a persistent failure. The clarification case requires a specific membership question. Each bundled execution uses fresh state; custom paired execution callbacks must also isolate their environments.

This is a deterministic demonstration of the research harness. Actual local-model measurements, broader domain oracles, and independent label review remain pending. The local pilot below records token usage when the server supplies it. The revised research protocol is in docs/research-plan.md.

## Run paired tests with a local agent

With an installed model served through Ollama, run:

```sh
python -m policyprobe.paired_pilot --model YOUR_LOCAL_MODEL --repeats 3 --output paired-run.json
```

The model receives the customer and policy, selects refund, decline, or a membership clarification, and the harness executes that choice in a fresh SQLite ledger. Reports retain each snapshot hash, model response, observed state, timing, call count, and token counts supplied by the server. Four cases and three repeats execute 24 model calls. Exit status 2 indicates incomplete pairs. The initial target is a single-decision agent with a fixed action vocabulary.

Tests use model doubles. An actual inference run must be recorded before reporting model performance. The selector experiments remain separate from this target-agent pilot.

### Check variation without changing the policy

Add `--controls` to run two old-policy executions and two new-policy executions for each customer, in addition to the old/new pair:

```sh
python -m policyprobe.paired_pilot --model YOUR_LOCAL_MODEL --repeats 3 --controls --output controlled-pilot.json
```

This executes 72 model calls: 24 for policy transitions and 48 for identical-policy controls. The report links every pair to its two trace indices. Its summary separates transition verdicts from control verdicts, counts incomplete executions, and reports elapsed execution time and available input/output token counts. Missing usage stays explicit; a known token subtotal is not a complete cost estimate when calls lack usage.

Control disagreement measures observed variation on identical inputs. Agreement can still mean that both executions were wrong. The disagreement rate is null when no controls completed, and is not an estimate of causal policy effects or a confirmed false-alarm rate. Case and control blocks use a seeded shuffled order; policy order is counterbalanced. Temperature zero does not guarantee determinism. These are descriptive integration diagnostics, not the final research experiment. Execution time excludes analysis and future selector costs, which must be included before comparing methods.

### Reproduce the pilot schedule

Use `--schedule-seed 17` to choose and record the execution schedule. With four cases, each repeat runs two transitions old-first and two new-first; each case flips its order on the next repeat. Case and identical-policy-control blocks are shuffled within each repeat. The two executions inside a block remain adjacent. Odd repeat counts leave each case with one extra execution order, so use an even repeat count for equal within-case allocation.

For example, `--repeats 2 --controls --schedule-seed 17` makes 48 model calls. This is a reproducible integration schedule, not a final preregistered experiment. A schedule seed controls ordering only; it does not seed model generation or guarantee matching responses.

Schema version 2 reports include the full schedule, block indices, transition execution order, and `trace_by_snapshot` mapping. Use that mapping when matching before/after results to traces; trace list order is chronological. Control trace indices retain first/second execution order for the same snapshot. Provenance includes UTC timestamps, wall time, Python/runtime platform, prompt and schedule versions, and local-client inference settings. The model name is recorded, but an immutable model artifact digest is still needed before final experiments. Wall time includes the pilot loop; it does not include model installation or future selector/history acquisition costs.

### Local runtime setup

On this project's Mac, Ollama was installed with `brew install ollama`. Run `ollama serve` in a terminal to start the local endpoint, then `ollama pull qwen2.5:1.5b` to download the small integration model. A default Ollama server listens on loopback; keep the pilot endpoint local. Stop the foreground server when finished. The downloaded model stays available for later experiments. No paid API credentials are needed.

The paired CLI now checks `/api/tags` before and after inference and records the model digest. A missing model stops the run before inference; a failed final check or changed digest preserves the report and exits with status 2. Matching endpoint snapshots do not protect against a model being replaced and restored mid-run; keep the local server exclusive during an experiment. Runtime/model installation and downloads are setup costs and are outside the reported inference time.

The first live integration protocol and evidence are under `results/local-pilot/`. A small model and four cases are an integration milestone, not an evaluation of PolicyProbe's proposed test-selection method.

To choose the opt-in development prompt, add `--prompt-version premium-return-v2` to the paired pilot command. The default remains `premium-return-v1`. New traces store exact prompt text and its SHA-256 hash. Both December 3 development runs and their negative findings are saved in `results/local-pilot/`; the balanced prompt did not resolve excessive clarification.

To summarize matched reports, run `python -m policyprobe.prompt_comparison BEFORE.json AFTER.json --output comparison.json`. The comparison requires matching policies, customers, schedule, model digest and inference settings. It recomputes summary counts from saved executions, retaining incomplete runs in the denominator. This is a development diagnostic, not a selector benchmark.

### Inspect target suitability

Run `python -m policyprobe.input_check --model MODEL --output copy-check.json` to check whether a target can copy four supplied inputs with exact JSON types. It exits with status 2 on any failed check or unverified model identity. This diagnostic does not measure policy reasoning.

`python -m policyprobe.target_comparison REPORT_A.json REPORT_B.json --output comparison.json` compares different models while requiring the same prompt version, policies, customers, schedule and inference settings. It retains invalid response and execution-error counts. December 4 evidence in `results/target-check/` covers 104 actual local calls: both models copied the inputs, and the 3B target produced varied policy behavior with remaining errors.

Three draft development pairs (30 cases) are under `examples/development-pairs/`, with labels stored separately. They are integrated into the domain pilot below; the December 5 evidence records actual executions. They remain development fixtures, not a held-out benchmark.

### Run the three draft domains

From the repository root, run `python -m policyprobe.development_pilot --model MODEL --thinking off --output domains.json`. This executes each of the 30 draft cases under both policy snapshots (60 model calls), alternating snapshot order. The target receives policy prose, facts and a domain action schema; labels stay in the scorer. Fresh SQLite ledgers record refunds, cancellations and booking fees. Clarification leaves the ledger unchanged. This single-pass development command has no confirmation repeats or identical-policy controls.

Use `python -m policyprobe.development_summary domains.json --output summary.json` for counts, errors and usage. Use `python -m policyprobe.discovery_reference domains.json --output random.json` for an exact random-selection reference over the cached observed pool; it does not execute a selector or establish a research advantage. Existing destinations are preserved.

The local client accepts explicit thinking controls through supported pilot commands (`--thinking default`, `on`, or `off`) and records the setting. Historical commands retain the server default. Results from different modes are different operating conditions, not a fair isolated model-capacity comparison.

The December 5 reasoning-enabled follow-up corrected all five initially observed 8B regressions in both repetitions; five same-domain clean cases also remained correct. See `results/stronger-target/findings.md`. This weakens the motivation supplied by the simple examples. The research now requires a realistic workflow and persistent failures under capable configurations before scaling the benchmark or claiming a selector advantage.

`python -m policyprobe.reasoning_followup --output reasoning.json` reproduces the fixed ten-case development diagnostic with `qwen3:8b`, thinking enabled, a 2,048-token cap and 120-second request timeout. This is an outcome-selected diagnostic with 40 calls, not an unbiased evaluation. The local client records explicit generation and timeout budgets; default behavior remains unchanged.

### Multi-step workflow development

The December 7 workflow implementation supports policy search, order lookup, clarification and actual refund writes in isolated SQLite sessions. `policyprobe.workflow.run_episode` accepts a model with `complete(prompt)`, explicit customer/environment inputs and a maximum of eight decisions. `policyprobe.workflow_score` receives labels separately. The twelve cases in `examples/workflow-validity` pass scripted calibration, and `policyprobe.workflow_schedule.make_schedule` produces the predeclared repeated/control blocks.

This is not yet a model experiment or a new CLI command. Run orchestration, provenance freezing and pre-run review remain pending. The fixture README documents scoring limits and the one-document retrieval control. Existing check/replay commands retain their previous behavior.

The same batch added `python -m policyprobe.workflow_pilot --output NEW_DIRECTORY` for the fixed 192-episode local study. The driver preserves per-call and per-episode evidence, including interrupted attempts. Review the fixture README and outstanding readiness gates before launching it; no workflow model result is yet available.

December 8: the first four-episode workflow timing probe made 14 real local calls. Retrieval-mode executions skipped policy search; a full-context correct decline was rejected for extra explanatory metadata. The parser now accepts that non-executing finish field, while historical results remain unchanged. See `results/workflow-validity/findings-2026-12-08.md`. This is development evidence exposing configuration confounds, not a confirmed research advantage. The full study remains unstarted.
