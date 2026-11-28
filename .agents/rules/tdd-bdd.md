---
name: tdd-bdd
description: Establish acceptance behavior and verify Red, Green, and regression for Python behavior changes.
---

# Behavior before implementation

1. Identify requirements and acceptance criteria. Describe material Given/When/Then scenarios.
2. Write a test for observable behavior and obtain Red for the expected assertion. An import error, missing credentials, or misconfigured environment is an invalid Red.
3. Make the smallest change that produces Green.
4. Review cohesion and test strength, refactor concrete issues, and rerun affected regression tests.
5. Record the commands, results, and remaining limitations.

For behavior-preserving refactors, first obtain a green regression baseline. Prose-only changes need content, link, and consistency checks. Use deterministic doubles for provider boundaries and identify them in evidence.
