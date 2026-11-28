---
name: refactor-after-functional-green
description: Review cohesion after Green and refactor when a specific problem warrants it.
---

# Review after Green

Check that responsibility belongs in the changed module, names explain intent, and external dependencies remain at supported boundaries. Check that tests detect regressions without depending unnecessarily on internal implementation. Record the concrete finding and its effect before refactoring. Preserve behavior and rerun regressions after each material change. Avoid cosmetic reorganizations and unrelated abstraction work.
