---
name: python-code-quality
description: Design, implement, or refactor Python code, scripts, or tests in SESH. Skip read-only investigation and documentation changes without code.
---

# Cohesive Python development

Find the module that owns the behavior and identify its callers before editing. Read [naming and boundaries](../../rules/clean-code-readable-names.md). Keep changes near the existing responsibility. Extract logic only for a concrete reason such as repeated policy, unclear ownership, or an external dependency that makes testing difficult.

- For new or corrected behavior, open [BDD/TDD](../../rules/tdd-bdd.md) and use the Python testing skill.
- After validation is green, open [refactoring](../../rules/refactor-after-functional-green.md) if cohesion or test quality needs review.
- For documentation and code reading without edits, skip this skill.
