# Diagnostic reasoning follow-up

Specified after the initial 8B domain run, before the following calls. This is outcome-selected development diagnosis, not held-out evaluation or an unbiased estimate of model quality.

Take all five introduced failures: grandfathered-returns-08, grandfathered-returns-10, cancellation-refunds-05, cancellation-refunds-06, cancellation-refunds-09. Add five clean cases from those same domains: grandfathered-returns-01, grandfathered-returns-04, cancellation-refunds-01, cancellation-refunds-03, cancellation-refunds-04. Preserve existing prompts and labels. Run each old/new pair twice, alternating snapshot order between repeats. Total: 40 additional inference attempts.

Use the same qwen3:8b artifact, think=true, max_tokens=2048 and timeout=120 seconds. This changes both thinking mode and compute budget; improvements cannot be assigned solely to either. Count generated tokens including server-reported reasoning tokens, retain failures, and do not overwrite initial evidence. Target identity must be stable. A corrected case weakens the claim that its original failure reflects a robust deployment problem. Even a repeated failure requires broader target and workflow validation before industry claims.
