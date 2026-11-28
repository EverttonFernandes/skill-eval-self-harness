---
name: java-unit-testing
description: Create, review, or maintain Java unit tests using JUnit 5 and Mockito. Use for isolated behavior, boundary cases, and failure paths in Java code. Use a separate integration-testing workflow for database, HTTP, or Spring wiring verification.
---
# Java unit testing

Read the existing test conventions and production contract before editing. Identify observable results, failures, state transitions, or collaborator effects that matter to the caller. Preserve meaningful existing cases during refactors.

- Name tests after the scenario and expected outcome. Separate Arrange, Act, Assert, or use Given, When, Then if the project already does.
- Cover representative success, rejection, and boundary cases. Use parameterized tests when several inputs demonstrate the same rule. Assert the specific exception and meaningful postconditions on rejection.
- Instantiate the unit directly when testing business behavior. Prefer real value objects and stub only collaborators that need isolation. Use Mockito verification for interactions that are part of the observable contract.
- Control clocks, randomness, and mutable state so tests can run independently. Avoid network access, sleeps, and Spring context loading for isolated unit tests. Choose an integration test when wiring or infrastructure behavior is the requirement.
- Run the relevant tests using the project's existing build and report any execution limits.

## Conditional details

- Read [Testing patterns](references/testing-patterns.md) for boundaries, exception assertions, or missing regression coverage.
- Read [Mocking guidelines](references/mocking-guidelines.md) when collaborators, side effects, or Mockito strictness affect the test.
