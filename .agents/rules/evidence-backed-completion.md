---
name: evidence-backed-completion
description: Require current evidence of each mandatory gate before declaring completion.
---

# Evidence-backed completion

Map original acceptance criteria to verifiable evidence. Record the actual snapshot or diff, commands, tool versions, test results, separate coverage ratios, and quality review. Results from a previous revision become stale when relevant inputs change. Use Pending for missing or blocked evidence, and Fail for an executed gate that fails. A failed test, insufficient coverage, or a weakened assertion blocks completion. A successful simulated run establishes only its measured behavior.

Treat changes to tests, assertions, and quality policy as separate reviewable decisions when they change the acceptance contract. Distinguish local checks, remote CI evidence, and human approval.
