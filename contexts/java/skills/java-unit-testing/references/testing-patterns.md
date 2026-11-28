# Testing patterns

For an inclusive limit, cover the last valid input and the first rejected input. Add another representative happy path when the boundary case alone could pass under a faulty constant implementation.

For rejection, use JUnit 5 `assertThrows` around the single operation under test. Check a stable error attribute if it belongs to the contract. Confirm state remains unchanged when rejection is required to be atomic. Use fixed inputs and compare meaningful values, such as the returned total or persisted record contents.

Keep setup local to the scenario unless a shared fixture clarifies the tests. Prefer assertions on public behavior to assertions on private methods, internal collections, or internal call order.
