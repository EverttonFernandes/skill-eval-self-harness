---
name: python-quality-review
description: Review changed Python behavior, quality gates, and completion evidence in SESH. Skip unrelated read-only requests and minor prose edits without harness or delivery impact.
---

# Quality and independent review

Read [quality review](../../rules/quality-review.md) and [completion evidence](../../rules/evidence-backed-completion.md). Inspect requirements, actual diff, new files, tests, and raw receipts. Code review checks cohesion, boundary failures, coverage gaps, test strength, and misleading claims about providers or evaluation scope.

- If the task calls for Independent Review, delegate read-only review to a separate reviewer execution within the granted authorization. Record its actual identity and limitations. Keep the decision pending if no separate reviewer is available.
- For gate or instruction changes, also read [harness evals](../../rules/harness-evals.md).
- For a missing or failed gate, report the exact finding and leave completion pending or failed.
