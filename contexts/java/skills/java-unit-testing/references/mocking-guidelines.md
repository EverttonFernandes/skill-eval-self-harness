# Mocking guidelines

Use Mockito for a boundary such as a payment gateway when real I/O would obscure business behavior. Construct the subject with the mock and stub only behavior consumed by that scenario. Use real value objects, or a small fake when several tests need coherent state across operations.

Verify a collaborator action when it is an observable obligation. For rejected requests, verify that a prohibited write did not occur if the contract requires it. Use precise argument assertions for business-relevant data. Avoid broad verification of internal call counts or order unless the boundary contract mandates them.

Prefer the project's existing JUnit 5 Mockito setup and strictness. Investigate unused stubs before relaxing strictness. Use an integration test for actual framework wiring or infrastructure semantics.
