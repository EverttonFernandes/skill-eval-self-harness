---
name: python-testing
description: Plan, implement, or run tests and coverage gates for affected Python behavior in SESH. Skip documentation-only edits unless they change executable instructions or the harness.
---

# Select tests by impact

Trace changed behavior through contracts and callers. Read [BDD/TDD](../../rules/tdd-bdd.md) for behavioral edits and [test evidence and coverage](../../rules/test-evidence-quality.md) when selecting tests or evaluating results.

- For pure behavior, use focused unit tests with observable assertions.
- For catalog, contract loading, providers, and grading, add boundary cases and use integration tests when the composition matters. Keep paid or live runs separate.
- For budgets, filesystem boundaries, or concurrency, verify failure behavior and final state.
- For harness changes, open [harness evals](../../rules/harness-evals.md).
- For prose-only edits without operational impact, verify links and consistency.
