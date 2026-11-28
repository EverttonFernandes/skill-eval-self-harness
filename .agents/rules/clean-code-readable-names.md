---
name: clean-code-readable-names
description: Keep Python behavior, names, dependencies, and boundaries clear.
---

# Python Clean Code

Follow PEP 8 and the repository formatter. Use meaningful names, explicit inputs, type annotations at boundaries, small cohesive functions, and composition. Keep business and evaluation decisions in the owning module. Keep subprocess and I/O effects explicit at adapters and entry points. Avoid hidden mutable state, speculative classes and interfaces, and duplicate policies. Extract repeated behavior only when responsibilities and callers align.

Handle expected exceptions at the boundary that can translate, recover, or clean up. Keep diagnostics actionable and free of secrets. Preserve unexpected failures and distinctions between failure, timeout, missing evidence, and success. Review cohesion using [refactoring](refactor-after-functional-green.md) after Green.
