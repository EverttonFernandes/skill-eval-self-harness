---
name: test-evidence-quality
description: Select tests by impact and enforce independent unit line and branch coverage floors.
---

# Testing and coverage

Use positive, negative, boundary, failure, and regression cases where relevant. Assert observable results, state, or side effects. Use synthetic fixtures and isolated temporary resources. Exercise actual concurrency only when the behavior depends on overlap. Distinguish unit tests, integration tests, simulated providers, and real provider runs.

Unit tests alone must cover at least 95% of executable lines and independently at least 95% of branches across `src/sesh/`. Keep integration tests outside the unit coverage run and run them separately. Do not omit modules, add coverage pragmas, skip tests, or weaken assertions to reach the floor. A below-threshold gate fails. Coverage supports review of test strength. See [gate commands](../../docs/specifications/development-harness.md).
