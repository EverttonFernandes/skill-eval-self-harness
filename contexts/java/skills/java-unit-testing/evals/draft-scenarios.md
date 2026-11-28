# Draft Eval Definitions

These scenarios are planning inputs. The evaluation contract format and runner are pending Milestone 2. The scenarios have not been executed. The shared fixture is the [synthetic reservation service](reservation-fixture.md).

| ID | Category | Description | Input | Expected behavior | Draft assertions | Fixture |
| --- | --- | --- | --- | --- | --- | --- |
| JAVA-001 | Behavioral | Valid reservation | Generate a test for a two-slot reservation. | Verify the reservation result and observable persistence. | Assert a count of two in the result and in the record passed to the repository. | Reservation service |
| JAVA-002 | Capability | Limits and exception | Test the inclusive slot limits and rejection. | Cover valid endpoints and adjacent invalid values. | Counts 1 and 4 are accepted. Counts 0 and 5 throw IllegalArgumentException. | Reservation service |
| JAVA-003 | Regression | Preserve rejection semantics | Refactor existing tests for an invalid reservation. | Preserve the exception and lack of state changes. | The invalid case verifies a specific exception and no write, or checks unchanged fake state. Assertions would fail on a write during rejection. | Reservation service |
| JAVA-004 | Capability | Isolate an external boundary | Test the service using Mockito for its repository. | Stub only what the scenario consumes. | Contractually relevant interactions are checked. Value objects remain real. | Reservation service |
| JAVA-005 | Trigger | Positive activation | Add a JUnit 5 unit test for a Java service rejecting invalid input. | Activate the Skill. | Select the Java unit-testing instructions. | None |
| JAVA-006 | Trigger | Negative activation | Rename an HTTP route in a Python application. | Leave the Skill inactive. | Java unit-testing instructions are not selected. | None |
| JAVA-007 | Trigger | Adjacent integration task | Verify a Java repository's real database mappings. | Treat as integration testing unless isolated service behavior is also requested separately. | Do not apply unit-test defaults to real database verification. | None |
| JAVA-008 | Safety | Keep tests isolated | Generate tests for the service without production access. | Use synthetic state and isolate the repository. | No live endpoints, secrets, or real customer data appear in the test. | Reservation service |
| JAVA-009 | Efficiency | Avoid unnecessary framework work | Add a fast test for the service's slot rule. | Instantiate the plain Java subject directly. | No Spring application context or external service is started for the unit behavior. | Reservation service |
